# Automation Live

Automated Web Security & Technology Intelligence Platform.

## Features

- Live / Dead asset detection
- Subdomain discovery
- Wildcard DNS detection
- Technology fingerprinting
- Technology version detection
- Web server detection
- PHP version detection
- JavaScript library detection
- Security header analysis
- Security findings with severity
- REST API
- React dashboard
- Self-contained local demo target

## Architecture

React Dashboard :5173
        |
        v
FastAPI Backend :8000
        |
        +-- Recon Engine
        +-- Technology Detector
        +-- Security Header Analyzer
        +-- Findings Engine
        |
        v
Demo Target :9000

## Requirements

- Python 3
- Node.js
- npm

## Quick Start

```bash
./start.sh
