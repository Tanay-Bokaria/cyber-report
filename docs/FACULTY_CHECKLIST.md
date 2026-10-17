# Faculty classroom checklist mapping

Based on the classroom photograph supplied on 15 October 2026. Student: Tanay Bokaria, Roll No. 6.

| Faculty requirement | Prepared files | Execution evidence still needed |
|---|---|---|
| Application ready | app.py, web/, tests/ | Browser demonstration |
| GitHub | Source and ignore rules | Actual repository URL and commit history |
| Dockerize the project | Dockerfile, compose.yaml | Build, running container and health check |
| Trivy image scan with report | scripts/scan.sh, scripts/summarize_scans.py | Genuine image scan, interpreted findings and screenshots |
| SonarQube SAST with report | sonar-project.properties, Jenkinsfile, devops/ | Genuine code scan, gate, hotspot review and screenshots |
| Jenkins CI/CD setup | Jenkinsfile, devops/, scripts/ | Actual successful stages and logs |
| Terraform creates Ubuntu EC2 | terraform/ | Plan/apply, Ubuntu instance and outputs |
| Run image pushed to ECR using Docker CLI | scripts/push_ecr.sh, scripts/deploy.sh, ECR and instance role in Terraform | ECR push/digest, EC2 login/pull/run |
| App on public instance IP and proper port | website_url output and port 8000 publishing | Website opened at http://PUBLIC_IP:8000 from the permitted source IP |

The package is configuration plus verified local tests. None of the cloud/scanner/pipeline entries above is marked complete without real evidence. Use docs/MINIMUM_STEPS.md for the execution sequence.
