# tekne.common

Host baseline used by personal and work playbooks. This collection does not depend on tekne.personal or tekne.work.

Requires Ansible Core 2.19 or later. Repository CI tests `ansible.posix <3`, `community.docker <6`, and `community.general <13`.

Depends on `ansible.posix`, `community.docker`, and `community.general`.

## Roles

- `user` — Creates system users, SSH keys, sudoers, home dotfiles
- `hostname` — Captures hostname from /etc/hostname as persistent fact
- `network` — systemd-networkd, systemd-resolved DNS (DoT), Wi-Fi, bridge
- `os` — CPU governor, irqbalance, fstrim, reflector, locale, NTP, tekne repos
- `nftables` — Firewall policies (server, workstation-docker, workstation)
- `docker` — Docker Engine, Compose, Buildx, daemon.json, dockers network
- `libvirt` — libvirt, QEMU, dnsmasq, user groups
- `ssh_config` — Renders `~/.ssh/config` from HashiCorp Vault KV v2 (token or AppRole; opt-in via `--tags ssh_config`)

## Filters

- `tekne.common.openssh_identity` — Repairs SSH keys whose vault YAML folded line breaks into spaces. Normalizes public keys to `type <one-base64-blob> [comment]` and restores PEM private key line breaks.
