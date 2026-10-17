# Minimum remaining steps

The implementation and written package are prepared. The following real account and machine actions remain necessary to satisfy the assignment. They cannot be replaced with invented screenshots.

## 1. Launch and review the site

Use a laptop with Docker Desktop, Git and Terraform installed. The full local CI stack needs substantial RAM; allow approximately 8 GB free memory and several GB of disk for downloaded images. Network access to Docker registries, Python/OS package repositories, Terraform providers and scanner databases is required.

Extract the ZIP. Open PowerShell inside `cyber-report` and run:

```powershell
powershell -ExecutionPolicy Bypass -File .\START_DOCKER.ps1 -WithDevOps
```

Open http://localhost:8000. Create a report with synthetic information, save the receipt, track it, sign into Review dashboard using the password in `.env`, then update the status. Do not show `.env` or the tracking key during recording. Confirm the site works on your laptop before relying on it for assessment.

## 2. Publish source to GitHub

Create an empty repository named `threatdesk-ciap` through GitHub's website. Set it public only if you are comfortable sharing the source and the institution permits it. From the extracted project directory:

```powershell
git init
git add .
git commit -m "Add ThreatDesk website and DevSecOps microproject"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/threatdesk-ciap.git
git push -u origin main
```

Sign in through Git's browser prompt or credential manager. Never paste a token into a command being recorded. ZIP exports exclude local Git metadata, so these commands create your own repository. Make a second real improvement commit after reviewing the website to demonstrate change tracking; do not invent backdated development history.

## 3. Configure local CI once

Open http://localhost:8080. Read the initial Jenkins unlock password privately:

```powershell
docker compose -f devops/compose.yaml exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword
```

Install suggested plugins, create your admin user, and install the **Credentials Binding**, **SSH Credentials**, **Git**, and **Pipeline** plugins if absent. Do not record the unlock or account creation screens.

Open http://localhost:9000. First login is normally `admin` / `admin`; change it immediately. Create a local project with key `threatdesk-ciap`. Generate a project analysis token. In Jenkins > Manage Jenkins > Credentials > System > Global, add it as **Secret text**, ID `sonar-token`. Never put it in the repository.

Create Jenkins **Pipeline** job > Pipeline script from SCM > Git > your repository URL > branch `*/main` > Script Path `Jenkinsfile`. Use a Jenkins repository credential if your repository is private. Build with `DEPLOY_AWS=false` first. The stack's service name `sonarqube` resolves from the Jenkins container.

The build stops on a failing SonarQube gate or High/Critical Trivy finding. Read findings, fix the cause, commit, and rerun. Do not disable the gate just to obtain a green screenshot. Scanner JSON and test logs are archived under the build's artifacts. If the source gate catches the documented Jenkins Docker-socket/root demo risk or an infrastructure policy finding, review and resolve it with faculty guidance; the supplied demo stack is not production hardened. Mutable image tags can also introduce new CVEs at any time.

## 4. Provision Ubuntu EC2 and ECR, then deploy

The latest faculty checklist explicitly requires Ubuntu EC2, an ECR image and a running website on the public instance IP and port. The earlier SSH-tunnel/Amazon-Linux deployment is superseded.

Use your own AWS account and review charges first. EC2, EBS, ECR storage and public IPv4 may cost money. Terraform also creates an EC2 IAM role and instance profile, so your deployment identity needs the corresponding IAM permissions. Never use root access keys or send credentials in chat.

Create/download an EC2 key pair in Mumbai (ap-south-1). Keep the PEM outside the repository. Copy terraform/terraform.tfvars.example to terraform/terraform.tfvars and set key_name and your current public IPv4 followed by /32. The security group permits SSH 22 and app port 8000 from that address. Jenkins must use the same outbound IP for SSH. Update the /32 when switching networks. If faculty needs a separate network, add only their explicit source range after agreeing the demonstration scope.

```powershell
cd terraform
terraform init
terraform fmt
terraform validate
terraform plan -out=deployment.tfplan
# Review the proposed resources and cost before applying.
terraform apply deployment.tfplan
terraform output
cd ..
```

Terraform provisions Ubuntu 24.04 EC2 and a private ECR repository. Its EC2 IAM role grants pull access to that repository. Cloud-init installs Docker and AWS CLI and generates the application password on the instance. The ECR repository uses immutable tags and scan-on-push. Terraform destroy deletes the repository and its images (force_delete is enabled for lab cleanup), along with EC2 and its database. Preserve needed evidence first.

