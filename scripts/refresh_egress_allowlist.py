"""Repeatable procedure to refresh resolved destination IPs for ECR and mirrors.
AWS and CDN endpoints rotate periodically. This script queries current active
A-records and prints the updated list of /32 CIDRs for terraform/variables.tf.
"""
import socket
import sys

ENDPOINTS = [
    "api.ecr.ap-south-1.amazonaws.com",
    "730116069067.dkr.ecr.ap-south-1.amazonaws.com",
    "ap-south-1.ec2.archive.ubuntu.com",
]

def resolve_ips(domains):
    resolved = set()
    for domain in domains:
        try:
            _, _, ips = socket.gethostbyname_ex(domain)
            for ip in ips:
                resolved.add(f"{ip}/32")
        except Exception as exc:
            print(f"Warning: failed to resolve {domain}: {exc}", file=sys.stderr)
    return sorted(resolved)

if __name__ == "__main__":
    cidrs = resolve_ips(ENDPOINTS)
    print("Resolved active destination CIDRs:")
    for c in cidrs:
        print(f'    "{c}",')
