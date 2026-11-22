# Playbooks

Personal entrypoints run against `inventories/personal`. Work entrypoints run against `inventories/work`. Each playbook asserts `tekne_context` before it changes anything.

## Playbooks

| Playbook | Inventory | Hosts | Description |
|----------|-----------|-------|-------------|
| `personal/workstation.yml` | `inventories/personal` | ASTER, YUGEN, KVM | Workstation roles (user, network, os, pipewire, gpu, xfce4, kde, gaming, onedrive, bootstrap, nftables, docker, libvirt, hermes) |
| `personal/server.yml` | `inventories/personal` | THEMIS | Server roles (user, network, os, gpu, nftables, docker, libvirt, haproxy, repotekne, gerbera, consul, jenkins, vault, hermes) |
| `personal/main.yml` | `inventories/personal` | ASTER, YUGEN, KVM, THEMIS | Dispatcher: workstation roles for non-THEMIS, server roles for THEMIS |
| `personal/onedrive-auth.yml` | `inventories/personal` | workstations | Interactive OneDrive login (skipped on ASTER/YUGEN) |
| `work/k8s.yml` | `inventories/work` | Kubernetes nodes | k8s role |

## Shell Scripts

| Script | Description |
|--------|-------------|
| `personal/workstation.sh` | Detects hostname, reads profile from `install/profiles/hosts.json`, runs workstation playbook with correct tags |
| `personal/workstation-aster.sh` | Wrapper for ASTER |
| `personal/workstation-yugen.sh` | Wrapper for YUGEN |
| `personal/server.sh` | Wrapper for THEMIS |
| `personal/consul.sh` | Run Consul role on THEMIS |
| `personal/jenkins.sh` | Run Jenkins role on THEMIS |
| `personal/vault.sh` | Run Vault role on THEMIS; pass `-e vault_initialize=true` once for initialization |
| `personal/hermes.sh` | Run Hermes role (EC2 provisioning) |
| `personal/onedrive-auth.sh` | Run OneDrive authentication |

## Host Profiles

Host profiles for the personal machines are `inventories/personal/host_vars/<HOSTNAME>.yml`. The hostname task loads the file that matches `/etc/hostname`.

Install profiles (disk layout, kernel, packages) are in `install/profiles/hosts.json`.
