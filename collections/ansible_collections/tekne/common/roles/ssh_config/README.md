# SSH Config Role

Reads SSH host entries from HashiCorp Vault KV v2 over the HTTP API (`ansible.builtin.uri`) and renders `~/.ssh/config` (mode `0600`) for each target user. Supports direct token auth (`VAULT_TOKEN`) or AppRole login (`VAULT_ROLE_ID` + `VAULT_SECRET_ID`).

Because it lives in `tekne.common` and uses only `ansible.builtin`, both `tekne.personal` and `tekne.work` playbooks can import it without extra third-party collections.

## Vault KV v2 Layout

Store one secret per host alias under `<ssh_config_vault_mount>/<ssh_config_vault_prefix>/<host>` (default `kv/secret/ssh/hosts/<host>`):

```bash
vault kv put kv/secret/ssh/hosts/aster \
  hostname=192.168.135.10 \
  user=dvaliente \
  port=22 \
  identity_file=~/.ssh/id_rsa \
  identities_only=true
```

Supported fields per host secret:

| Field | Required | Default | Description |
|---|---|---|---|
| `hostname` | Yes | - | IP or DNS name (`HostName`) |
| `user` | No | `ssh_config_default_user` (`dvaliente`) | Login username (`User`) |
| `port` | No | `ssh_config_default_port` (`22`) | SSH port (`Port`) |
| `identity_file` | No | `ssh_config_default_identity_file` (`~/.ssh/id_rsa`) | Key path (`IdentityFile`) |
| `identities_only` | No | `false` | Adds `IdentitiesOnly yes` when true |
| `forward_agent` | No | `false` | Adds `ForwardAgent yes` when true |
| `proxy_jump` | No | `""` | Optional `ProxyJump` host |
| `extra_options` | No | `{}` | Map of additional `Key: Value` SSH options |

## Vault Policy

Scope a token or AppRole strictly to reading these entries:

```hcl
path "kv/data/secret/ssh/hosts/*" { capabilities = ["read"] }
path "kv/metadata/secret/ssh/hosts" { capabilities = ["list"] }
```

## Variables

| Variable | Default | Description |
|---|---|---|
| `ssh_config_vault_url` | `VAULT_ADDR` or `https://vault.tekne.sv` | Vault API base URL (through HAProxy, reachable from every LAN host) |
| `ssh_config_vault_token` | `VAULT_TOKEN` | Vault token (`no_log`); takes precedence over AppRole |
| `ssh_config_vault_role_id` | `VAULT_ROLE_ID` | AppRole `role_id` |
| `ssh_config_vault_secret_id` | `VAULT_SECRET_ID` | AppRole `secret_id` (`no_log`) |
| `ssh_config_vault_approle_mount` | `approle` | AppRole auth mount |
| `ssh_config_vault_mount` | `kv` | KV v2 mount name |
| `ssh_config_vault_prefix` | `secret/ssh/hosts` | Prefix under the mount |
| `ssh_config_vault_validate_certs` | `true` | Verify Vault TLS certificate |
| `ssh_config_hosts` | `[]` | Explicit host list; empty auto-lists all keys under prefix |
| `ssh_config_users` | `[{name: dvaliente, group: users}]` | Target accounts |
| `ssh_config_default_group` | `users` | Fallback group for `.ssh` and `config` |

## Example Usage

Run with AppRole credentials:

```bash
VAULT_ROLE_ID="<role-id>" VAULT_SECRET_ID="<secret-id>" \
  ansible-playbook playbooks/personal/server.yml \
  -i inventories/personal/hosts.yml --tags ssh_config --ask-vault-pass --ask-become-pass
```

Or store `ssh_config_vault_role_id` and `ssh_config_vault_secret_id` in `inventories/personal/group_vars/all/vault.yml` and run without extra env vars.

## Tags

`ssh_config`, `validation`
