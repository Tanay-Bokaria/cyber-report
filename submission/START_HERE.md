# Tanay — start here

Your assigned topic is an Evolutionary SDLC Model for Continuous Development of a Cyber Threat Reporting Platform. Roll number: 6.

## What is prepared

- ThreatDesk website with private incident reporting, tracking and administrator review.
- 34 locally passing automated tests and the actual test output.
- Docker, Jenkins, Terraform AWS and SonarQube/Trivy configuration.
- 16-page editable Word report plus PDF, and 14-slide editable PPT.
- Editable architecture and CI/CD diagrams, project task board, security assessment and demo script.

## First action on your Windows laptop

1. Extract the ZIP and open PowerShell inside its cyber-report folder.
2. With Docker Desktop installed and running, enter:

```powershell
powershell -ExecutionPolicy Bypass -File .\START_DOCKER.ps1 -WithDevOps
```

3. Visit http://localhost:8000. The administrator password is in the generated .env file. Keep it private.

If you only want the website first, omit -WithDevOps. If Docker is unavailable but Python is installed, double-click START_WINDOWS.bat.

## The remaining work

Follow docs/MINIMUM_STEPS.md inside the ZIP, in order:

1. Publish your GitHub repository and configure the local Jenkins/SonarQube accounts.
2. Review and run Terraform for Ubuntu EC2 and ECR, then enable Jenkins ECR push/deployment. Demonstrate the website at the public instance IP on port 8000. AWS may charge for resources.
3. Run real scans, resolve failures, and capture genuine Docker/Jenkins/AWS/security screenshots.
4. Record the supplied demo script, publish the video, add links/evidence to the report/PPT, complete faculty/institution fields and personalize the reflection.

The website API is locally tested. Browser verification, Docker, Jenkins, Terraform, AWS and security scanning have NOT been executed in the preparation environment. This is a prepared package, not a claim that the entire assignment is ready to submit. No fake screenshots or scan results are included.

Do not send passwords, tokens or AWS secret keys in chat. Sign in directly on the relevant service. The report and PPT already identify pending evidence so it can be completed accurately.

Submit before 17 October 2026 at 13:00 IST. After assessment, destroy AWS resources to stop ongoing charges.
