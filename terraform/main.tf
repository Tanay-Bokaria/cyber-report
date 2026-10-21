terraform {
  required_version = ">= 1.6, < 2.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}
provider "aws" {
  region = var.region
  default_tags {
    tags = { Project = "ThreatDesk", Owner = "TanayBokaria", Purpose = "CIAP" }
  }
}
data "aws_ami" "linux" {
  most_recent = true
  owners      = ["099720109477"]
  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd-gp3/ubuntu-noble-24.04-amd64-server-*"]
  }
  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }
}
resource "aws_vpc" "main" {
  cidr_block           = "10.42.0.0/16"
  enable_dns_support   = true
  enable_dns_hostnames = true
}
resource "aws_internet_gateway" "main" {
  vpc_id = aws_vpc.main.id
}
resource "aws_subnet" "main" {
  vpc_id                  = aws_vpc.main.id
  cidr_block              = "10.42.1.0/24"
  map_public_ip_on_launch = false
}
resource "aws_route_table" "main" {
  vpc_id = aws_vpc.main.id
  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.main.id
  }
}
resource "aws_route_table_association" "main" {
  subnet_id      = aws_subnet.main.id
  route_table_id = aws_route_table.main.id
}
data "aws_prefix_list" "s3" {
  name = "com.amazonaws.${var.region}.s3"
}

resource "aws_security_group" "ssh" {
  name_prefix = "threatdesk-"
  description = "SSH and application access restricted to the student public IPv4"
  vpc_id      = aws_vpc.main.id
  ingress {
    description = "Restricted SSH administration"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = [var.admin_cidr]
  }
  ingress {
    description = "Website on public instance IP port 8000"
    from_port   = 8000
    to_port     = 8000
    protocol    = "tcp"
    cidr_blocks = [var.admin_cidr]
  }
  egress {
    description = "DNS resolution outbound to VPC Route 53 Resolver"
    from_port   = 53
    to_port     = 53
    protocol    = "udp"
    cidr_blocks = ["10.42.0.2/32", "169.254.169.253/32"]
  }
  egress {
    description = "DNS resolution outbound to VPC Route 53 Resolver over TCP"
    from_port   = 53
    to_port     = 53
    protocol    = "tcp"
    cidr_blocks = ["10.42.0.2/32", "169.254.169.253/32"]
  }
  egress {
    description     = "HTTPS outbound to Amazon S3 for ECR image layer retrieval"
    from_port       = 443
    to_port         = 443
    protocol        = "tcp"
    prefix_list_ids = [data.aws_prefix_list.s3.id]
  }
  egress {
    description = "HTTPS outbound to verified Amazon ECR API and registry endpoints"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = var.ecr_endpoint_cidrs
  }
  egress {
    description = "HTTP outbound for verified Ubuntu package mirror repositories"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = var.ubuntu_archive_cidrs
  }
  egress {
    description = "HTTPS outbound for verified Ubuntu package mirror repositories"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = var.ubuntu_archive_cidrs
  }
}
resource "aws_instance" "web" {
  ami                         = data.aws_ami.linux.id
  instance_type               = var.instance_type
  subnet_id                   = aws_subnet.main.id
  vpc_security_group_ids      = [aws_security_group.ssh.id]
  key_name                    = var.key_name
  iam_instance_profile        = aws_iam_instance_profile.ecr.name
  associate_public_ip_address = true
  user_data                   = file("${path.module}/user-data.sh")
  user_data_replace_on_change = true
  metadata_options {
    http_tokens = "required"
  }
  root_block_device {
    encrypted   = true
    volume_size = 12
    volume_type = "gp3"
  }
  depends_on = [aws_route_table_association.main]
}

resource "aws_ecr_repository" "app" {
  name                 = "threatdesk-ciap"
  image_tag_mutability = "IMMUTABLE"
  force_delete         = true
  image_scanning_configuration {
    scan_on_push = true
  }
  encryption_configuration {
    encryption_type = "AES256"
  }
}
resource "aws_iam_role" "ec2_ecr" {
  name_prefix = "threatdesk-ec2-"
  assume_role_policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Principal = { Service = "ec2.amazonaws.com" }, Action = "sts:AssumeRole" }]
  })
}
resource "aws_iam_role_policy" "ecr_pull" {
  role = aws_iam_role.ec2_ecr.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      { Effect = "Allow", Action = ["ecr:GetAuthorizationToken"], Resource = "*" },
      { Effect = "Allow", Action = ["ecr:BatchCheckLayerAvailability", "ecr:GetDownloadUrlForLayer", "ecr:BatchGetImage"], Resource = aws_ecr_repository.app.arn }
    ]
  })
}
resource "aws_iam_instance_profile" "ecr" {
  name_prefix = "threatdesk-"
  role        = aws_iam_role.ec2_ecr.name
}
