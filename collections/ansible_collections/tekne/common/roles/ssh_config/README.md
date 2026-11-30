# SSH Config Role

Reads SSH host entries from HashiCorp Vault KV v2 over the HTTP API (`ansible.builtin.uri`) and renders `~/.ssh/config` (mode `0600`) for each target user. Supports direct token auth (`VAULT_TOKEN`) or AppRole login (`VAULT_ROLE_ID` + `VAULT_SECRET_ID`, or Ansible Vault vars `role_id` / `secret_id`).

Because it lives in `tekne.common` and uses only `ansible.builtin`, both `tekne.personal` and `tekne.work` playbooks can import it without extra third-party collections.

Playbook integrations tag the role `[ssh_config, never]`, so it runs only when `--tags ssh_config` is requested (or tags are omitted entirely with `--skip-tags never`).

## When `~/.ssh/config` is written

| Phase | Hosts | Writes `~/.ssh/config`? |
|---|---|---|
| Install chroot (`arch-install.sh` task 9) | ASTER, YUGEN, KVM | Yes — `ssh_config` is in `chroot_ansible_tags` |
| Install chroot | THEMIS | No — Vault is not running yet on a fresh server |
| Post-reboot maintenance (`maintenance_tags`) | all | No — role stays tagged `never` |
| Explicit `--tags ssh_config` | all | Yes — after Vault is reachable |

During workstation installs, task 9 reaches `https://vault.tekne.sv` over the live ISO network (AppRole via Ansible Vault `role_id` / `secret_id`) and templates `~/.ssh/config` after the `user` role creates `~/.ssh`. On THEMIS, run `--tags ssh_config` only after Vault is up, unsealed, and the KV host entries exist.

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

When `ssh_config_hosts` is empty, the role lists keys under the prefix via the KV metadata API and skips trailing-slash “directory” entries. Access the list field as `data['keys']` in Jinja (`.keys` is Python’s `dict.keys` method).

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
| `ssh_config_vault_role_id` | `VAULT_ROLE_ID`, else `role_id` | AppRole role id |
| `ssh_config_vault_secret_id` | `VAULT_SECRET_ID`, else `secret_id` | AppRole secret id (`no_log`) |
| `ssh_config_vault_approle_mount` | `approle` | AppRole auth mount |
| `ssh_config_vault_mount` | `kv` | KV v2 mount name |
| `ssh_config_vault_prefix` | `secret/ssh/hosts` | Prefix under the mount |
| `ssh_config_vault_validate_certs` | `true` | Verify Vault TLS certificate |
| `ssh_config_hosts` | `[]` | Explicit host list; empty auto-lists all keys under prefix |
| `ssh_config_users` | `[{name: dvaliente, group: users}]` | Target accounts |
| `ssh_config_default_group` | `users` | Fallback group for `.ssh` and `config` |
| `ssh_config_default_user` | `dvaliente` | Default `User` when omitted in Vault |
| `ssh_config_default_port` | `22` | Default `Port` when omitted in Vault |
| `ssh_config_default_identity_file` | `~/.ssh/id_rsa` | Default `IdentityFile` when omitted in Vault |

## Example Usage

Preferred: store AppRole credentials as `role_id` and `secret_id` in `inventories/personal/group_vars/all/vault.yml`, then run with the host wrapper and an explicit tag so maintenance tags are not OR’d in:

```bash
./playbooks/personal/workstation-aster.sh --tags ssh_config --ask-vault-pass
```

On THEMIS:

```bash
./playbooks/personal/server.sh --tags ssh_config --ask-vault-pass
```

Or pass credentials via the environment:

```bash
VAULT_ROLE_ID="<role-id>" VAULT_SECRET_ID="<secret-id>" \
  ansible-playbook playbooks/personal/workstation.yml \
  -i inventories/personal/hosts.yml --tags ssh_config --ask-vault-pass --ask-become-pass
```

HashiCorp Vault AppRole credentials are separate from the encrypted personal Ansible Vault password.

## Tags

`ssh_config`, `validation`
