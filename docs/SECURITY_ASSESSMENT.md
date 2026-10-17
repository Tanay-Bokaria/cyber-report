# Security assessment and basic vulnerability report

Assessment preparation date: 14 October 2026. Target: ThreatDesk source and supplied deployment configurations. Test evidence: `evidence/tests.txt` (34 passing automated tests). No SonarQube or Trivy scan was run in the preparation environment. No CVE count or clean-scan claim is available.

## Manual design findings

These are manual findings from configuration/code review, not scanner output or confirmed CVEs. Severity is an analyst estimate based on the described deployment boundary.

| ID | Severity | Identified issue and plausible threat | Existing boundary | Suggested fix and verification |
|---|---|---|---|---|
| M01 | High | Demo Jenkins runs as root with the Docker socket mounted. A compromised job can control the Docker host. | CI web port binds only to localhost. Use a dedicated local demo machine and trusted source. | Replace with isolated ephemeral agents and an appropriate restricted image builder. Remove root/socket access and verify job isolation. |
| M02 | Medium | Python standard-library HTTP server has limited production abuse protections. Slow or numerous clients can exhaust resources. | Local loopback or AWS source-IP restriction, timeouts, body limits and basic per-IP throttles. | Use a maintained production application server behind a reverse proxy with request/concurrency limits. Load-test the boundary. |
| M03 | Medium | Mutable container and tool tags make repeated builds differ and can introduce known vulnerabilities. | Docker build uses --pull and CI scans the produced image. | Record and pin tested image digests and tool releases. Rebuild and rescan after updates. |
| M04 | Medium | One EC2/SQLite node and no automated backup reduce availability and recovery. | Encrypted EBS and persistent data directory. | Add tested encrypted backups, restore exercises and monitoring. Consider a managed database and redundant app nodes. |
| M05 | Low | In-memory sessions and throttles reset on restart and do not coordinate across nodes. | One-node scope, 1-hour session lifetime and bounded memory. | Add shared session/throttle storage before scaling. Verify expiry and distributed limits. |
| M06 | Medium | Incident descriptions may contain personal information and currently have no retention/deletion workflow. | Privacy notice, no identity fields and administrator-only details. | Add a retention policy, authorized deletion and user guidance. Use only synthetic data for the demonstration. |

## Public-IP demonstration boundary

The faculty checklist requires the website on the public EC2 IP and port 8000. The security group restricts access to the configured /32. The lab endpoint uses HTTP without TLS, so credentials/content could be intercepted on an untrusted path. Manual risk M07: High if used with real credentials or incidents. Use only synthetic data and a temporary demo password, restrict the source IP, shut down after assessment, and add HTTPS before real use. This is an accepted demonstration limitation, not a resolved finding.

## Controls checked by automated tests

Authorization blocks public lists and status mutation. CSRF and strict origin checks reject unauthorized browser mutations. SQL placeholders treat injection strings as data. The UI uses textContent, and CSP limits script execution. Tracking keys are high entropy, stored as hashes and required for status lookup. Validations restrict field size, enumerations, content type and request body length. Login and submission throttles are exercised. Session logout revokes access. A persisted SQLite report survives database reinitialization.

These focused tests do not prove the absence of all vulnerabilities. Browser execution, timing attacks, a full penetration test and load testing were not performed.

## Required scanner evidence to add

1. SonarQube: scan date, version, project key, analyzed source scope (`app.py`, `web`), quality gate, issues by severity, and manually reviewed security hotspots. Add the genuine project dashboard and issue screenshots. A hotspot is a review requirement, not automatically an exploitable vulnerability.
2. Trivy filesystem: source/configuration/secret scan. Runtime `.env`, private keys, `.git`, report data and generated evidence are outside the intended source scan scope. Verify no credentials are tracked in Git separately. There are no pip runtime dependencies, but this does not remove Python/base-OS risk.
3. Trivy image: exact image tag and digest, scan date, tool/database version, scanned OS and packages, counts by severity, fixed/unfixed status and screenshots.
4. For each real finding, add ID/CVE, target/package and installed version, severity, reachable threat, proposed fix, owner/status and rescan evidence. For zero findings, report exact scope and limitations instead of claiming total security.

Run `bash scripts/scan.sh threatdesk:local` where Trivy and Docker are available, or run the Jenkins pipeline. It writes actual scanner JSON and generates `evidence/vulnerability-findings.md`. The High/Critical gate exits nonzero on findings. Do not suppress findings without a documented technical justification and faculty acceptance. Do not expose unredacted secret-scanner matches in a screenshot or submission.
