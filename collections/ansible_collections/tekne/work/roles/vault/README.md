# Vault

Runs the official HashiCorp Vault image as a persistent, single-node HTTPS server on the `dockers` network at `192.168.75.15`. HAProxy publishes it as `vault.tekne.sv`.

The image is pinned to Vault 2.2.2 by digest. The role does not use development mode, plaintext HTTP, an in-memory store, or automatic unsealing.

## Service addresses

| Service | Container address | External address |
|---------|-------------------|------------------|
| Consul | `192.168.75.11:8500` | `consul.tekne.sv` |
| Jenkins | `192.168.75.12:8080` | `jenkins.tekne.sv` |
| repotekne | `192.168.75.13:80` | `repo.tekne.sv` |
| n8n | `192.168.75.14:5678` | `https://n8n.tekne.sv` |
| Vault | `192.168.75.15:8200` | `https://vault.tekne.sv` |

Run `tekne.common.docker` first to create `dockers`. HAProxy is a separately managed external backend; the server playbook configures it before Vault, while `vault.sh` manages Vault and nftables without changing HAProxy. THEMIS's firewall allows port 8200 only from localhost and `192.168.75.0/24`; normal clients use HAProxy on port 443.

## What it does

- Uses `server` mode and an HCL configuration, not the image's development default.
- Enables TLS, the web UI, `IPC_LOCK`, and Vault's file-permission check.
- Pins the image, network, and volumes with strict comparisons.
- Stores encrypted Vault data under `/srv/docker/vault/file`.
- Copies the configured certificate/key sources into `/srv/docker/vault/tls` with ownership restricted to the official image's UID/GID (`100:1000`). On THEMIS both point at HAProxy's combined PEM. Ansible never templates or logs the key.
- Optionally initializes Vault and writes the one-time response to `/srv/docker/vault/initial-credentials.json` with mode `0600`.
- Optionally enables a file audit device after initialization and unsealing.

## Initialize and unseal

Start the server without initialization:

```bash
./playbooks/personal/vault.sh
```

On THEMIS the host profile already points both TLS inputs at HAProxy's combined PEM. When running on another host with the generic defaults, override both paths:

```bash
./playbooks/personal/vault.sh \
  -e vault_tls_cert_source=/srv/docker/haproxy/tekne.sv.pem \
  -e vault_tls_key_source=/srv/docker/haproxy/tekne.sv.pem
```

The configured certificate must be valid and issued for `vault.tekne.sv` before
clients can verify it. A wildcard `*.tekne.sv` certificate covers that name.

Initialize once:

```bash
./playbooks/personal/vault.sh -e vault_initialize=true
```

The server remains sealed. Move the unseal shares out of `initial-credentials.json` to separate secure locations. Do not commit or share that file. Unseal with the configured threshold of three shares; never store those shares in this repository or beside the Vault data for automatic unsealing. Create a scoped administrator and revoke the initial root token after setup.

Subsequent runs leave `vault_initialize=false` and refuse to reinitialize an existing server. The role never reads the initial root token automatically.

## Audit logging

Set `vault_audit_enabled=true` and provide a scoped `vault_admin_token` through Ansible Vault or `-e` after unsealing. The file audit device writes `/srv/docker/vault/logs/vault_audit.log` and hashes sensitive string values by default. LIST response bodies are elided to limit log size.

HashiCorp recommends at least two independent audit devices. This role manages one; add a second destination before relying on Vault for production secrets, because Vault blocks API requests when no enabled audit device can write.

## Storage and availability

The supported filesystem backend is appropriate for a durable single server, not HA. Back up `/srv/docker/vault/file` with a filesystem-consistent snapshot or while Vault is sealed. Filesystem permissions still matter even though Vault encrypts stored data. For HA, migrate to integrated storage (Raft) or another HA-capable backend and follow the corresponding clustering design.

## Variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `vault_container_name` | `vault` | Container name |
| `vault_docker_image` | `hashicorp/vault:2.2.2@sha256:…` | Image pinned by digest |
| `vault_docker_network` | `dockers` | Docker network |
| `vault_docker_ip` | `192.168.75.15` | Static address on `dockers` |
| `vault_directory` | `/srv/docker/vault` | Config, storage, logs, and TLS parent |
| `vault_domain` | `vault.tekne.sv` | Advertised HTTPS name |
| `vault_api_url` | `https://vault.tekne.sv` | External API through HAProxy on port 443 |
| `vault_cluster_url` | `https://192.168.75.15:8200` | Internal cluster/API address |
| `vault_tls_cert_source` | `/etc/letsencrypt/live/tekne.sv/fullchain.pem` | Existing host full chain |
| `vault_tls_key_source` | `/etc/letsencrypt/live/tekne.sv/privkey.pem` | Existing host private key |
| `vault_initialize` | `false` | Opt-in one-time initialization |
| `vault_initialization_key_shares` | `5` | Generated unseal shares |
| `vault_initialization_key_threshold` | `3` | Shares required to unseal |
| `vault_audit_enabled` | `false` | Opt-in file audit configuration |
| `vault_admin_token` | `null` | Scoped administrator token; never logged |
| `vault_disable_mlock` | `false` | Keep sensitive memory locked |

See `defaults/main.yml` and `meta/argument_specs.yml` for all variables.

## Tags

`vault`, `config`, `tls`, `docker`, `verify`, `init`, `audit`

## References

- [Official Vault container image](https://hub.docker.com/r/hashicorp/vault)
- [Vault documentation](https://developer.hashicorp.com/vault)
- [Vault configuration parameters](https://developer.hashicorp.com/vault/docs/configuration)
- [Filesystem storage backend](https://developer.hashicorp.com/vault/docs/configuration/storage/filesystem)
- [Initialization command](https://developer.hashicorp.com/vault/docs/commands/operator/init)
- [Audit devices](https://developer.hashicorp.com/vault/docs/audit)
