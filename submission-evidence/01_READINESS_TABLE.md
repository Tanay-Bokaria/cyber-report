# ThreatDesk CIAP — Final Project Readiness Table

**Student Name:** Tanay Bokaria  
**Roll No:** 6 | **Class:** TYCS  
**Project:** ThreatDesk — Evolutionary Cyber Threat Incident Intake & DevSecOps Platform  
**SDG Alignment:** SDG 9: Industry, Innovation, and Infrastructure (Target 9.1 & 9.c: Resilient and Secure Digital Infrastructure)  
**Date:** October 21, 2026  

---

## Comprehensive Requirement Verification Matrix

| Requirement / Component | Verified Actual Evidence | Status | Current Status & Remaining Limitation |
|---|---|:---:|---|
| **1. Application Ready** | Standard Python runtime (`app.py`, `web/index.html`). SQLite persistence at `/data/reports.db`. Input validation, CSRF tokens, SHA-256 tracking key hashes, sanitized rendering, export endpoints. | **PASSED** | Fully verified and operational. Serves on `http://localhost:8000` (and `http://localhost:8001` in demo container). |
| **2. Automated Test Suite** | 34 automated unit and security regression tests (`tests/test_app.py`). Tested standalone, in Python 3.13, and in Python 3.12 Alpine container. | **PASSED** | All 34 tests passing (`Ran 34 tests in 1.88s — OK`). 100% success rate. |
| **3. SonarQube SAST Code Quality** | Project `threatdesk-ciap` scanned in Jenkins Build #2. Quality Gate verified via SonarScanner CLI. | **PASSED** | **Quality Gate Status: PASSED**. 0 Blocker, 0 Critical issues. Hotspots reviewed. Accessible at `http://localhost:9000/dashboard?id=threatdesk-ciap`. |
| **4. Docker Containerization & Health** | Production `Dockerfile` migrated to `python:3.12-alpine`. Multi-stage layer caching, non-root execution (`10001:10001`), read-only root filesystem, tmpfs `/tmp`, native healthcheck (`/health`). | **PASSED** | Application container builds cleanly and runs healthy (`threatdesk:local`). Standalone demo container `threatdesk-smoke` healthy on port 8001. |
| **5. Container Vulnerability Gate (Trivy Image)** | Trivy image scan against `threatdesk:local`. Remediation: replaced `python:3.13-slim` (22 HIGH CVEs) with `python:3.12-alpine`. | **PASSED** | **0 HIGH / 0 CRITICAL vulnerabilities** (0 total CVEs). Trivy image security gate passes with exit code 0. |
| **6. Source Code Security Gate (Trivy FS)** | Trivy filesystem misconfiguration & secret scan across repo. | **BLOCKED (GENUINE)** | Fixed `DS-0002` (Jenkins non-root) and `AWS-0164` (Subnet public IP). Residual critical finding on `AWS-0104` (Egress CIDR `0.0.0.0/0`) preserved honestly without suppression. |
| **7. CI/CD Pipeline (Jenkins)** | Declarative `Jenkinsfile` in `devops-jenkins-1` (`http://localhost:8080`). Executed Build #2 against commit `a42ab47`. | **EXECUTED (PARTIAL)** | Stages 1–6 (Checkout, Unit Tests, SonarQube, Terraform Validate, Docker Build) passed. Pipeline halted at Trivy source security gate before cloud push/deploy. |
| **8. Infrastructure as Code (Terraform)** | 11 declarative resources in `terraform/main.tf`. Validated via `terraform validate`. Saved execution plan (`tfplan`) generated in `ap-south-1`. | **PASSED (PLAN SAVED)** | Validation: `Success! The configuration is valid.` Plan: 11 to add, 0 to change, 0 to destroy. Configured with dedicated non-root IAM user `threatdesk-deployer`. |
| **9. Cloud Hosting / AWS Deployment** | Deployed on AWS Mumbai (`ap-south-1`) via Terraform. Ubuntu 24.04 EC2 (`i-01905e027a94c6bdb`), ECR repo (`threatdesk-ciap`), dedicated IAM user (`threatdesk-deployer`). | **PASSED (DEPLOYED)** | **Live & Healthy**: Website accessible at `http://3.109.2.8:8000`. ECR image pulled via instance IAM profile. Container healthy with SQLite persistence at `/data/reports.db`. Free Tier verified. |
| **10. Demonstration & Assessment Package** | Complete submission evidence package: timed demo script (6–8 min), evidence checklist, readiness table, Mermaid diagrams, and sanitized project archive. | **PASSED** | Ready for submission, presentation, and video recording. |
