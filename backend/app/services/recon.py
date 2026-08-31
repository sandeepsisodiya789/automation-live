import random
import string
import socket
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urlparse

import requests

from backend.app.services.tech_detector import detect_technologies


def parse_target(target: str):
    target = target.strip()

    if not target.startswith(("http://", "https://")):
        target = "https://" + target

    parsed = urlparse(target)

    host = parsed.hostname
    port = parsed.port

    return {
        "url": target,
        "host": host,
        "port": port
    }


def is_ip(host):
    try:
        socket.inet_aton(host)
        return True
    except (socket.error, TypeError):
        return False


def check_wildcard(domain):
    if not domain or is_ip(domain) or domain == "localhost":
        return {
            "enabled": False,
            "test_host": None,
            "resolved_ip": None,
            "skipped": True
        }

    random_label = "".join(
        random.choices(string.ascii_lowercase, k=16)
    )

    random_host = f"{random_label}.{domain}"

    try:
        ip = socket.gethostbyname(random_host)
    except socket.gaierror:
        ip = None

    return {
        "enabled": ip is not None,
        "test_host": random_host,
        "resolved_ip": ip,
        "skipped": False
    }


def discover_subdomains(domain):
    if not domain or is_ip(domain) or domain == "localhost":
        return [domain]

    try:
        process = subprocess.run(
            ["subfinder", "-d", domain, "-silent"],
            capture_output=True,
            text=True,
            timeout=10
        )

        domains = {
            line.strip().lower()
            for line in process.stdout.splitlines()
            if line.strip()
        }

        domains.add(domain)

        return sorted(domains)

    except (subprocess.SubprocessError, FileNotFoundError):
        return [domain]


def check_live(target):
    if target.startswith(("http://", "https://")):
        base_url = target
    else:
        base_url = f"https://{target}"

    parsed = urlparse(base_url)
    hostname = parsed.hostname

    # For explicit localhost/IP URLs, try requested URL first.
    urls = [base_url]

    if not (
        hostname == "localhost"
        or is_ip(hostname)
        or parsed.port
    ):
        urls = [
            f"https://{hostname}",
            f"http://{hostname}"
        ]

    for url in urls:
        try:
            response = requests.get(
                url,
                timeout=5,
                allow_redirects=True,
                headers={
                    "User-Agent": "Automation-Live/0.1"
                }
            )

            return {
                "domain": hostname,
                "live": True,
                "url": response.url,
                "status_code": response.status_code
            }

        except requests.RequestException:
            pass

    return {
        "domain": hostname,
        "live": False,
        "url": None,
        "status_code": None
    }


def analyze_asset(asset):
    if not asset["live"]:
        asset["technologies"] = []
        return asset

    try:
        tech = detect_technologies(asset["url"])

        asset["technologies"] = tech.get(
            "technologies",
            []
        )

    except Exception:
        asset["technologies"] = []

    return asset


def run_recon(target):
    parsed = parse_target(target)

    host = parsed["host"]

    # IP / localhost / explicit URL
    if is_ip(host) or host == "localhost":
        wildcard = {
            "enabled": False,
            "test_host": None,
            "resolved_ip": None,
            "skipped": True
        }

        assets = [
            check_live(parsed["url"])
        ]

    else:
        wildcard = check_wildcard(host)

        discovered = discover_subdomains(host)

        assets = []

        with ThreadPoolExecutor(
            max_workers=10
        ) as executor:

            futures = [
                executor.submit(
                    check_live,
                    hostname
                )
                for hostname in discovered
            ]

            for future in as_completed(futures):
                assets.append(
                    future.result()
                )

    # Technology detection on live assets
    live_assets = []

    with ThreadPoolExecutor(
        max_workers=5
    ) as executor:

        futures = [
            executor.submit(
                analyze_asset,
                asset
            )
            for asset in assets
            if asset["live"]
        ]

        for future in as_completed(futures):
            live_assets.append(
                future.result()
            )

    dead_assets = [
        asset
        for asset in assets
        if not asset["live"]
    ]

    results = live_assets + dead_assets

    return {
        "target": target,
        "host": host,
        "wildcard_dns": wildcard,
        "total_domains": len(results),
        "live_domains": len(live_assets),
        "dead_domains": len(dead_assets),
        "results": results
    }
