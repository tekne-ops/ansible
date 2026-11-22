# tekne.common

Host baseline used by personal and work playbooks. This collection does not depend on tekne.personal or tekne.work.

Depends on `ansible.posix`, `community.docker`, and `community.general`.

## Roles

- `user` — Creates system users, SSH keys, sudoers, home dotfiles
- `hostname` — Captures hostname from /etc/hostname as persistent fact
- `network` — systemd-networkd, systemd-resolved DNS (DoT), Wi-Fi, bridge
- `os` — CPU governor, irqbalance, fstrim, reflector, locale, NTP, tekne repos
- `nftables` — Firewall policies (server, workstation-docker, workstation)
- `docker` — Docker Engine, Compose, Buildx, daemon.json, dockers network
- `libvirt` — libvirt, QEMU, dnsmasq, user groups

## Filters

- `tekne.common.openssh_identity` — Repairs SSH keys whose vault YAML folded line breaks into spaces. Normalizes public keys to `type <one-base64-blob> [comment]` and restores PEM private key line breaks.
