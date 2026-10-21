# ThreatDesk DevSecOps Jira Status Guide

| Summary | Recommended status | Reason |
|---|:---:|---|
| [DevSecOps] Docker containerization and health verification | **Done** | Production Alpine container built, non-root UID 10001, volume mounted, /health returns 200; demo container isolated on port 8001. |
| [DevSecOps] Jenkins pipeline execution and troubleshooting | **In Progress** | Build #2 passed stages 1-5; halted at Trivy gate due to source findings; smoke test and deploy were skipped; source findings remain. |
| [DevSecOps] SonarQube analysis and quality-gate review | **Done** | Quality gate passed (0 Blocker, 0 Critical); Overall Code shows 1 Low issue (HTTP), 68.2% coverage, 0.0% duplication. |
| [DevSecOps] Trivy scanning, remediation and vulnerability report | **Done** | Alpine base image eliminated all High/Critical CVEs (gate passed); latest scan shows 7 findings (6 Medium, 1 Low). |
| [DevSecOps] Terraform infrastructure validation and planning | **Done** | 11 resources validated, least-privilege IAM deployer configured, tfplan generated with 0 destroy/drift. |
| [DevSecOps] AWS EC2/ECR deployment and verification | **Done** | Provisioning and deployment verified live at http://3.109.2.8:8000; Free Tier eligible shapes with persistent database. |
| [DevSecOps] DevSecOps report, PPT and demonstration evidence | **In Progress** | Submission artifacts, diagrams, and demo script generated; recording and screenshots pending student execution. |
