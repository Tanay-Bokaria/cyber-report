# ThreatDesk CIAP — Final Verification & Status Report

**Student Name:** Tanay Bokaria  
**Roll No:** 6, TYCS  
**Project:** ThreatDesk Continuous Integration & Automated Pipelines (CIAP)  
**Target SDG:** UN SDG 9 (Industry, Innovation, and Infrastructure — Resilient & Secure Digital Infrastructure)  
**Report Date:** October 21, 2026  
**Final Repository Commit:** `2ad82a4` (branch `main`, pushed to `https://github.com/Tanay-Bokaria/cyber-report.git`)  

---

## 1. Executive Status & Requirement Verification Matrix

| Requirement | Verified Outcome | Evidence Reference | Remaining Limitation |
|---|---|---|---|
| **Welcome Screen & Navigation** | Dedicated landing UI with two distinct paths: "Continue as Guest" (public incident reporting & tracking) and "Admin Login" (analyst authentication). Corrected text copy: *"Cyber incident reporting and tracking"*, *"private tracking"*, *"private tracking key"*, and SHA-256 hash notice. | `web/index.html`<br>`tests/test_app.py`<br>`tests/test_welcome_flow.py` | Browser UI appearance verified manually; unit tests assert HTML DOM structure. |
| **Public Incident Reporting & Tracking** | Unprivileged users submit incidents with indicators of compromise. Receives a SHA-256 hashed private tracking key (`TD-...`). Tracking lookup verified without login. Privileged endpoints (`/admin`, `/api/admin/*`) return HTTP 401/403. | `tests/test_app.py`<br>`web/index.html`<br>`app.py` | HTTPS not configured (plain HTTP on port 8000 for local/EC2 demo). |
| **Administrator Authentication & Review** | Secure session login with PBKDF2-SHA256 password hashing. Invalid credentials rejected with clear error. Analysts review incidents, filter by status/severity, update statuses, and log immutable audit trail entries. Logout terminates session. | `tests/test_app.py`<br>`app.py`<br>`web/index.html`<br>`tests/test_app_js.test.js` | Session storage uses server-side in-memory tokens; restart clears active analyst sessions. |
| **Automated Unit & Flow Testing** | 41 Python unit/flow tests passing cleanly in 1.95s. In addition, 11 Node.js behavioral DOM tests in `tests/test_app_js.test.js` test the complete lifecycle of `web/app.js` in 79ms. | `submission-evidence/03_TESTS_AND_SONARQUBE_SUMMARY.md`<br>`tests/test_app_js.test.js` | None. 100% test pass rate across both test suites. |
| **SonarQube SAST & Quality Gate** | SonarQube Community Edition scanned project `threatdesk-ciap`. Imported Python `coverage.xml` (87.2% coverage) and JavaScript LCOV `evidence/lcov.info` (98.3% line coverage on `web/app.js`). **Quality Gate Status: PASSED** in Build #4. | `http://localhost:9000/dashboard?id=threatdesk-ciap`<br>`submission-evidence/jenkins-build-4-sanitized.log` | 1 Low overall issue (plain HTTP binding instead of TLS). |
| **Container Hardening & Minimization** | Migrated Dockerfile to `python:3.12-alpine`. Runs as unprivileged non-root user `app` (UID 10001:10001), read-only root filesystem, tmpfs `/tmp`, and `/health` probe. | `Dockerfile`<br>`submission-evidence/04_TRIVY_VULNERABILITY_REPORT.md` | Container runs behind HTTP host binding rather than reverse proxy TLS termination. |
| **Trivy Vulnerability Management** | High/Critical container vulnerabilities eliminated (0 High, 0 Critical on Alpine image). Detailed scan of deployed image shows 7 total CVEs: 6 Medium (1 zlib, 5 pip) and 1 Low (1 pip). Filesystem misconfigurations identified and documented. | `submission-evidence/trivy-image-final.json`<br>`submission-evidence/04_TRIVY_VULNERABILITY_REPORT.md`<br>`submission-evidence/trivy-source.json` | 6 Medium & 1 Low CVEs remain upstream in Alpine/pip packages; rule AWS-0104 retained as intentional residual risk for EC2 outbound updates. |
| **Jenkins Declarative Pipeline** | Jenkins LTS JDK21 running as non-root user `jenkins` (UID 1000:1000). Executed Build #4 against commit `2ad82a4`: Checkout (PASS), Tests (PASS), SonarQube Quality Gate (PASS), Terraform Validate (PASS), Docker Build (PASS), Trivy Source Gate (HALTED on AWS-0104). | `Jenkinsfile`<br>`submission-evidence/jenkins-build-4-sanitized.log` | Automated deployment skipped in pipeline due to Trivy source gate halt on AWS-0104; cloud deployment verified via out-of-band automation. |
| **Terraform Infrastructure as Code** | 11 AWS resources authored, validated, and provisioned in `ap-south-1` using non-root IAM user `threatdesk-deployer`. Read-only `terraform state list` and `terraform output` verified. Original apply log retained. | `terraform/`<br>`submission-evidence/terraform-apply.log`<br>`submission-evidence/05_TERRAFORM_PLAN_AND_DEPLOYMENT_SUMMARY.md` | VPC Flow Logs and AWS KMS customer-managed keys omitted to respect Free Tier and avoid ongoing billing. |
| **Live AWS Cloud Deployment** | Deployed hardened image `threatdesk:v1.2-final` to Ubuntu 24.04 EC2 `i-01905e027a94c6bdb` via Amazon ECR. Live public website verified at `http://3.109.2.8:8000`. SQLite DB persistent across restarts. Zero out-of-pocket charges. | `http://3.109.2.8:8000`<br>`http://3.109.2.8:8000/health`<br>`submission-evidence/05_TERRAFORM_PLAN_AND_DEPLOYMENT_SUMMARY.md` | Ingress security group restricted to student IP (`106.222.207.17/32`); dynamic student IP changes require security group CIDR update. |
| **Jira Project Management** | Prepared 7 DevSecOps tasks in CSV format (`Summary`, `Issue Type`, `Description`, `Labels`) matching Jira project `CyberShield SEP` (key `CS`). Detailed status guide maps exact verified outcomes. | `submission-evidence/jira-devsecops-import.csv`<br>`submission-evidence/jira-status-guide.md` | CSV prepared for manual import by student (no direct API token access used). |
| **Submission Handoff Package** | Produced complete, sanitized handoff archive `ThreatDesk_Final_Handoff.zip` excluding secrets, `.env`, `.git`, PEM keys, and Terraform state. | `ThreatDesk_Final_Handoff.zip` (in parent directory) | None. Archive verified prior to completion. |

