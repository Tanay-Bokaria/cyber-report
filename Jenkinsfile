pipeline {
  agent any
  options { timestamps(); disableConcurrentBuilds(); buildDiscarder(logRotator(numToKeepStr: '10')) }
  parameters {
    booleanParam(name: 'DEPLOY_AWS', defaultValue: false, description: 'Deploy to an already provisioned EC2 instance')
    string(name: 'ECR_REPOSITORY', defaultValue: '', description: 'terraform output -raw ecr_repository_url')
    string(name: 'AWS_REGION', defaultValue: 'ap-south-1', description: 'AWS region')
    string(name: 'EC2_HOST', defaultValue: '', description: 'IPv4 address from terraform output')
  }
  environment { IMAGE = "threatdesk:${BUILD_NUMBER}"; SONAR_HOST_URL = 'http://sonarqube:9000' }
  stages {
    stage('Checkout') { steps { checkout scm } }
    stage('Tests') { steps { sh 'bash scripts/test.sh' } }
    stage('SonarQube quality gate') {
      steps {
        withCredentials([string(credentialsId: 'sonar-token', variable: 'SONAR_TOKEN')]) {
          sh '''set +x
            sonar-scanner -Dsonar.qualitygate.wait=true
          '''
        }
      }
    }
    stage('Terraform validation') {
      steps { dir('terraform') { sh 'terraform fmt && terraform init -backend=false -input=false && terraform validate' } }
    }
    stage('Docker build') { steps { sh 'docker build --platform linux/amd64 --pull -t "$IMAGE" .' } }
    stage('Trivy source and image') { steps { sh 'bash scripts/scan.sh "$IMAGE"' } }
    stage('Container smoke test') {
      steps {
        sh '''set -eu
          python3 scripts/make_ci_env.py
          docker rm -f threatdesk-ci-smoke >/dev/null 2>&1 || true
          docker run -d --name threatdesk-ci-smoke --env-file .env.ci "$IMAGE"
          trap 'docker rm -f threatdesk-ci-smoke >/dev/null 2>&1; rm -f .env.ci' EXIT
          for attempt in $(seq 1 30); do
            if docker exec threatdesk-ci-smoke python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"; then exit 0; fi
            sleep 2
          done
          exit 1
        '''
      }
    }
    stage('Push Amazon ECR') {
      when { expression { params.DEPLOY_AWS } }
      steps {
        withCredentials([file(credentialsId: 'aws-credentials', variable: 'AWS_SHARED_CREDENTIALS_FILE')]) {
          sh 'bash scripts/push_ecr.sh "$IMAGE" "$ECR_REPOSITORY" "$AWS_REGION"'
        }
      }
    }
    stage('Deploy AWS') {
      when { expression { params.DEPLOY_AWS } }
      steps {
        withCredentials([
          sshUserPrivateKey(credentialsId: 'ec2-ssh', keyFileVariable: 'SSH_KEY'),
          file(credentialsId: 'ec2-known-hosts', variable: 'KNOWN_HOSTS')
        ]) { sh 'bash scripts/deploy.sh "$EC2_HOST" "$SSH_KEY" "$KNOWN_HOSTS" "$(cat evidence/pushed-image.txt)" "$AWS_REGION"' }
      }
    }
  }
  post {
    always { archiveArtifacts artifacts: 'evidence/**', allowEmptyArchive: true; sh 'rm -f .env.ci' }
  }
}
