variable "region" {
  type    = string
  default = "ap-south-1"
}
variable "instance_type" {
  type    = string
  default = "t3.micro"
}
variable "key_name" {
  type        = string
  description = "Existing EC2 key pair in the selected region"
}
variable "admin_cidr" {
  type        = string
  description = "Your current public IPv4 with /32; never use 0.0.0.0/0"
  validation {
    condition     = can(cidrnetmask(var.admin_cidr)) && can(regex("/32$", var.admin_cidr))
    error_message = "Use one IPv4 address with a /32 mask."
  }
}

variable "ecr_endpoint_cidrs" {
  type        = list(string)
  description = "Verified destination IPv4 addresses (/32) for regional ECR API and registry endpoints"
  default = [
    "13.232.222.26/32",
    "13.232.243.185/32",
    "13.234.8.23/32",
    "13.234.9.92/32",
    "13.234.9.96/32",
    "15.206.33.33/32"
  ]
}

variable "ubuntu_archive_cidrs" {
  type        = list(string)
  description = "Verified destination CIDRs for Ubuntu mirror and security package repositories (Canonical AS25182 and ap-south-1 EC2 regional mirror)"
  default = [
    "91.189.88.0/21",
    "185.125.188.0/22",
    "13.126.16.60/32",
    "13.233.101.120/32",
    "3.110.169.167/32",
    "3.110.200.74/32"
  ]
}
