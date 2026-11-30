# Playbooks

Personal entrypoints use `inventories/personal`. Work entrypoints use `inventories/work`. There is no default inventory. Each personal playbook reads `/etc/hostname`, checks the hostname allowlist, and loads `inventories/personal/host_vars/<HOSTNAME>.yml` when present. A missing host-vars file falls back to role defaults.

## Entry points

| Playbook | Allowed hostnames | Roles |
|----------|-------------------|-------|
| `personal/workstation.yml` | ASTER, YUGEN, KVM | user, network, os, pipewire, gpu, xfce4, kde, gaming, onedrive, bootstrap, nftables, docker, libvirt, hermes, ssh_config |
| `personal/server.yml` | THEMIS | user, network, os, gpu, nftables, docker, libvirt, haproxy, repotekne, gerbera, consul, jenkins, vault, hermes, ssh_config |
| `personal/main.yml` | ASTER, YUGEN, KVM, THEMIS | Dispatches to workstation or server role lists |
| `personal/onedrive-auth.yml` | ASTER, YUGEN, KVM | Interactive OneDrive authentication for hosts opted into `onedrive_hosts` |
| `work/k8s.yml` | Kubernetes inventory | k8s and opt-in ssh_config |

`ssh_config` is tagged `never` in every integration, so ordinary and untagged runs skip it. It reads HashiCorp Vault KV v2 and authenticates with a scoped `VAULT_TOKEN`, or AppRole via `VAULT_ROLE_ID`/`VAULT_SECRET_ID` (or Ansible Vault vars `role_id`/`secret_id`). That is separate from the encrypted personal Ansible Vault. See `tekne.common.ssh_config` for the required policy and invocation.

The personal inventory uses local `localhost` groups; hostname-based profile selection determines which physical machine is being configured. Role names above describe full playbook coverage. Maintenance wrappers select narrower tag sets.

## Wrappers

| Script | Behavior |
|--------|----------|
| `personal/workstation.sh` | Reads `/etc/hostname`, selects the profile's playbook, inventory, and maintenance tags |
| `personal/workstation-aster.sh` | ASTER-specific wrapper |
| `personal/workstation-yugen.sh` | YUGEN-specific wrapper |
| `personal/server.sh` | THEMIS maintenance tags |
| `personal/consul.sh` | Consul only on THEMIS |
| `personal/jenkins.sh` | Jenkins only on THEMIS |
| `personal/vault.sh` | `vault,nftables` on THEMIS; supports `-e vault_initialize=true` |
| `personal/hermes.sh` | Hermes EC2 provisioning/configuration on the current host's entry point |
| `personal/onedrive-auth.sh` | Interactive Microsoft device-login flow |

`workstation.sh` requires `jq`. With no arguments it injects the host's `maintenance_tags` and `--ask-vault-pass`. When the caller already passes `--tags` / `--tags=...`, those tags replace the maintenance list (Ansible ORs multiple `--tags`, so injecting both would run every default role). With other arguments it forwards them and does not auto-add `--ask-vault-pass`, so callers must supply Ansible Vault credentials themselves. Non-root invocations add `--ask-become-pass` unless `-K` / `--ask-become-pass` is already present.

Example opt-in role only:

```bash
./playbooks/personal/workstation-aster.sh --tags ssh_config --ask-vault-pass
```

`consul.sh`, `jenkins.sh`, and `hermes.sh` do not forward arbitrary arguments. Consul and Jenkins assume vault/become credentials are already available. Hermes adds `--ask-vault-pass` and requires AWS credentials plus `hermes_ssh_private_key_file`; see its role README.

`vault.sh` prompts for the personal Ansible Vault and become credentials and forwards additional arguments. THEMIS host variables already set both TLS inputs to `/srv/docker/haproxy/tekne.sv.pem`. Initialization writes `/srv/docker/vault/initial-credentials.json` mode `0600` and leaves Vault sealed. Audit configuration is separately enabled with `vault_audit_enabled=true` after unsealing.

## Maintenance profiles

The wrappers read `install/profiles/hosts.json`:

| Host | Routine maintenance tags |
|------|--------------------------|
| THEMIS | `os,nftables,libvirt,docker-host,haproxy,repotekne,gerbera` |
| ASTER | `network-host,os,gpu,pipewire,gaming,xfce4,bootstrap,nftables` |
| YUGEN | `network-host,os,gpu,pipewire,gaming,xfce4,docker-host,libvirt,bootstrap,nftables` |
| KVM | `network-host,os,pipewire,nftables` |

Consequently routine THEMIS maintenance does not converge Consul, Jenkins, Vault, user, or GPU. Routine workstation maintenance does not run Hermes. OneDrive is currently disabled on every personal host through empty `onedrive_hosts`; enabling it also requires adding `onedrive` to the host's maintenance tags. Initial authentication uses `personal/onedrive-auth.sh`.

Install-time `chroot_ansible_tags` are separate from these maintenance tags. See the root README for the two-phase installation flow. ASTER, YUGEN, and KVM include `ssh_config` in their chroot tags so `~/.ssh/config` is written during `arch-install.sh` task 9 (Vault must already be reachable on the LAN). THEMIS writes it only with an explicit post-Vault `--tags ssh_config` run.
