# System Architecture & CI/CD Workflow Diagrams

Editable Mermaid diagrams representing the actual ThreatDesk architecture and pipeline.

---

## Diagram 1: Actual ThreatDesk Application & Cloud Architecture

```mermaid
flowchart TB
    subgraph Client["Student / Client Machine"]
        Browser["Web Browser\n(http://localhost:8000 or http://PUBLIC_IP:8000)"]
        AdminUser["Admin / Security Analyst\n(Restricted IP: 152.58.0.10/32)"]
    end

    subgraph AWSCloud["AWS Cloud (ap-south-1 Mumbai)"]
        subgraph VPC["ThreatDesk VPC (10.42.0.0/16)"]
            IGW["Internet Gateway"]
            subgraph Subnet["Public Subnet (10.42.1.0/24)"]
                direction TB
                SG["Security Group (threatdesk-ssh)\nIngress: 22, 8000 (Restricted to Student IP)\nEgress: 443, 80, 53"]
                
                subgraph EC2Instance["Ubuntu 24.04 EC2 (t3.micro)"]
                    DockerDaemon["Docker Daemon\n(Ubuntu 24.04 Noble)"]
                    
                    subgraph Container["ThreatDesk Container (threatdesk:local)"]
                        PythonApp["Python 3.12 Alpine Runtime\n(Non-root UID 10001:10001)\nRead-Only FS, tmpfs /tmp"]
                        HealthCheck["Health Check\n(http://127.0.0.1:8000/health)"]
                    end
                    
                    EBSVol[("Encrypted 12GB gp3 EBS\nMount: /opt/threatdesk/data\nSQLite: /data/reports.db")]
                end
            end
        end

        ECR["AWS ECR Repository\n(threatdesk-ciap)\nAES-256 Encrypted, Immutable Tags"]
        IAMRole["IAM Role & Instance Profile\n(threatdesk-ec2-*)\nLeast-Privilege ECR Pull Policy"]
    end

    Client -->|Port 8000 (HTTP)| SG
    SG --> PythonApp
    PythonApp --- EBSVol
    ECR -.->|Docker Pull via IAM Role| DockerDaemon
    IAMRole -.->|STS Credentials| EC2Instance
```

---

## Diagram 2: Actual Jenkins DevSecOps CI/CD Pipeline Workflow

```mermaid
flowchart TD
    subgraph Trigger["1. Trigger & Checkout"]
        Commit["Git Commit on main\n(Commit: a42ab47)"] --> Checkout["Stage 1: Checkout SCM\n(GitHub: Tanay-Bokaria/cyber-report)"]
    end

    subgraph Verification["2. Continuous Testing & Inspection"]
        Checkout --> Tests["Stage 2: Unit Tests & Coverage\n(34 / 34 Tests Passed, 100%)"]
        Tests --> SonarScan["Stage 3: SonarQube SAST Analysis\n(Project: threatdesk-ciap)"]
        SonarScan --> SonarGate{"Stage 4: SonarQube Quality Gate\n(http://localhost:9000)"}
        SonarGate -->|PASSED| TFValidate["Stage 5: Terraform Validation\n(Configuration Validated)"]
    end

    subgraph SecurityGate["3. Container Build & DevSecOps Gate"]
        TFValidate --> DockerBuild["Stage 6: Docker Image Build\n(threatdesk:2 Built with caching)"]
        DockerBuild --> TrivyScan["Stage 7: Trivy Security Scan\n(scripts/scan.sh)"]
        TrivyScan --> TrivyGate{"Trivy Gate Check\n(HIGH / CRITICAL Severity)"}
    end

    subgraph CloudDeployment["4. Cloud Delivery (Proposed / Blocked by Gate)"]
        TrivyGate -->|FAILED\nAWS-0104 Egress\nDS-0002 Root User\nAWS-0164 Subnet IP| PipelineHalt["Pipeline Execution HALTED\n(Security Gate Enforced)"]
        TrivyGate -.->|If Gate Passed| SmokeTest["Stage 8: Smoke Test\n(threatdesk-ci-smoke)"]
        SmokeTest -.-> ECRPush["Stage 9: Push to AWS ECR\n(scripts/push_ecr.sh)"]
        ECRPush -.-> EC2Deploy["Stage 10: Deploy to Ubuntu EC2\n(scripts/deploy.sh)"]
    end

    style PipelineHalt fill:#ff9999,stroke:#cc0000,stroke-width:2px;
    style SonarGate fill:#99ff99,stroke:#009900,stroke-width:2px;
    style TrivyGate fill:#ffcc99,stroke:#cc6600,stroke-width:2px;
    style SmokeTest stroke-dasharray: 5 5;
    style ECRPush stroke-dasharray: 5 5;
    style EC2Deploy stroke-dasharray: 5 5;
```
