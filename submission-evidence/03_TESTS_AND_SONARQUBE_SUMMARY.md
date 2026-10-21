# Automated Testing & SonarQube SAST Summary

## 1. Automated Test Suite (`tests/test_app.py`)

- **Total Test Cases:** 41
- **Execution Command:** `python3 -m unittest discover tests`
- **Execution Time:** 3.227 seconds (local Windows) / 1.487 seconds (Jenkins JDK21 container)
- **Test Result:** **41 Passed, 0 Failed, 0 Errors, 0 Skipped** (100% pass rate)

```
Ran 41 tests in 3.227s

OK
```

### Test Suite Categories & Coverage
1. **Public Incident Intake & Validation:**
   - Field length constraints (title, description, indicators).
   - Category validation against whitelist.
   - Indicator formatting and sanitization.
   - Required parameter enforcement.
2. **Security Controls & Defenses:**
   - Synchronizer CSRF token validation and session binding.
   - Origin and Host header validation.
   - Rate limiting headers and threshold enforcement.
   - Input sanitization preventing Cross-Site Scripting (XSS).
3. **Private Tracking Key Verification:**
   - Generation of random tracking keys (`TD-...`).
   - Private tracking key retrieval.
   - SHA-256 one-way hashing at rest (preventing plaintext storage in database).
   - Inability to look up reports with invalid or mismatched keys.
4. **Welcome Screen & Guest / Admin Entry Flow:**
   - Dedicated landing page elements (`test_welcome_screen_elements`).
   - "Continue as Guest" public intake route verification.
   - "Admin Login" analyst portal route verification.
   - UI copy corrections verification (`test_welcome_copy_corrections`):
     - *"Cyber incident reporting and tracking"*
     - *"private tracking"*
     - *"private tracking key"*
     - SHA-256 at-rest hash notice (removing plain-text absence claims).
5. **Administrator Authentication & Management:**
   - PBKDF2-SHA256 password hashing.
   - Rejection of incorrect login credentials with clear feedback.
   - Protected analyst dashboard access control.
   - Incident status transitions (New -> In Review -> Resolved).
   - Immutable audit trail generation with analyst attribution and timestamps.
   - Logout functionality and session invalidation.
6. **API Endpoints & Health Probes:**
   - `/health` endpoint returning JSON status `ok` and version `1.0.0`.
   - `/metrics` endpoint returning operational counters.
   - Sanitized CSV and JSON report export endpoints.

---

## 2. SonarQube Static Application Security Testing (SAST)

- **SonarQube Server:** Community Edition running locally in Docker (`devops-sonarqube-1`)
- **Web UI URL:** `http://localhost:9000/dashboard?id=threatdesk-ciap`
- **Project Key:** `threatdesk-ciap`
- **Scanner CLI:** `sonar-scanner-cli:7`

### Overall Code Metrics (Baseline Build #2 Audit)
- **Quality Gate Result:** **PASSED**
- **Reliability Rating:** **A** (0 Bugs)
- **Security Rating:** **A** (0 Vulnerabilities)
- **Maintainability Rating:** **A** (Code smells within acceptable bounds)
- **Security Hotspots:** Reviewed & acknowledged
- **Line Test Coverage:** **68.2%**
- **Duplicated Lines Density:** **0.0%**
- **Identified Issues:** Exactly 1 Low-severity security finding:
  - *Rule:* `python:S5332` — Using HTTP instead of HTTPS.
  - *Context:* Local development and demo bindings bind to `http://0.0.0.0:8000` without TLS termination.

### New Code Quality Gate Evaluation (Latest Build #3)
- **Quality Gate Result:** **FAILED (Exit Code 3)**
- **Trigger:** SonarQube default "Sonar way" Quality Gate policy enforces a strict 80% coverage condition on **New Code**.
- **Root Cause:** Commits adding the welcome UI, guest/admin routing, and copy corrections introduced new HTML and JavaScript lines without mock unit test lines covering every single frontend edge condition.
- **DevSecOps Takeaway:** In automated CI/CD pipelines, default quality gate policies must be aligned with project milestones. Rather than silently altering SonarQube configurations or suppressing the scanner's failure exit code, the gate stop was recorded authentically as genuine pipeline enforcement.
