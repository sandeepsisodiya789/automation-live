# ⚡ Automation Live

Automated Web Security & Technology Intelligence Platform.

Automation Live is a local security assessment platform that combines reconnaissance, asset discovery, technology fingerprinting, security-header analysis, findings generation, and NVD-based vulnerability intelligence into a single web dashboard.

> ⚠️ **Disclaimer:** This project is intended for authorized security testing, local labs, and systems you own or have explicit permission to assess.

---

## 🚀 Features

### Reconnaissance

- Live / dead asset detection
- Subdomain discovery using Subfinder
- Wildcard DNS detection
- HTTP / HTTPS availability checks
- HTTP status detection
- Concurrent asset checking

### Technology Intelligence

- Web server detection
- Backend technology detection
- PHP version detection
- JavaScript library detection
- CSS framework detection
- Technology version detection
- Confidence-based fingerprinting
- Evidence for detected technologies

### Security Analysis

- HTTP security-header analysis
- Content-Security-Policy detection
- Strict-Transport-Security detection
- X-Content-Type-Options detection
- X-Frame-Options detection
- Referrer-Policy detection
- Permissions-Policy detection
- Severity-based security findings

### Vulnerability Intelligence

- NVD-based CVE intelligence
- CPE-based technology matching
- Version-aware vulnerability matching
- CVSS severity and score extraction
- Potentially affected CVE identification
- Filtering of unrelated CVEs

### Dashboard

- React-based dashboard
- Live asset overview
- Technology intelligence table
- Vulnerability intelligence panel
- Security findings summary
- Security-header results
- Local demo target

---

## 🏗️ Architecture

```text
                    ┌──────────────────────┐
                    │    React Dashboard  │
                    │        :5173        │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │    FastAPI Backend  │
                    │        :8000        │
                    └──────────┬───────────┘
                               │
              ┌────────────────┼────────────────┐
              │                │                │
              ▼                ▼                ▼
       ┌─────────────┐  ┌──────────────┐  ┌───────────────┐
       │ Recon       │  │ Technology   │  │ Security      │
       │ Engine      │  │ Detector     │  │ Header Engine │
       └─────────────┘  └──────────────┘  └───────────────┘
              │                │                │
              └────────────────┼────────────────┘
                               ▼
                    ┌──────────────────────┐
                    │ Findings Engine      │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │ Vulnerability Intel  │
                    │       NVD / CPE      │
                    └──────────────────────┘


                    Local Demo Target
                         :9000
