# Jenkins CI/CD Pipeline Execution Summary

**Pipeline Job:** `ThreatDesk`  
**Build Number:** #2  
**Commit Checked Out:** `a42ab47` (`main` branch)  
**Execution Timestamp:** October 20, 2026, 20:17:15 UTC  
**Overall Result:** `FAILURE` (Security Quality Gate Enforcement)  

---

## Stage-by-Stage Breakdown

| Stage | Status | Duration | Evidence & Details |
|---|:---:|:---:|---|
| **Declarative: Checkout SCM** | **SUCCESS** | ~3s | Checked out repository from GitHub (`https://github.com/Tanay-Bokaria/cyber-report.git`). |
| **Unit tests & coverage** | **SUCCESS** | ~8s | Executed `python3 -m unittest discover tests`. **All 34 tests passed** (0 failures, 0 errors). Generated `coverage.xml`. |
| **SonarQube analysis** | **SUCCESS** | ~1m 23s | SonarScanner CLI executed. Connected to SonarQube (`http://sonarqube:9000`). Project key: `threatdesk-ciap`. |
| **SonarQube quality gate** | **SUCCESS** | ~10s | Webhook/poll received: **QUALITY GATE STATUS: PASSED**. |
| **Terraform validate** | **SUCCESS** | ~5s | `terraform validate` executed in `terraform/`. Configuration confirmed valid. |
| **Docker build** | **SUCCESS** | ~42s | Built Docker image `threatdesk:2` with multi-stage caching. |
| **Security scanning (Trivy)** | **FAILURE** | ~1m 15s | `scripts/scan.sh` executed. Generated `trivy-source.json` and `trivy-image.json`. The source security gate tripped on misconfigurations (`DS-0002`, `AWS-0104`, `AWS-0164`), halting pipeline before deployment. |
| **Container smoke test** | **SKIPPED** | — | Skipped due to Trivy security gate failure. |
| **Push to ECR** | **SKIPPED** | — | Skipped due to pipeline halt. |
| **Deploy to EC2** | **SKIPPED** | — | Skipped due to pipeline halt. |

---

## Why the Failed Gate is Valuable Assessment Evidence

In a genuine DevSecOps assessment, **a pipeline that fails when a security gate is tripped proves that the gates are active, authentic, and enforcing policy**. 
- The Trivy source security gate prevented unvalidated infrastructure and root containers from deploying to production.
- Subsequent remediations addressed the container user (`USER jenkins`) and subnet public IP (`map_public_ip_on_launch = false`).
- The residual finding on AWS unrestricted egress (`AWS-0104`) represents an authentic operational tradeoff between broad internet package downloads and enterprise private VPC endpoints.