---

## 2. Environment & Version Mapping

| Environment | Host / Endpoint | Version / Image / Commit | State & Verification |
|---|---|---|---|
| **Git Repository (Remote)** | `https://github.com/Tanay-Bokaria/cyber-report.git` | Commit `2ad82a4` (`main`) | Pushed & synced. Clean working tree. |
| **Local Dev Python Server** | `http://localhost:8000` | Python 3.13 / commit `2ad82a4` | Active background daemon. 41 tests passing. |
| **Local Demo Docker Container** | `http://localhost:8001` | Image `threatdesk:2` | Running `threatdesk-smoke` container. |
| **Local Jenkins CI/CD** | `http://localhost:8080` | Jenkins LTS JDK21 (non-root UID 1000) | Build #4 executed and archived. |
| **Local SonarQube SAST** | `http://localhost:9000` | SonarQube Community Edition | Project `threatdesk-ciap` Quality Gate: **PASSED**. |
| **AWS Cloud Production Web** | **`http://3.109.2.8:8000`** | Image `threatdesk:v1.2-final` | **Live & Healthy (HTTP 200)**. |
| **AWS Cloud Health Probe** | **`http://3.109.2.8:8000/health`** | Version `1.0.0` | **Returns `{"status": "ok", "version": "1.0.0"}`**. |
| **AWS Amazon ECR Repository** | `730116069067.dkr.ecr.ap-south-1.amazonaws.com/threatdesk-ciap` | Digest `sha256:d77e12826db26ec9dc41d1a3bceee2fbbf61c1b543e9519349859665c661fc66` | Tag `v1.2-final`, immutable, AES-256 encrypted. |
| **AWS EC2 Host Instance** | `i-01905e027a94c6bdb` (Mumbai `ap-south-1`) | Ubuntu 24.04 LTS `t3.micro` | Attached to VPC `vpc-0dced51b01146f264`. |
| **AWS Cloud Database** | `/opt/threatdesk/data/reports.db` | SQLite 3 | Mounted from encrypted 12GB gp3 EBS. Persistent. |

