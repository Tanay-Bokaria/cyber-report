# ThreatDesk CIAP microproject

**Tanay Bokaria** · Roll number **6**

Assigned SEP topic: **Evolutionary SDLC Model for Continuous Development of a Cyber Threat Reporting Platform**.
Course: DevSecOps Lab. Deadline supplied by faculty: 17 October 2026, 13:00 IST.

ThreatDesk implements private cyber incident intake, receipt-based tracking, administrator review, filters and a status-change audit table. It is an academic single-node prototype. The latest faculty checklist requires Ubuntu EC2, Amazon ECR and a website on the public IP at port 8000. It does not verify whether a URL is malicious and never fetches suspicious indicators.

## Fastest start

Windows with Docker Desktop running:

```powershell
powershell -ExecutionPolicy Bypass -File .\START_DOCKER.ps1
```

Open http://localhost:8000. Read `.env` privately to obtain the generated administrator password.
To start Jenkins and SonarQube as well, add `-WithDevOps`.

Without Docker, install Python 3.10+ then double-click `START_WINDOWS.bat`, or run:

```bash
python3 scripts/setup.py --run
```

No pip installation is needed for the website. Use **localhost**, not 127.0.0.1 in the browser: origin checking is deliberate. Do not open `web/index.html` directly.

## Submission package

The report and PPT are supplied beside the source archive and inside its `submission/` folder. Read `docs/MINIMUM_STEPS.md` first. It is the authoritative list of unfinished account-dependent actions.

- `app.py`, `web/`: website and API.
- `tests/`: 34 automated API and security regression tests.
- `Dockerfile`, `compose.yaml`: local container deployment.
- `devops/`: local Jenkins and SonarQube stack.
- `Jenkinsfile`: test, quality gate, Terraform validation, image build, Trivy, smoke test, optional AWS deployment.
- `terraform/`: isolated AWS VPC, public subnet, EC2 with encrypted storage and SSH and port 8000 ingress from one IPv4.
- `scripts/deploy.sh`: ECR image pull, health check and previous-image restart on failed deployment.
- `docs/`: diagrams, instructions, reflection prompts, demonstration script, security assessment and task tracker.
- `evidence/tests.txt`: actual local test output. No cloud or scanner success is implied.

## Tests

```bash
bash scripts/test.sh
# Or on Windows without Bash:
py -3 -m unittest discover -s tests -v
```

CI installs the OS-provided coverage package and exports Cobertura XML for SonarQube. Local coverage was not measured in the preparation environment.

## Data and privacy

SQLite stores report content and SHA-256 hashes of high-entropy tracking keys. The raw tracking key is returned once and saved only if the user downloads a receipt. Report descriptions are administrator-only. There is no public incident feed. Passwords and tracking keys never appear in application request logs. The application does not ask for personal identity details.

The Docker named volume persists data. `docker compose down` preserves it. `docker compose down -v` deletes it. Back up the database while the app is stopped, or use SQLite's backup API. Session memory and rate limits reset on restart. All administrators share one local password. Do not use this prototype for real sensitive reports.

## Security boundaries

- Local app and CI ports bind to loopback. The AWS website publishes port 8000 to the permitted public IPv4.
- AWS exposes SSH and website port 8000 only to your configured /32. Demonstrate http://PUBLIC_IP:8000. The demo HTTP endpoint has no TLS; use synthetic data and short-lived demonstration credentials.
- Docker application process runs as UID 10001 with dropped capabilities and a read-only root filesystem in Compose/deployment scripts.
- The demo Jenkins service uses the Docker socket as root. This grants control of the Docker host. Use a dedicated local demo machine, keep port 8080 loopback-only, and shut it down after assessment. This is a documented High design risk, not a hardened production CI installation.
- Base/tool images use moving tags. Capture digests after a successful scan, pin them for reproducibility, rebuild and rescan.
- Python's standard-library HTTP server is suitable here only for the restricted demonstration. A production service needs a supported application server, TLS ingress, centralized identity, durable sessions, stronger abuse controls, backups and monitoring.

## Verified status

34 tests passed locally; JavaScript syntax and Bash syntax checks passed. Docker, Jenkins, Terraform, AWS, SonarQube and Trivy were not executed in the preparation environment because those tools/accounts were unavailable. Browser rendering and a complete demonstration video remain to be checked on the deployment machine. The scripts and instructions are prepared, not a claim of successful deployment.

## References

See `docs/REFERENCES.md`. Do not commit `.env`, private keys, Terraform state, saved plans, or personal incident data. No production secrets are bundled.
