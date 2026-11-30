# Consul

Creates `/srv/docker/consul` and starts the pinned `hashicorp/consul` image on the `dockers` network at `192.168.75.11`. The container uses the official image user and a TLS domain of `consul.tekne.sv`. The role creates a CA and server certificate, bootstraps ACLs, creates the `tekne` policy and `tekne-admin` role/token, and writes a Consul KV entry.

Run this after the Docker role has created the `dockers` network.

## Variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `consul_container_name` | `consul` | Container name |
| `consul_docker_image` | `hashicorp/consul:1.21.5` | Image tag |
| `consul_docker_network` | `dockers` | Docker network |
| `consul_docker_ip` | `192.168.75.11` | Address on that network |
| `consul_directory` | `/srv/docker/consul/config` | Config and token directory |
| `consul_data_directory` | `/srv/docker/consul/data` | Data directory |
| `consul_tls_domain` | `consul.tekne.sv` | TLS domain |
| `consul_api_url` | `http://192.168.75.11:8500` | Consul API used by Ansible |
| `consul_bootstrap_token_path` | `/srv/docker/consul/config/bootstrap_token.txt` | Root-only bootstrap token |
| `consul_admin_token_path` | `/srv/docker/consul/config/tekne_admin_token.yml` | Root-only tekne-admin token |
| `consul_tls_dc` | `dc1` | TLS datacenter name |
| `consul_container_user` / `consul_container_group` | `100` / `1000` | Official image UID/GID |

## Tags

`consul`, `config`, `docker`, `tls`, `consul_acl`, `acl`
