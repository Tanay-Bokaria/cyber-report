# Evidence & Screenshot Capture Checklist

This checklist details the exact screenshots, URLs, and commands to capture for your final project report, presentation slides, and submission portfolio.

---

## Screenshot Matrix

| # | Screen / Evidence Item | Exact URL or Terminal Command | What to Highlight in the Screenshot |
|---|---|---|---|
| **1** | **ThreatDesk Public Intake** | `http://localhost:8000` | Incident intake form, category dropdown, synthetic phishing report entry, clean UI styling. |
| **2** | **Private Tracking Key Receipt** | `http://localhost:8000` (after submit) | Generated tracking key modal/banner (`TD-...`), SHA-256 hashed tracking notice, private status lookup. |
| **3** | **Admin Dashboard & Audit Trail** | `http://localhost:8000/admin` | Authenticated session, incident list, severity filter, audit log trail showing status update timestamp. |
| **4** | **Automated Test Results (34 Tests)** | `python -m unittest discover tests` | Terminal showing `Ran 34 tests in 1.882s — OK`. 100% test success rate. |
| **5** | **SonarQube Quality Gate Passed** | `http://localhost:9000/dashboard?id=threatdesk-ciap` | Green **PASSED** Quality Gate badge, 0 Bugs, 0 Vulnerabilities, Code Smells rating A. |
| **6** | **Jenkins Pipeline Build #2** | `http://localhost:8080/job/ThreatDesk/2/` | Stage view showing Checkout, Unit Tests, SonarQube, Terraform Validate, Docker Build passing, and Trivy gate. |
| **7** | **Trivy Image Scan Clean Pass (0 CVEs)** | `docker exec devops-jenkins-1 trivy image threatdesk:local` | Report table showing `threatdesk:local (alpine 3.24.2)`, Total Vulnerabilities: 0. |
| **8** | **Terraform Validation & Saved Plan** | `terraform -chdir=terraform validate`<br>`terraform -chdir=terraform plan` | Output showing `Success! The configuration is valid.` and `Plan: 11 to add, 0 to change, 0 to destroy.` |
| **9** | **AWS Non-Root Identity Verification** | `aws sts get-caller-identity --profile threatdesk-deployer` | Terminal showing non-root IAM user `threatdesk-deployer` and account `730116069067`. |
| **10** | **Docker Containers Status** | `docker ps` | Running containers table: `threatdesk:local`, `devops-jenkins-1`, `devops-sonarqube-1` all active and healthy. |
