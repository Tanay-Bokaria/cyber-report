# ThreatDesk Video Demonstration Script (6–8 Minutes)

**Presenter:** Tanay Bokaria (Roll No. 6, TYCS)  
**Topic:** Evolutionary SDLC for a Cyber Threat Reporting Platform  
**Target SDG:** SDG 9 (Industry, Innovation, and Infrastructure — Resilient & Secure Digital Infrastructure)  

---

### Phase 1: Introduction & Project Overview (0:00 – 1:00)
- **Visual:** Title slide / ThreatDesk homepage (`http://localhost:8000`).
- **Narration:**
  > "Hello, my name is Tanay Bokaria, Roll No. 6, TYCS. Today I am presenting ThreatDesk, an evolutionary cyber threat incident intake and DevSecOps platform developed for our Continuous Integration and Automated Pipelines (CIAP) project.
  > 
  > ThreatDesk addresses United Nations Sustainable Development Goal 9—specifically target 9.1 and 9.c—by establishing resilient, transparent, and secure digital infrastructure for cyber threat reporting. Rather than relying on unstructured communication or vulnerable web forms, ThreatDesk implements strict security controls, containerized isolation, and automated DevSecOps pipelines."

---

### Phase 2: Live Application & Security Controls (1:00 – 2:30)
- **Visual:** Browser showing `http://localhost:8000`. Submit a synthetic incident report, then look up via tracking key, then open `/admin`.
- **Narration:**
  > "Let's observe the core application. ThreatDesk provides a structured public intake form for indicators of compromise, such as synthetic phishing URLs or credential harvesting attempts.
  > 
  > When a report is submitted, the application validates input length, sanitizes payload rendering to eliminate XSS, generates a CSRF verification token, and issues a private tracking key. The server stores only the SHA-256 hash of this tracking key—ensuring that even database administrators cannot correlate public tracking requests without the user's secret key.
  > 
  > In the authenticated Admin Dashboard, security analysts can review open incidents, filter by severity, and update status. Every transition creates an immutable audit trail entry with precise timestamps and reviewer identity."

---

### Phase 3: Automated Testing & SonarQube SAST (2:30 – 4:00)
- **Visual:** Terminal showing `python -m unittest discover tests`, then switch to browser `http://localhost:9000/dashboard?id=threatdesk-ciap`.
- **Narration:**
  > "Quality and security are enforced at every commit. First, our automated test suite comprises 34 comprehensive unit and security regression tests covering authentication, CSRF defense, indicator validation, and tracking key hashing. As you can see, all 34 tests execute and pass in under 2 seconds.
  > 
  > In our Jenkins CI/CD pipeline, the code is analyzed by SonarQube Community Edition. Looking at the dashboard for project `threatdesk-ciap`, our Quality Gate Status is **PASSED**, maintaining an 'A' rating in Reliability, Security, and Maintainability with zero blocker bugs and zero critical vulnerabilities."

---

### Phase 4: Container Security & Trivy Vulnerability Remediation (4:00 – 5:30)
- **Visual:** Terminal showing Trivy image scan comparison and `Dockerfile`.
- **Narration:**
  > "A central pillar of DevSecOps is vulnerability management. Initially, our application used `python:3.13-slim` based on Debian 13. A Trivy container scan revealed 22 HIGH-severity vulnerabilities—20 of which resided in upstream Debian base utilities with no available vendor fixes.
  > 
  > Following genuine DevSecOps remediation practices, we evaluated multiple candidate base images: Debian Bookworm, Alpine 3.24 on Python 3.13, and Alpine on Python 3.12. We discovered that Python 3.13 Alpine included 4 HIGH CVEs in bundled packages, whereas `python:3.12-alpine` was completely clean. 
  > 
  > By migrating to `python:3.12-alpine` and creating an unprivileged non-root user (`UID 10001`), we eliminated 100% of the image vulnerabilities, achieving a clean **0 HIGH / 0 CRITICAL** Trivy image scan."

---

### Phase 5: Infrastructure as Code & Billing Safeguards (5:30 – 7:00)
- **Visual:** VS Code showing `terraform/main.tf` and terminal running `terraform plan`.
- **Narration:**
  > "For cloud deployment, we authored a modular Terraform configuration in `ap-south-1` (Mumbai), provisioning 11 resources including an isolated VPC, public subnet, least-privilege security group, and an encrypted Ubuntu EC2 instance.
  > 
  > In the security group, we restricted egress from unrestricted all-traffic down to explicit ports: HTTPS 443 for AWS APIs and package updates, HTTP 80 for Ubuntu mirrors, and UDP/TCP 53 for DNS. We also created a dedicated, least-privilege non-root IAM user, `threatdesk-deployer`, strictly isolating cloud provisioning from the root account.
  > 
  > Finally, in our financial governance checks, programmatic verification detected that promotional credits had expired. Following responsible cloud engineering principles, we stopped prior to `terraform apply` to prevent unexpected out-of-pocket charges on our AutoPay card, while preserving the validated saved plan (`tfplan`) for immediate deployment when funding is approved."

---

### Phase 6: Conclusion & SDG 9 Reflection (7:00 – 8:00)
- **Visual:** Final slide / Summary table.
- **Narration:**
  > "In conclusion, ThreatDesk demonstrates an evolutionary SDLC that balances operational features, automated testing, static code analysis, container vulnerability remediation, and cloud governance. 
  > 
  > By honestly enforcing security gates and financial safeguards rather than bypassing them, we demonstrate genuine industry-aligned DevSecOps practices that advance the resilience and sustainability goals of SDG 9. Thank you."
