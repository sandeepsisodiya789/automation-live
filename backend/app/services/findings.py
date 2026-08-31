def add_finding(findings, title, severity, finding_type,
                description, evidence, recommendation):
    findings.append({
        "title": title,
        "severity": severity,
        "type": finding_type,
        "description": description,
        "evidence": evidence,
        "recommendation": recommendation
    })


def analyze_findings(technologies, security_headers):
    findings = []

    # --------------------------------
    # Missing Security Headers
    # --------------------------------

    for header in security_headers.get("headers", []):
        if not header.get("present"):
            name = header.get("header")
            severity = header.get("severity", "Low")

            add_finding(
                findings,
                f"Missing Security Header: {name}",
                severity,
                "Security Header",
                f"The {name} security header is not present.",
                f"{name}: Missing",
                f"Configure an appropriate {name} header."
            )

    # --------------------------------
    # Outdated / Review Technology
    # --------------------------------

    for tech in technologies:
        name = tech.get("name")
        version = tech.get("version")
        category = tech.get("category")
        evidence = tech.get("evidence")

        # Known versions that should be reviewed.
        # This is NOT a CVE claim.
        outdated_versions = {
            "jquery": {
                "2.1.3",
                "1.12.4",
                "1.11.3",
                "1.10.2"
            },
            "datatables": {
                "1.10.22"
            }
        }

        if (
            name
            and version
            and version.lower() in outdated_versions.get(
                name.lower(), set()
            )
        ):
            add_finding(
                findings,
                f"Outdated {name} Version Detected",
                "Medium",
                "Technology",
                (
                    f"{name} version {version} was detected. "
                    "This version should be reviewed for known "
                    "security issues and upgrade availability."
                ),
                evidence,
                (
                    f"Review {name} security advisories and "
                    "upgrade to a currently supported version."
                )
            )

    # --------------------------------
    # Summary
    # --------------------------------

    severity_order = {
        "Critical": 0,
        "High": 1,
        "Medium": 2,
        "Low": 3,
        "Info": 4
    }

    findings.sort(
        key=lambda item: severity_order.get(
            item["severity"], 99
        )
    )

    summary = {
        "total": len(findings),
        "critical": sum(
            1 for f in findings
            if f["severity"] == "Critical"
        ),
        "high": sum(
            1 for f in findings
            if f["severity"] == "High"
        ),
        "medium": sum(
            1 for f in findings
            if f["severity"] == "Medium"
        ),
        "low": sum(
            1 for f in findings
            if f["severity"] == "Low"
        )
    }

    return {
        "summary": summary,
        "findings": findings
    }
