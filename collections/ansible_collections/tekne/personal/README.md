# tekne.personal

Desktop, audio, gaming, and homelab service roles. A personal playbook may call a tekne.work role. This collection does not depend on tekne.work.

Requires Ansible Core 2.19 or later. Repository CI tests `ansible.posix <3`, `community.docker <6`, and `community.general <13`.

Depends on `tekne.common`, `amazon.aws`, `ansible.posix`, `community.docker`, and `community.general`.

## Roles

- `bootstrap` — Post-install: packages, OneDrive sync/cleanup, symlinks, Bluetooth, XFCE settings
- `gaming` — Gaming packages, GameMode, MangoHud, gamescope, Wine/Proton, NTSync, X-session launcher
- `gpu` — GPU drivers (NVIDIA discrete, hybrid PRIME, Intel/Mesa) with power management
- `kde` — KDE Plasma desktop (alternative to XFCE)
- `xfce4` — XFCE4 desktop, LightDM, themes, portals, backgrounds
- `pipewire` — PipeWire/WirePlumber user config, Bluetooth codecs, HD 660S EQ
- `onedrive` — OneDrive client install/config (opt-in via `onedrive_hosts`)
- `gerbera` — Gerbera UPnP media server container
- `repotekne` — Tekne package repository container
- `hermes` — EC2 instance provisioning and configuration
- `n8n` — n8n workflow automation container
