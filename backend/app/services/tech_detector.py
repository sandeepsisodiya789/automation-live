import json
import re
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup


FINGERPRINT_FILE = (
    Path(__file__).resolve().parents[3]
    / "fingerprints"
    / "technologies.json"
)


def add_result(results, name, version, confidence, evidence, category="Technology"):
    results.append({
        "name": name,
        "version": version or "detected",
        "confidence": confidence,
        "evidence": evidence,
        "category": category
    })


def version_from_text(patterns, text):
    for pattern in patterns:
        match = re.search(pattern, text, re.I)
        if match:
            return match.group(1)
    return None


def detect_technologies(url: str):
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    results = []

    try:
        response = requests.get(
            url,
            timeout=10,
            allow_redirects=True,
            headers={
                "User-Agent": "Automation-Live/0.1"
            }
        )

        headers = response.headers
        html = response.text
        soup = BeautifulSoup(html, "html.parser")

        # -------------------------
        # Server / Edge Detection
        # -------------------------

        server = headers.get("Server", "")

        if server:
            cloudflare = re.search(
                r"cloudflare",
                server,
                re.I
            )

            if cloudflare:
                add_result(
                    results,
                    "Cloudflare",
                    None,
                    "high",
                    f"Server header: {server}",
                    "CDN / Edge"
                )

            else:
                server_version = version_from_text(
                    [
                        r"Apache/([0-9.]+)",
                        r"nginx/([0-9.]+)",
                        r"Microsoft-IIS/([0-9.]+)"
                    ],
                    server
                )

                if "apache" in server.lower():
                    add_result(
                        results,
                        "Apache",
                        server_version,
                        "high",
                        f"Server header: {server}",
                        "Web Server"
                    )

                elif "nginx" in server.lower():
                    add_result(
                        results,
                        "Nginx",
                        server_version,
                        "high",
                        f"Server header: {server}",
                        "Web Server"
                    )

                elif "iis" in server.lower():
                    add_result(
                        results,
                        "Microsoft IIS",
                        server_version,
                        "high",
                        f"Server header: {server}",
                        "Web Server"
                    )

        # -------------------------
        # PHP Detection
        # -------------------------

        powered_by = headers.get("X-Powered-By", "")

        php_version = version_from_text(
            [
                r"PHP/([0-9.]+)",
                r"PHP\s+([0-9.]+)"
            ],
            powered_by
        )

        if php_version:
            add_result(
                results,
                "PHP",
                php_version,
                "high",
                f"X-Powered-By: {powered_by}",
                "Backend"
            )

        # -------------------------
        # WordPress
        # -------------------------

        generator = soup.find(
            "meta",
            attrs={"name": re.compile("^generator$", re.I)}
        )

        if generator:
            content = generator.get("content", "")

            if "wordpress" in content.lower():
                wp_version = version_from_text(
                    [r"WordPress\s*([0-9.]+)"],
                    content
                )

                add_result(
                    results,
                    "WordPress",
                    wp_version,
                    "high" if wp_version else "medium",
                    f"Generator: {content}",
                    "CMS"
                )

        # -------------------------
        # JavaScript / CSS Assets
        # -------------------------

        assets = []

        for tag in soup.find_all(
            ["script", "link"],
            src=True
        ):
            assets.append(tag.get("src"))

        for tag in soup.find_all(
            "link",
            href=True
        ):
            href = tag.get("href")

            if href and ".css" in href.lower():
                assets.append(href)

        assets = list(dict.fromkeys(
            asset for asset in assets if asset
        ))

        # -------------------------
        # Fingerprint Database
        # -------------------------

        if FINGERPRINT_FILE.exists():

            with open(FINGERPRINT_FILE, "r") as f:
                fingerprints = json.load(f)

            for tech_name, config in fingerprints.items():

                patterns = config.get("patterns", [])
                category = config.get(
                    "category",
                    "Frontend"
                )

                found = False

                for asset in assets:

                    # Check filename / URL
                    version = version_from_text(
                        patterns,
                        asset
                    )

                    if version:
                        add_result(
                            results,
                            tech_name,
                            version,
                            "high",
                            asset,
                            category
                        )

                        found = True
                        break

                    # Check asset content
                    try:
                        asset_url = urljoin(
                            response.url,
                            asset
                        )

                        asset_response = requests.get(
                            asset_url,
                            timeout=5,
                            headers={
                                "User-Agent":
                                "Automation-Live/0.1"
                            }
                        )

                        content_version = version_from_text(
                            patterns,
                            asset_response.text[:500000]
                        )

                        if content_version:
                            add_result(
                                results,
                                tech_name,
                                content_version,
                                "medium",
                                asset_url,
                                category
                            )

                            found = True
                            break

                    except requests.RequestException:
                        pass

                # Generic technology detection
                if not found:

                    text = html.lower()

                    indicators = config.get(
                        "indicators",
                        []
                    )

                    for indicator in indicators:
                        if indicator.lower() in text:
                            add_result(
                                results,
                                tech_name,
                                None,
                                "medium",
                                f"HTML indicator: {indicator}",
                                category
                            )
                            break

        # -------------------------
        # Framework Indicators
        # -------------------------

        if "__next_data__" in html.lower():
            add_result(
                results,
                "Next.js",
                None,
                "medium",
                "Detected __NEXT_DATA__",
                "Frontend"
            )

        if "ng-version" in html.lower():
            ng_version = version_from_text(
                [r'ng-version=["\']([^"\']+)'],
                html
            )

            add_result(
                results,
                "Angular",
                ng_version,
                "high" if ng_version else "medium",
                "ng-version attribute",
                "Frontend"
            )

        # -------------------------
        # Remove duplicates
        # -------------------------

        unique = []
        seen = set()

        for item in results:

            key = (
                item["name"].lower(),
                item["version"],
                item["evidence"]
            )

            if key not in seen:
                seen.add(key)
                unique.append(item)

        return {
            "target": url,
            "http_status": response.status_code,
            "technologies": unique
        }

    except requests.RequestException as e:

        return {
            "target": url,
            "http_status": None,
            "technologies": [],
            "error": str(e)
        }
