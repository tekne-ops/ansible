# HAProxy

Writes `/srv/docker/haproxy/haproxy.cfg` and starts `haproxytech/haproxy-alpine:3.3` with host networking. TLS material comes from the vault variable `haproxy_ssl_pem` or from `haproxy_ssl_pem_path`. The role fails when neither source is present.

Set `haproxy_certbot_enabled` to issue a wildcard certificate for `*.tekne.sv` with Certbot and a Cloudflare token instead of supplying a PEM. Certbot runs in `/opt/certbot` and writes the combined PEM under the path derived from `haproxy_certbot_domain`; `haproxy_certbot_wildcard` controls the requested certificate name.

Current routes include Consul, Jenkins, repotekne, Grafana on port `32001`, Vault, and `n8n.tekne.sv` to `192.168.75.14:5678`.

## Variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `haproxy_ssl_pem` | `null` | Full PEM contents, usually from vault |
| `haproxy_ssl_pem_path` | `null` | Controller path to a PEM file |
| `haproxy_container_name` | `haproxy` | Container name |
| `haproxy_container_image` | `haproxytech/haproxy-alpine:3.3` | Image tag |
| `haproxy_certbot_enabled` | `false` | Issue the certificate on the host |
| `haproxy_certbot_domain` | `tekne.sv` | Let's Encrypt directory/certificate base name |
| `haproxy_certbot_wildcard` | `*.tekne.sv` | Requested wildcard name |
| `haproxy_certbot_email` | `null` | Required when Certbot is enabled |
| `haproxy_certbot_venv` | `/opt/certbot` | Certbot Python virtual environment |
| `haproxy_cloudflare_api_token` | `null` | Token used when Certbot is enabled |

## Tags

`haproxy`, `config`, `certbot`
