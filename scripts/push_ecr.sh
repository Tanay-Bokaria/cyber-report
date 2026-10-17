#!/usr/bin/env bash
set -euo pipefail
image=${1:?Local image required}; repo=${2:?ECR repository URL required}; region=${3:-ap-south-1}
[[ "$repo" =~ ^[0-9]{12}\.dkr\.ecr\.[a-z0-9-]+\.amazonaws\.com/[a-z0-9/_-]+$ ]] || { echo 'Invalid ECR repository URL'; exit 1; }
registry=${repo%%/*}; tag="ci-$(date +%s)-${BUILD_NUMBER:-local}"
export DOCKER_CONFIG
DOCKER_CONFIG=$(mktemp -d)
trap 'rm -rf "$DOCKER_CONFIG"' EXIT
aws ecr get-login-password --region "$region" | docker login --username AWS --password-stdin "$registry"
docker tag "$image" "$repo:$tag"
docker push "$repo:$tag"
digest=$(aws ecr describe-images --region "$region" --repository-name "${repo#*/}" --image-ids "imageTag=$tag" --query 'imageDetails[0].imageDigest' --output text)
[[ "$digest" =~ ^sha256:[a-f0-9]{64}$ ]] || exit 1
mkdir -p evidence
printf '%s@%s\n' "$repo" "$digest" > evidence/pushed-image.txt
