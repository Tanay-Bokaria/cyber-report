# ThreatDesk CIAP — Final Project Readiness Table

**Student Name:** Tanay Bokaria  
**Roll No:** 6 | **Class:** TYCS  
**Project:** ThreatDesk — Evolutionary Cyber Threat Incident Intake & DevSecOps Platform  
**SDG Alignment:** SDG 9: Industry, Innovation, and Infrastructure (Target 9.1 & 9.c: Resilient and Secure Digital Infrastructure)  
**Date:** October 21, 2026  
**Final Git Commit:** `b9c1359` (branch `main`)  

---

## Comprehensive Requirement Verification Matrix

| Requirement / Component | Verified Actual Evidence | Status | Current Status & Remaining Limitation |
|---|---|:---:|---|
| **1. Application Ready & Welcome Flow** | Standard Python runtime (`app.py`, `web/index.html`). Dedicated welcome screen with "Continue as Guest" and "Admin Login". Corrected text copy: *"Cyber incident reporting and tracking"*, *"private tracking"*, *"private tracking key"*, and SHA-256 hash notice. | **PASSED** | Fully verified and operational. Serves on `http://localhost:8000` (dev server), `http://localhost:8001` (demo container), and `http://3.109.2.8:8000` (AWS EC2). |
| **2. Automated Test Suite** | 41 automated unit and security regression tests (`tests/test_app.py`). Covers input validation, CSRF tokens, rate limiting, tracking key privacy, authentication, welcome page, and health endpoints. | **PASSED** | All 41 tests passing (`Ran 41 tests in 3.227s — OK`). 100% clean test pass. |
| **3. SonarQube SAST Code Quality** | Project `threatdesk-ciap` scanned via SonarScanner CLI. Overall Code: Quality Gate PASSED, 0 Bugs, 0 Vulnerabilities, 1 Low issue (HTTP instead of HTTPS), 68.2% test coverage, 0.0% duplication. | **PASSED / AUDITED** | Accessible at `http://localhost:9000/dashboard?id=threatdesk-ciap`. Automated Build #3 halted on SonarQube default New Code quality gate policy (<80% coverage on new UI commits). |
| **4. Docker Container Hardening** | `Dockerfile` migrated from `python:3.13-slim` to `python:3.12-alpine`. Non-root user `threatdesk` (UID 10001:10001), read-only rootfs, tmpfs `/tmp`, and `/health` probe. | **PASSED** | Eliminates 22 Debian base image CVEs. Container runs healthy with SQLite volume mounted at `/data/reports.db`. |
| **5. Trivy Security Scanning** | Deployed image `threatdesk:v1.2-final` scanned with Trivy v0.72.0 (`submission-evidence/trivy-image-final.json`). Zero High and zero Critical vulnerabilities. | **PASSED (0 High/Crit)** | Total 7 findings: 6 Medium (1 zlib, 5 pip) and 1 Low (1 pip). Upstream vendor fixes pending. Filesystem misconfigurations identified and documented. |
| **6. Jenkins CI/CD Automation** | Jenkins LTS JDK21 running as unprivileged user `jenkins` (UID 1000). Executed Build #2 (Trivy source gate halt) and Build #3 (SonarQube new-code quality gate halt). | **AUDITED & HONEST** | Real DevSecOps gates strictly enforced rather than bypassed. Sanitized logs archived in `submission-evidence/`. |
| **7. Terraform IaC Provisioning** | 11 AWS resources authored, validated, and provisioned in `ap-south-1` using non-root IAM user `threatdesk-deployer`. | **PASSED** | Read-only `terraform state list` and `terraform output` verified. Original apply log retained in `submission-evidence/terraform-apply.log`. |
| **8. AWS EC2/ECR Deployment** | Remediated image `threatdesk:v1.2-final` pushed to ECR and deployed to Ubuntu EC2 `i-01905e027a94c6bdb`. | **LIVE & HEALTHY** | Live website: `http://3.109.2.8:8000` (HTTP 200). Health probe: `http://3.109.2.8:8000/health` (HTTP 200). Ingress restricted to student IP (`106.222.207.17/32`). |
| **9. Free Tier & Financial Safeguards** | Verified Free Tier usage via AWS Free Tier API (`get-free-tier-usage`). Uses Free Tier eligible shapes (`t3.micro`, 12GB gp3 EBS, ECR, in-use public IP). | **VERIFIED** | Zero paid upgrades, zero out-of-pocket charges, and zero billing overages incurred. |
| **10. Jira DevSecOps Tracking** | 7 DevSecOps tasks generated in CSV format (`submission-evidence/jira-devsecops-import.csv`) with full acceptance criteria and status guide. | **READY** | Ready for manual import into Jira project `CyberShield SEP` (key `CS`). |
| **11. Video Demonstration & Script** | Timed 6–8 minute walkthrough script (`submission-evidence/DEMO_SCRIPT.md`) structured across 6 phases aligned with SDG 9. | **READY** | Script matches actual application flow, test results, pipeline gate stops, and cloud endpoints. |
| **12. Submission Evidence Archive** | Complete sanitized ZIP package (`ThreatDesk_Final_Handoff.zip`) prepared in parent directory. | **READY** | Verified archive excluding all secrets, credentials, `.env`, `.git`, and runtime caches. |
