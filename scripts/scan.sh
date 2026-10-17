#!/usr/bin/env bash
set -euo pipefail
mkdir -p evidence
trivy version > evidence/trivy-version.txt
# Trivy writes findings before the HIGH/CRITICAL gate fails. Failures never become a clean result.
trivy fs --skip-dirs .git --skip-dirs data --skip-dirs evidence --skip-dirs .scannerwork --skip-files .env --skip-files .env.ci --scanners vuln,secret,misconfig --format json --output evidence/trivy-source.json .
trivy image --scanners vuln --format json --output evidence/trivy-image.json "${1:-threatdesk:local}"
python3 scripts/summarize_scans.py
trivy fs --skip-dirs .git --skip-dirs data --skip-dirs evidence --skip-dirs .scannerwork --skip-files .env --skip-files .env.ci --scanners vuln,secret,misconfig --severity HIGH,CRITICAL --exit-code 1 .
trivy image --scanners vuln --severity HIGH,CRITICAL --exit-code 1 "${1:-threatdesk:local}"
