import requests


SECURITY_HEADERS = {
    "Content-Security-Policy": "High",
    "Strict-Transport-Security": "High",
    "X-Content-Type-Options": "Medium",
    "X-Frame-Options": "Medium",
    "Referrer-Policy": "Low",
    "Permissions-Policy": "Low",
}


def scan_security_headers(url: str):
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    try:
        response = requests.get(
            url,
            timeout=10,
            allow_redirects=True,
            headers={
                "User-Agent": "Automation-Live/0.1"
            }
        )

        results = []

        for header, severity in SECURITY_HEADERS.items():
            value = response.headers.get(header)

            results.append({
                "header": header,
                "present": bool(value),
                "value": value,
                "severity": severity
            })

        present = sum(
            1 for item in results
            if item["present"]
        )

        missing = len(results) - present

        return {
            "target": url,
            "http_status": response.status_code,
            "present": present,
            "missing": missing,
            "headers": results
        }

    except requests.RequestException as e:
        return {
            "target": url,
            "error": str(e),
            "present": 0,
            "missing": len(SECURITY_HEADERS),
            "headers": []
        }
