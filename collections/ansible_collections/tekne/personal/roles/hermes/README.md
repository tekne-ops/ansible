# Hermes

Ensures boto3 is available, then creates or updates the EC2 instance named `tekne-devops-hermes` from the role defaults (AMI, instance type, subnet, and security groups). AWS credentials are read from the controller environment. The SSH port moves from 22 to `45100` after boot.

This role talks to AWS. It is not part of the normal THEMIS service tag list. Apply it with `--tags hermes`.

## What It Does

1. **Ensures boto3** is available (installs `python-boto3` if missing)
2. **Reads AWS credentials** from controller environment variables
3. **Creates or finds** the EC2 instance (selects subnet with auto-assign public IP if not specified)
4. **Waits for SSH** and configures the instance:
   - Creates users with vault SSH keys (normalized via `tekne.common.openssh_identity` filter)
   - Installs sudoers files
   - Installs Docker CE from the Docker apt repository
   - Moves SSH from port 22 to 45100
   - Disables the bootstrap admin account
5. **Switches** to the managed SSH account and removes bootstrap access

## Variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `hermes_instance_name` | `tekne-devops-hermes` | EC2 Name tag |
| `hermes_instance_type` | `t3a.micro` | Instance type |
| `hermes_aws_region` | `AWS_DEFAULT_REGION` or `us-east-1` | Region |
| `hermes_ssh_port` | `45100` | SSH port after first boot |
| `hermes_management_user` | `devops` | Account created on the instance |
| `hermes_ami_id` | `ami-0e68dc81dc36750a1` | AMI ID |
| `hermes_key_pair` | `kp_david_valiente` | EC2 key pair |
| `hermes_vpc_id` | `vpc-ae62eac5` | VPC ID |
| `hermes_subnet_id` | `subnet-05ac3f07bd4bc3b24` | Subnet ID |
| `hermes_security_groups` | `sg-0186376294e0ed236`, `sg-065b7505ca34712a5` | Security groups |

## Tags

`hermes`, `ec2`, `configure`, `docker`, `ssh`

## Requirements

`amazon.aws` and AWS credentials in the controller environment. SSH private key file must be set via `hermes_ssh_private_key_file` for initial connection.
