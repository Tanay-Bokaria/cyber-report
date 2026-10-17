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
