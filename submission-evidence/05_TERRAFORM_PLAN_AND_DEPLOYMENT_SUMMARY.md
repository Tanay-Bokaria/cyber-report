# Terraform Infrastructure as Code & Live AWS Deployment Summary

**Tooling:** HashiCorp Terraform v1.16.6 (Windows AMD64)  
**Provider:** `hashicorp/aws` v6.69.1  
**Region:** `ap-south-1` (Mumbai, India)  
**Deployment Identity:** Dedicated non-root IAM user `threatdesk-deployer` (`arn:aws:iam::730116069067:user/threatdesk-deployer`)  
**Deployment Status:** **LIVE & HEALTHY ON AWS EC2**  

---

## 1. Live Deployment Endpoints & Identifiers

| Parameter | Deployed Value | Notes |
|---|---|---|
| **Website URL** | **`http://3.109.2.8:8000`** | Verified live from student laptop (HTTP 200 OK) |
| **Health Check URL** | **`http://3.109.2.8:8000/health`** | Tested and healthy |
| **EC2 Public IPv4** | `3.109.2.8` | Ubuntu 24.04 LTS (Noble) `t3.micro` |
| **EC2 Instance ID** | `i-01905e027a94c6bdb` | Subnet: `subnet-074e80a2a0d1bf076` |
| **ECR Repository** | `730116069067.dkr.ecr.ap-south-1.amazonaws.com/threatdesk-ciap` | AES-256 encrypted, scan-on-push enabled |
| **Deployed Image** | `threatdesk-ciap@sha256:7761eb6a623a16cf35aa8f832cf14da29f26858452fce11836573ac9ac06e58b` | Built from `python:3.12-alpine` (0 CVEs) |
| **Container Status** | `Up (healthy)` | Running non-root (UID 10001), read-only rootfs |
| **Data Persistence** | `/opt/threatdesk/data/reports.db` | Mounted volume on encrypted 12GB gp3 EBS |
| **SSH Administration** | `ssh -i "C:/Desktop/MY Projects/aws keys/threatdesk-key.pem" ubuntu@3.109.2.8` | Ingress restricted to current student IP |

---

## 2. Infrastructure Resources Created by Terraform (11 Resources)

1. `aws_vpc.main`: Isolated VPC `10.42.0.0/16` with DNS hostnames and DNS resolution enabled (`vpc-0dced51b01146f264`).
2. `aws_subnet.main`: Public subnet `10.42.1.0/24` with `map_public_ip_on_launch = false` (`subnet-074e80a2a0d1bf076`).
3. `aws_internet_gateway.main`: VPC internet gateway (`igw-0ebdf9429bea9527a`).
4. `aws_route_table.main`: Routing table directing `0.0.0.0/0` outbound via Internet Gateway (`rtb-0312acc93166d26f1`).
5. `aws_route_table_association.main`: Subnet association (`rtbassoc-04c6431bb2cbef789`).
6. `aws_security_group.ssh`: Ingress restricted strictly to current student public IP on ports 22 (SSH) and 8000 (HTTP). Egress restricted to ports 443, 80, 53 (`sg-058d7467f62be1029`).
7. `aws_instance.web`: Ubuntu 24.04 LTS `t3.micro` instance (`i-01905e027a94c6bdb`).
8. `aws_ecr_repository.app`: Private container repository (`threatdesk-ciap`).
9. `aws_iam_role.ec2_ecr`: Dedicated IAM role for EC2 (`threatdesk-ec2-276ccb55027b3c32b5af42e37f`).
10. `aws_iam_role_policy.ecr_pull`: Least-privilege IAM policy allowing EC2 to pull container images.
11. `aws_iam_instance_profile.ecr`: Instance profile binding the IAM role to the EC2 instance (`threatdesk-6c06d7d0dc7f231a4e0d572e04`).

---

## 3. Free Plan & Cost Safeguard Verification

- **Free Tier Usage API Check (`aws freetier get-free-tier-usage`)**:
  - Confirmed `freeTierUsages: []` (zero billable threshold exceeded).
  - All provisioned resources fall squarely within AWS Free Tier allowances:
    - `t3.micro`: Covered under 750 hours/month Free Tier.
    - 12GB gp3 EBS: Covered under 30GB Free Tier storage.
    - ECR Private Repository: Covered under 500MB Free Tier.
    - Public IPv4: Covered under 750 hours/month Free Tier EC2 allowance.
  - Zero paid plan upgrades, zero subscriptions, and zero out-of-pocket charges incurred.

---

## 4. Single-Command Cleanup Instructions (When Demo is Finished)

To prevent ongoing resource retention after your presentation and recording are complete:

```bash
# Run inside the project directory on Windows:
terraform -chdir=terraform destroy -auto-approve
```

Because `force_delete = true` is configured on the ECR repository, this single command tears down the EC2 instance, security group, IAM role/profile, ECR repository, and VPC networking in under 2 minutes.
