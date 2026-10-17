#!/usr/bin/env bash
set -euo pipefail
host=${1:?EC2 IPv4 required}; key=${2:?SSH key required}; known=${3:?Verified known hosts required}; image=${4:?ECR image digest required}; region=${5:-ap-south-1}
[[ "$host" =~ ^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$ ]] || exit 1
[[ "$image" =~ ^[0-9]{12}\.dkr\.ecr\.[a-z0-9-]+\.amazonaws\.com/[a-z0-9/_-]+@sha256:[a-f0-9]{64}$ ]] || exit 1
[[ "$region" =~ ^[a-z0-9-]+$ ]] || exit 1
ssh_args=(-o StrictHostKeyChecking=yes -o "UserKnownHostsFile=$known" -i "$key")
ssh "${ssh_args[@]}" "ubuntu@$host" 'cloud-init status --wait >/dev/null'
ssh "${ssh_args[@]}" "ubuntu@$host" "sudo bash -s -- '$image' '$region' '$host'" <<'REMOTE'
set -euo pipefail
image=$1;region=$2;host=$3
export DOCKER_CONFIG
DOCKER_CONFIG=$(mktemp -d)
trap 'rm -rf "$DOCKER_CONFIG"' EXIT
# EC2 instance role supplies temporary ECR pull credentials.
aws ecr get-login-password --region "$region" | docker login --username AWS --password-stdin "${image%%/*}"
docker pull "$image"
python3 - "$host" <<'ENV'
import sys
from pathlib import Path
f=Path('/opt/threatdesk/.env')
lines=[line for line in f.read_text().splitlines() if not line.startswith('PUBLIC_ORIGIN=')]
f.write_text('\n'.join(lines)+'\nPUBLIC_ORIGIN=http://'+sys.argv[1]+':8000\n')
ENV
previous=$(docker inspect --format '{{.Config.Image}}' threatdesk 2>/dev/null || true)
docker rm -f threatdesk >/dev/null 2>&1 || true
run_app() {
 docker run -d --name threatdesk --restart unless-stopped --read-only --tmpfs /tmp --cap-drop ALL --security-opt no-new-privileges --pids-limit 100 --memory 256m -p 8000:8000 --env-file /opt/threatdesk/.env -v /opt/threatdesk/data:/data "$1" >/dev/null
}
run_app "$image"
for attempt in $(seq 1 30); do
 if curl -fsS http://127.0.0.1:8000/health >/dev/null; then echo "Healthy at http://$host:8000 (allowed IP only)"; exit 0; fi
 sleep 2
done
docker rm -f threatdesk >/dev/null 2>&1 || true
if [ -n "$previous" ]; then run_app "$previous";echo 'Previous image restored; verify health.';fi
exit 1
REMOTE