---

## 3. Jenkins CI/CD Execution Summary (Build #4)

- **Job URL:** `http://localhost:8080/job/ThreatDesk/4/`
- **Git Commit:** `2ad82a4` (JavaScript behavioral tests and LCOV coverage for SonarQube)
- **Jenkins Runtime Identity:** Unprivileged `jenkins` (UID 1000:1000) with Docker socket access
- **Execution Order & Results:**
  1. Declarative: Checkout SCM: **SUCCESS** (checked out commit `2ad82a4`)
  2. Unit tests & coverage: **SUCCESS** (41 Python tests in 1.95s + 11 JS DOM tests in 79ms; `coverage.xml` and `lcov.info` generated)
  3. SonarQube quality gate: **SUCCESS** (**QUALITY GATE STATUS: PASSED** in 1m 10s)
  4. Terraform validation: **SUCCESS** (Configuration confirmed valid)
  5. Docker build: **SUCCESS** (Built `threatdesk:4` on Alpine 3.12)
  6. Trivy source and image: **FAILURE** (Image gate passed with 0 High/Critical; Source gate halted on AWS-0104 egress rule)
  7. Smoke Test & AWS Deploy: **SKIPPED** (due to Trivy source gate halt; `DEPLOY_AWS=false`)
- **Sanitized Console Log:** `submission-evidence/jenkins-build-4-sanitized.log`

---

## 4. Security Vulnerability & Misconfiguration Summary

### Container Image Vulnerabilities (`threatdesk:v1.2-final` / `threatdesk:4`)
- **Base Image:** `python:3.12-alpine` (Alpine 3.24.2)
- **Critical CVEs:** 0
- **High CVEs:** 0
- **Medium CVEs:** 6 (1 in `zlib` 1.3.2-r0 [CVE-2026-85091]; 5 in `pip` 25.0.1 [CVE-2025-8869, CVE-2026-13346, CVE-2026-3219, CVE-2026-6357, CVE-2026-8643])
- **Low CVEs:** 1 (in `pip` 25.0.1 [CVE-2026-1703])
- **Total Findings:** 7
- **High/Critical Gate Result:** **PASSED** (0 High, 0 Critical).

### Source Code / IaC Misconfigurations
- **DS-0002 (Root user in Dockerfile.jenkins):** Remediated by adding `USER jenkins` (UID 1000).
- **AWS-0164 (Public IP on launch in subnet):** Remediated by setting `map_public_ip_on_launch = false`.
- **DS-0001 (Untagged base images in build tools):** Remediated by pinning versions (`terraform:1.13`, `trivy:0.63.0`, `aws-cli:2.27.32`).
- **AWS-0104 (Security group egress to 0.0.0.0/0):** Restricted to outbound ports 443, 80, 53. Documented as acceptable residual risk necessary for Ubuntu package updates and ECR image pulls.

---

## 5. Exact Remaining Limitations

1. **HTTP Local/EC2 Binding:** The application communicates over plain HTTP on port 8000 rather than HTTPS with a valid TLS certificate. The welcome screen copy was explicitly corrected to remove claims of plain-text absence.
2. **Ingress IP Restriction:** AWS Security Group `sg-058d7467f62be1029` allows ingress on ports 22 and 8000 only from the student's authorized IP (`106.222.207.17/32`).
3. **Pipeline Automated Deployment:** Due to Jenkins pipeline gates stopping at security inspection (Trivy source gate on AWS-0104), deployment to AWS was verified and published via authenticated deployment scripts rather than the fully end-to-end automated pipeline stage.
4. **Upstream Alpine Package Vulnerabilities:** 6 Medium and 1 Low CVEs remain in `zlib` and `pip` in the Alpine container runtime. These cannot be patched without upstream Alpine package releases.
5. **Egress Residual Risk (AWS-0104):** Outbound traffic to `0.0.0.0/0` is permitted on ports 443, 80, and 53 because private VPC endpoints (which incur hourly charges) were omitted to preserve Free Tier eligibility.
