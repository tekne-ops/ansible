# OS Role

Configures Arch Linux system settings: CPU governor, irqbalance, fstrim, reflector (mirrors), locale, NTP, pacman settings, THEMIS services, and tekne repo clones.

Network configuration lives in **`tekne.common.network`** (run with tag `network-host`).

## What It Does

1. **CPU governor** – Sets the governor in `/etc/default/cpupower-service.conf` (skipped on hosts in `os_cpupower_skip_hosts`). Enables cpupower.service on hosts in `os_cpupower_start_hosts` (YUGEN: `performance`, others: `schedutil`).
2. **irqbalance** – Enables and starts on `os_irqbalance_start_hosts` (ASTER, THEMIS); disables on `os_irqbalance_stop_hosts` (YUGEN).
3. **fstrim** – Enables `fstrim.timer` for weekly TRIM.
4. **Reflector** – Installs the steady-state policy at `/etc/xdg/reflector/reflector.conf` and enables `reflector.timer` only.
5. **Locale** – Sets `LANG` in `/etc/locale.conf`, uncomments locale in `/etc/locale.gen`, runs `locale-gen` (via handler).
6. **THEMIS services** – cronie, irqbalance, sshd (enable/start) when `os_manage_server_services` is true.
7. **NTP** – Enables NTP with `timedatectl set-ntp true`.
8. **Mirrors** – Ranks a mirrorlist candidate with reflector, installs it only when it contains servers, and limits pacman to five parallel downloads. Sets `NoExtract = etc/pacman.d/mirrorlist` so pacman-mirrorlist does not replace the managed list.
9. **Tekne repos** – Clones or updates bash, python, and the ansible repository under `/srv/code/tekne` (requires network and `git_token` in vault; run `network` role first). Missing checkouts are cloned; clean checkouts are fast-forwarded; dirty checkouts are skipped with a debug message (local edits are never force-reset). Adds tekne bash paths to `/etc/profile.d/tekne-bash.sh`, normalizes ownership and directory/file modes recursively under `/srv/code`, and makes bash scripts and bin files executable.

## Handlers

| Handler | Description |
|---------|-------------|
| `Generate locales` | Runs `locale-gen` |
| `restart bluetooth` | Restarts bluetooth.service (for bootstrap role) |

## Tags

| Tag | Description |
|-----|-------------|
| `os` | All OS tasks |
| `system_config` | Reflector directory and config |
| `cpupower` | CPU governor, cpupower.service, irqbalance |
| `fstrim` | Weekly fstrim timer |
| `locale` | Locale settings and locale-gen |
| `ntp` | NTP enable |
| `mirrors` | Reflector policy, weekly timer, checked mirrorlist, pacman download settings |
| `themis_services` | THEMIS cronie/irqbalance/sshd |
| `tekne_bash` / `tekne_python` / `tekne_ansible` | Repo clones and PATH |
| `bash_executable` | Make bash scripts and bin files executable |

## Role Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `os_cpupower_governor` | `schedutil` | CPU governor (YUGEN overrides to `performance`) |
| `os_cpupower_start_hosts` | `[]` | Hosts that start cpupower.service |
| `os_cpupower_skip_hosts` | `[]` | Hosts that skip governor config (ASTER uses TLP) |
| `os_irqbalance_start_hosts` | `[]` | Hosts that start irqbalance.service |
| `os_irqbalance_stop_hosts` | `[]` | Hosts that stop irqbalance.service |
| `os_manage_server_services` | `false` | Enable cronie/irqbalance/sshd (THEMIS) |
| `os_locale` | `en_US.UTF-8` | System locale |
| `os_parallel_downloads` | `5` | Pacman parallel downloads |
| `os_clone_tekne_repos` | `true` when `git_token` defined | Clone tekne repos under /srv/code |

## License

MIT
