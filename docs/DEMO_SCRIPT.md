# Demonstration recording script

Use synthetic incidents only. Hide passwords, analysis tokens, tracking keys, private keys, AWS credentials and unrelated personal tabs. Keep the private receipt download out of the recording. Do not claim a scan passed if it failed or did not run.

| Time | Show | Suggested narration |
|---|---|---|
| 0:00–0:30 | Overview and title | I am Tanay Bokaria. My assigned topic is an evolutionary SDLC for a cyber threat reporting platform. ThreatDesk supports structured incident reporting and secure digital infrastructure under SDG 9. |
| 0:30–1:30 | Submit synthetic phishing report, then track with hidden key | The public form validates input. A private tracking key restricts status lookup. Submitted indicators remain plain text and the system does not visit them. |
| 1:30–2:10 | Authenticated admin dashboard, filter and status update | Administrator access protects report details. A status update creates an audit entry. Severity is user supplied and needs human review. |
| 2:10–2:45 | GitHub code and real commit history; task board | The repository contains the implementation, tests and delivery configuration. The board distinguishes completed work from pending deployment evidence. |
| 2:45–3:15 | Dockerfile, `docker ps`, `/health` | The application container runs without root and stores its SQLite database in a volume. A health check verifies the service. |
| 3:15–4:00 | Real Jenkins build stages and logs | Jenkins runs tests, SonarQube, Terraform validation, Docker build and Trivy. Deployment runs only after required gates pass and when the AWS parameter is enabled. State your actual result. |
| 4:00–4:40 | Terraform files, redacted plan and EC2 result | Terraform provisions an isolated network and an encrypted Ubuntu EC2 disk. Docker pulls the image from ECR and exposes the app on the public instance IP at port 8000. Access is restricted to my /32. |
| 4:40–5:30 | SonarQube project and Trivy artifacts | Describe actual finding counts, severity, affected target, plausible threat and fix. If no issues are detected, state scan scope, date and limitations. |
| 5:30–6:00 | Architecture diagram and conclusion | Explain the actual iteration and one problem you resolved. A single-node database and temporary sessions limit availability and scale. Future work includes TLS ingress, centralized identity and backups. |

Capture a full working run after resolving failures. A failed scan is valid evidence of a finding but does not prove a successful gated deployment. Explain any accepted residual risks accurately. Copy the published video URL into the report.
