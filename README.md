# ansible

One private Ansible repository for personal and professional automation. Personal and professional projects are separate collections, inventories, and playbooks. Shared host setup lives in a third collection that both sides can use.

## Layout

```
collections/ansible_collections/tekne/
  common/      shared host baseline
  personal/    desktop and homelab roles
  work/        Kubernetes and service-platform roles
inventories/personal/    workstations and THEMIS, including the encrypted vault
inventories/work/        Kubernetes cluster
playbooks/personal/      local personal entrypoints
playbooks/work/          work entrypoints
install/                 Arch installer and profile definitions
scripts/vault-pass-client.sh
tests/                   repository layout and hardening tests
```

`tekne.common` does not depend on the other two collections. `tekne.personal` and `tekne.work` depend on `tekne.common` and do not depend on each other. The personal server playbook calls `tekne.work` roles for THEMIS.

There is no default inventory. Every run passes `-i`.

## Run

Install third-party collections once. They go into `.ansible/collections`, which is not committed.

```bash
ansible-galaxy collection install -r requirements.yml
```

Personal workstation:

```bash
ansible-playbook playbooks/personal/workstation.yml \
  -i inventories/personal/hosts.yml \
  --ask-vault-pass
```

Personal server (THEMIS):

```bash
./playbooks/personal/server.sh
```

Work Kubernetes nodes:

```bash
ansible-playbook playbooks/work/k8s.yml -i inventories/work/hosts.yml
```

`./playbooks/personal/workstation.sh` reads the host profile in `install/profiles/hosts.json` and selects the playbook, inventory, and maintenance tags. Passing `--tags` yourself replaces those maintenance tags instead of OR’ing with them. Opt-in roles such as `ssh_config` use `--tags ssh_config --ask-vault-pass`.

## Vault

Encrypted secrets for personal hosts are in `inventories/personal/group_vars/all/vault.yml`. Ansible loads that file with the inventory, so a personal run needs the vault password even for a single tag. The password is not stored in this repository.

`scripts/vault-pass-client.sh` reads `ansible/vault/personal` or `ansible/vault/work` from `pass` and refuses any other source. The committed vault has no vault-id label, and `ansible.cfg` does not call the script yet. After re-keying with `--encrypt-vault-id personal`, point `vault_identity_list` at the script.

There is no work vault until work secrets exist. Do not add them to the personal vault.

## Installer

From the repo root on a live ISO:

```bash
./install/arch-install.sh --vault-password-file ~/.vault_pass ASTER
```

Run the installer as root from an Arch live environment. It detects THEMIS, ASTER, YUGEN, or KVM from the hostname/DMI, or accepts an explicit profile. A full installation securely erases NVMe user data, repartitions the selected disks, and creates new filesystems. Confirmation requires typing the exact hostname.

Useful options are `--dry-run`, `--skip-network-wait`, `--vault-password-file PATH`, and `--from-task N` (0–9). Resume skips the destroy confirmation and is not a safe general rerun mode. Logs default to `/var/log/arch-install.log`.

The installer stages this exact checkout under `/media/ansible`, installs third-party collections, runs the profile's chroot tags with `install_chroot_phase=true`, and prints the required post-reboot maintenance command. ASTER live Wi-Fi is connected before partitioning but deliberately not reconnected inside the chroot. With a vault password file, the installer validates `user_password` (and `git_token` on THEMIS), stages the password file temporarily with mode `0600`, and removes it during cleanup.

Workstation chroot tags include `ssh_config`, so task 9 writes `~/.ssh/config` from HashiCorp Vault KV while the live ISO still has network. That preflight also requires non-empty Ansible Vault `role_id` and `secret_id`. THEMIS omits `ssh_config` from chroot tags because Vault is not running yet; after Vault is online, run `./playbooks/personal/server.sh --tags ssh_config --ask-vault-pass`.

Host profiles are defined in `install/profiles/hosts.json` (single source of truth). The installer uses `install/lib/tekne_profiles.py` to load them into bash associative arrays.

| Host | Storage |
|------|---------|
| THEMIS | F2FS ROOT, DOCKER, and CACHE volumes |
| ASTER | ext4 ROOT and XFS HOME |
| YUGEN | ext4 ROOT, XFS GAMES at `/home/dvaliente/Games`, and XFS HOME |
| KVM | virtio F2FS ROOT and HOME |

The ESP is 1024 MiB and the final partition reserves 4 MiB. CPU vendor detection selects Intel or AMD microcode. UKI generation runs after Ansible so the final boot image includes all installed hooks. Plymouth uses the `bgrt` theme to retain the firmware logo through boot and shutdown/restart. The installer replaces existing `BOOT` firmware entries and cleans up temporary mounts on exit.

### Autoinstall rendering

`install/render_autoinstall.py` renders a separate Ubuntu autoinstall template. Supply an existing template with `--template`; the default `install/autoinstall.yaml` is not committed. Vault input defaults to the legacy `vars/vault.yml` path, so pass `--vault-file` when using the personal inventory vault. See `--help` for password-hash, Wi-Fi, authorized-key, and output options.

Rendering requires PyYAML and `ansible-vault` for vault input. It refuses unresolved `REPLACE_WITH_*` tokens, `CHANGE_ME`, empty/multiline/quoted replacement values, and writes output atomically with mode `0600`.

`install/efi.sh` is a legacy ASTER-specific manual recovery helper for `/dev/nvme0n1p1`. It directly modifies firmware boot entries and is superseded by the UKI finalization in `arch-install.sh`; it is not part of the normal installation path.

## Testing

```bash
python3 install/tests/test_profiles.py
python3 install/tests/test_render_autoinstall.py
python3 tests/test_layout.py
python3 tests/test_hardening.py
```

## Hosts

| Host | Type | Notes |
|------|------|-------|
| THEMIS | Server | Docker, libvirt, Consul, Jenkins, Vault, HAProxy, Gerbera, repotekne |
| ASTER | Laptop | Hybrid Intel+NVIDIA, XFCE, LightDM, gaming |
| YUGEN | Desktop | Discrete NVIDIA, XFCE, LightDM, gaming, Docker, libvirt |
| KVM | VM | Intel/Mesa, minimal workstation |

OneDrive is disabled by default on ASTER, YUGEN, and KVM (`onedrive_hosts: []`). Enabling it requires adding the hostname to `onedrive_hosts` and including `onedrive` in that host's maintenance tags. Initial authentication uses `./playbooks/personal/onedrive-auth.sh`.

The test commands cover profile policy, safe autoinstall rendering, collection layout, and declarative hardening. They do not perform full playbook convergence or exercise disk installation, UKI generation, AWS, OneDrive login, or Vault initialization. Role-level test assets also exist under each collection's `roles/*/tests` directories.
