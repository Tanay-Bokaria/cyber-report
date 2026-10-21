# Terraform Infrastructure as Code & Deployment Summary

**Tooling:** HashiCorp Terraform v1.16.6 (Windows AMD64)  
**Provider:** `hashicorp/aws` v6.69.1  
**Region:** `ap-south-1` (Mumbai, India)  
**Deployment Identity:** Dedicated non-root IAM user `threatdesk-deployer` (`arn:aws:iam::730116069067:user/threatdesk-deployer`)  
**Status:** **Initialized, Validated, and Saved Plan (`tfplan`) Generated**  

---

## 1. Planned Infrastructure (11 Resources)

1. `aws_vpc.main`: Isolated VPC `10.42.0.0/16` with DNS hostnames and DNS resolution enabled.
2. `aws_subnet.main`: Public subnet `10.42.1.0/24` with `map_public_ip_on_launch = false`.
3. `aws_internet_gateway.main`: VPC gateway providing internet connectivity.
4. `aws_route_table.main`: Routing table directing `0.0.0.0/0` outbound via the Internet Gateway.
5. `aws_route_table_association.main`: Subnet association to the route table.
6. `aws_security_group.ssh`: Ingress restricted strictly to student IP (`152.58.0.10/32`) on ports 22 (SSH) and 8000 (ThreatDesk web). Egress restricted to ports 443, 80, 53.
7. `aws_instance.web`: Ubuntu 24.04 LTS (Noble) `t3.micro` instance with encrypted 12GB gp3 root volume, IMDSv2 required, and `associate_public_ip_address = true`.
8. `aws_ecr_repository.app`: Private container repository `threatdesk-ciap` with immutable tags, AES-256 encryption, and scan-on-push enabled.
9. `aws_iam_role.ec2_ecr`: Dedicated service role for the EC2 instance with `threatdesk-ec2-` prefix.
10. `aws_iam_role_policy.ecr_pull`: Least-privilege IAM policy allowing EC2 to pull container images from `threatdesk-ciap`.
11. `aws_iam_instance_profile.ecr`: Instance profile binding the IAM role to the EC2 instance.

---

## 2. Cost Analysis & Billing Safeguard Status

- **Estimated Run Cost:** ~$0.03 – $0.05 total for a 2-hour assessment demonstration.
  - `t3.micro` instance: $0.0104/hr
  - In-use Public IPv4: $0.005/hr
  - 12GB gp3 storage: $0.003 for 2 hours
  - ECR image storage (Alpine ~20MB): < $0.001
- **Billing Safeguard Enforcement:**
  - Automated inspection verified Cost Explorer is not enabled.
  - User confirmed in AWS Billing Console that promotional credits are expired or insufficient.
  - In strict compliance with user instructions ("STOP before the action that would incur them"), `terraform apply` was paused before creating billable resources on the user's AutoPay card.

---

## 3. Ready-to-Apply Command Sequence (When Approved)

When you are ready to provision the live cloud resources:

```bash
# 1. Apply the validated saved plan (approx. 2 minutes):
terraform -chdir=terraform apply "tfplan"

# 2. Get the allocated public IP:
terraform -chdir=terraform output website_url

# 3. Authenticate and push the container image to ECR:
bash scripts/push_ecr.sh threatdesk:local $(terraform -chdir=terraform output -raw ecr_repository_url) ap-south-1

# 4. Deploy and verify on EC2:
bash scripts/deploy.sh $(terraform -chdir=terraform output -raw public_ip) "C:/Desktop/MY Projects/aws keys/threatdesk-key.pem" ~/.ssh/known_hosts $(cat evidence/pushed-image.txt) ap-south-1

# 5. Single-command cleanup when demonstration is finished:
terraform -chdir=terraform destroy -auto-approve
```
