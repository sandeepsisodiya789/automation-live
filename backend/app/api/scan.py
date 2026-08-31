from fastapi import APIRouter
from pydantic import BaseModel

from backend.app.services.tech_detector import detect_technologies
from backend.app.services.recon import run_recon
from backend.app.services.security_headers import scan_security_headers
from backend.app.services.findings import analyze_findings
from backend.app.services.vulnerability_intel import analyze_vulnerabilities

router = APIRouter(
    prefix="/scan",
    tags=["Scanning"]
)


class ScanRequest(BaseModel):
    target: str


@router.post("/technology")
def technology_scan(request: ScanRequest):
    return detect_technologies(request.target)


@router.post("/recon")
def recon_scan(request: ScanRequest):
    return run_recon(request.target)


@router.post("/security-headers")
def security_headers_scan(request: ScanRequest):
    return scan_security_headers(request.target)


@router.post("/full")
def full_scan(request: ScanRequest):

    recon_result = run_recon(request.target)

    all_technologies = []

    for asset in recon_result.get("results", []):
        if asset.get("live"):
            all_technologies.extend(
                asset.get("technologies", [])
            )
    vulnerability_results = analyze_vulnerabilities(
        all_technologies
    )

    header_results = []

    for asset in recon_result.get("results", []):
        if not asset.get("live"):
            continue

        try:
            headers = scan_security_headers(
                asset["url"]
            )

            header_results.append({
                "domain": asset["domain"],
                "url": asset["url"],
                **headers
            })

        except Exception:
            pass

    # Findings
    all_findings = []

    for header_result in header_results:
        finding_result = analyze_findings(
            all_technologies,
            header_result
        )

        for finding in finding_result["findings"]:
            finding["domain"] = header_result["domain"]
            all_findings.append(finding)

    summary = {
        "total": len(all_findings),
        "critical": sum(
            1 for f in all_findings
            if f["severity"] == "Critical"
        ),
        "high": sum(
            1 for f in all_findings
            if f["severity"] == "High"
        ),
        "medium": sum(
            1 for f in all_findings
            if f["severity"] == "Medium"
        ),
        "low": sum(
            1 for f in all_findings
            if f["severity"] == "Low"
        )
    }

    return {
    "target": request.target,
    "recon": recon_result,
    "security_headers": header_results,
    "findings": {
        "summary": summary,
        "items": all_findings
    },
    "vulnerabilities": vulnerability_results
}