Verify the EC2 SSH host fingerprint against a trusted AWS console/system-log source, then connect normally with `ssh -i PATH_TO_KEY.pem ubuntu@EC2_IP`. Accept only a matching fingerprint. Copy the matching known_hosts entry into a separate file outside the repository. Jenkins credentials must contain:

- SSH Username with private key, username ubuntu, ID ec2-ssh.
- Secret file with verified host entry, ID ec2-known-hosts.
- Secret file in standard AWS shared-credentials format, profile default, ID aws-credentials. Prefer temporary AWS credentials. The writer identity needs only ECR authorization and upload/DescribeImages permissions for this repository; `terraform output -raw ci_push_policy` provides the proposed policy JSON for your account administrator to review.

If AWS CLI is already signed in, the supplied export helper creates the secret file without printing credentials:

```powershell
py -3 scripts/export_jenkins_credentials.py --profile default
```

It writes `.threatdesk-jenkins-credentials` in your home directory, outside the project. Add it as the Jenkins Secret file aws-credentials, then delete the local export. Refresh this Jenkins credential when the temporary session expires. The AWS credential itself does not belong in the recording or repository.

Build Jenkins with DEPLOY_AWS=true, EC2_HOST from Terraform public_ip, ECR_REPOSITORY from ecr_repository_url and AWS_REGION=ap-south-1. After successful tests/scans, Jenkins pushes the image to ECR and records its digest in evidence/pushed-image.txt. Ubuntu EC2 logs into ECR using its role, pulls that digest with Docker CLI and publishes port 8000.

Open the exact `website_url` Terraform output, such as http://EC2_PUBLIC_IP:8000. No SSH tunnel is needed. Use that public-IP URL in the video. The app origin is automatically set to that address; an EC2 IP change is handled on the next deploy. Privately read the instance password with `ssh -i PATH_TO_KEY.pem ubuntu@EC2_IP "sudo cat /opt/threatdesk/.env"` before recording, then close that output.

This lab endpoint uses HTTP rather than TLS. Use synthetic incidents and a temporary generated demo password, keep source-IP restriction enabled, and shut it down after assessment. A public production site requires HTTPS, a production server and stronger operational controls.

Manual Git Bash alternative, after building/scanning the local image and signing in with AWS CLI:

```bash
bash scripts/push_ecr.sh threatdesk:local YOUR_ECR_REPOSITORY_URL ap-south-1
bash scripts/deploy.sh EC2_IP /path/to/key.pem /path/to/verified_known_hosts "$(cat evidence/pushed-image.txt)" ap-south-1
```

Capture the ECR image/digest, Ubuntu EC2 details, Docker CLI pull/run and the website at the public IP. Never replace these with configuration-only screenshots.

## 5. Capture evidence and finish the submission

Use `docs/DEMO_SCRIPT.md` for a single approximately 6-minute recording. Capture the genuine site, Docker container, Jenkins stages, Terraform output, SonarQube results and Trivy findings. Add scan date, tool versions, image digest and interpreted findings to the report. Do not present the supplied manual design review as a SonarQube or Trivy result.

Open `docs/task-board.html` in your browser, update the real completion statuses, and screenshot it as the permitted “similar tool” for project tracking. Confirm faculty accepts this local board if they specifically insist on JIRA; `docs/tasks.csv` is supplied for import into another tracker.

Complete the report's marked evidence entries, institution/faculty fields and your own 400–500 word reflection. Reflection prompts and an explicitly editable draft are supplied in `docs/REFLECTION_DRAFT.md`. Update the Word TOC after all edits: Ctrl+A, F9. Update the corresponding pending-result slides in the PPT.

Upload the genuine video to LinkedIn or the faculty-approved alternative and paste its URL into Evidence of Completion. A social media upload is your publishing action. Submit the report, PPT, video link, GitHub link and scan report/screenshots in Teams before 17 October 2026, 13:00 IST.

## 6. Stop charges after assessment

Back up any evidence you need. In `terraform/`, run `terraform destroy`, inspect the proposed deletions, then confirm. This deletes the EC2 instance and its report database. Verify termination in AWS. `docker compose -f devops/compose.yaml down` stops local CI and keeps its named volumes; `down -v` also deletes its stored jobs/results. Do not delete evidence before submission.
