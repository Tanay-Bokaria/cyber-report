#!/bin/bash
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y docker.io python3 curl unzip ca-certificates
systemctl enable --now docker
cli_tmp=$(mktemp -d)
trap 'rm -rf "$cli_tmp"' EXIT
curl -fsSL https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip -o "$cli_tmp/aws.zip"
unzip -q "$cli_tmp/aws.zip" -d "$cli_tmp"
"$cli_tmp/aws/install" --update
install -d -m 700 /opt/threatdesk
install -d -o 10001 -g 10001 -m 700 /opt/threatdesk/data
TOKEN=$(curl -fsS -X PUT -H "X-aws-ec2-metadata-token-ttl-seconds: 60" http://169.254.169.254/latest/api/token)
PUBLIC_IP=$(curl -fsS -H "X-aws-ec2-metadata-token: $TOKEN" http://169.254.169.254/latest/meta-data/public-ipv4)
export PUBLIC_IP
python3 - <<'ENV'
import secrets,os
fd=os.open('/opt/threatdesk/.env',os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
with os.fdopen(fd,'w') as f:
 f.write('ADMIN_PASSWORD='+secrets.token_urlsafe(32)+'\nPUBLIC_ORIGIN=http://'+os.environ['PUBLIC_IP']+':8000\n')
ENV
