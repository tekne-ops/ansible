# Bootstrap Role

Post-install bootstrap for workstations. Installs extra packages, optionally runs OneDrive first sync and home symlinks, configures Bluetooth, and applies XFCE desktop settings.

## What It Does

**Execution order:**

1. **Network check** – Waits for connectivity (ping archlinux.org) before packages.
2. **Package installation** – Installs `bootstrap_packages` via pacman (e.g. Chrome, Zoom, VS Code, Cursor, gaming/office apps). Verifies installation.
3. **OneDrive sync and desktop startup** (`tasks/onedrive_sync.yml`) – Only runs on hosts in `onedrive_hosts`. All current personal host profiles leave it empty. Normal convergence does not pause for Microsoft authentication: when no database exists it prints instructions for the dedicated authentication play. `./playbooks/personal/onedrive-auth.sh` sets `bootstrap_onedrive_interactive=true`, starts the first sync with `--resync --resync-auth` in a pseudo-terminal, pauses for device login, and waits for completion. A database with the `initial-hash` sentinel triggers a repair resync. The role disables lingering and uses desktop startup so the client does not start before the notification service is available.
4. **OneDrive cleanup** – On hosts outside `onedrive_hosts`: removes autostart files and stops/disables the user `onedrive.service` when an active session permits it.
5. **Symlinks and Cursor** (`tasks/symlinks.yml`) – Creates OneDrive links only on `onedrive_hosts`, warning when a source is missing. `bootstrap_cursor_restore` runs as `bootstrap_user` whenever its script exists. SSH directory/key permission handling is independent of OneDrive host membership.
6. **Bluetooth** (`tasks/bluetooth.yml`) – When `/etc/bluetooth/main.conf` exists, applies `bootstrap_bluetooth_config` (lineinfile) and notifies `restart bluetooth`.
7. **XFCE** (`tasks/xfce.yml`) – Configures desktop for `bootstrap_user`: wallpaper per monitor, cursor/GTK/WM/icon themes, keyboard shortcuts (Super+t terminal, Super+b browser), workspace count, Smooth event sounds, fonts, predictable sessions (`SaveOnExit=false`), fullscreen compositor unredirect, and automatic display extension/profile activation. Uses `xfconf-query` against the active user session.

## Requirements

- `tekne.common.user` run first (users exist).
- For OneDrive sync: `onedrive_hosts` must include the hostname. Initial authentication uses `./playbooks/personal/onedrive-auth.sh`; normal bootstrap runs do not pause.
- For XFCE: an XFCE session and display. Tasks resolve `bootstrap_user` through `getent` and use that account's runtime directory.

## Role Variables

### defaults/main.yml

| Variable | Default | Description |
|----------|---------|-------------|
| `bootstrap_user` | `dvaliente` | User for OneDrive sync and XFCE config |
| `bootstrap_group` | `users` | User's group |
| `bootstrap_home` | `/home/{{ bootstrap_user }}` | Home directory |
| `onedrive_hosts` | `[]` | Hosts that install and configure OneDrive; empty skips sync, autostart, and home links |
| `bootstrap_onedrive` | `/srv/OneDrive` | OneDrive sync directory |
| `bootstrap_onedrive_config_dir` | `{{ bootstrap_home }}/.config/onedrive` | OneDrive config dir (config file inside) |
| `bootstrap_onedrive_binary` | `/usr/bin/onedrive` | OneDrive binary |
| `bootstrap_onedrive_sync_options` | `--sync --download-only --verbose --resync --resync-auth` | First sync options |
| `bootstrap_onedrive_sync_timeout` | `3600` | First sync timeout (seconds) |
| `bootstrap_onedrive_interactive` | `false` | Pause for device login; enabled by the dedicated auth play |
| `bootstrap_onedrive_auth_log` | `/tmp/tekne-onedrive-first-sync.log` | Interactive sync authentication log |
| `bootstrap_bluetooth_name` | `{{ ansible_hostname \| default('BlueZ') }}` | Bluetooth device name |
| `bootstrap_xfce_wallpaper` | Path in Pictures/Wallpapers | Wallpaper image path |
| `bootstrap_xfce_monitors` | empty | Monitor names for wallpaper. Tekne host profiles set the outputs. |
| `bootstrap_xfce_cursor_theme` | `Bibata-Original-Amber` | Cursor theme |
| `bootstrap_xfce_wm_theme` | `minimal-grey2` | Window manager theme |
| `bootstrap_xfce_gtk_theme` | `Adwaita-dark` | GTK theme |
| `bootstrap_xfce_icon_theme` | `Flat-Remix-Cyan-Dark` | Icon theme |
| `bootstrap_xfce_font` | `Sans 11` | Default font |
| `bootstrap_xfce_monospace_font` | `Monospace 11` | Monospace font |
| `bootstrap_xfce_font_rgba` | `rgb` | Font RGBA |
| `bootstrap_xfce_workspace_count` | `1` | Workspace count |
| `bootstrap_xfce_skip_if_no_display` | `true` | Skip XFCE when no display |
| `bootstrap_packages` | See below | Pacman packages to install |
| `bootstrap_cursor_restore` | `/srv/code/tekne/bash/bin/restore-cursor` | Script that restores Cursor configuration |

**Default `bootstrap_packages`:** google-chrome, zoom, ventoy-bin, visual-studio-code-bin, cursor-bin, teams-for-linux-bin, httpfs2-2gbplus, crossover, deezer, asar, imagemagick, liblqr, omnissa-horizon-client, transmission-qt, microsoft-edge-stable-bin, ocs-url, bitwarden-bin, yubico-authenticator-bin.

### Additional defaults

- **OneDrive:** `bootstrap_onedrive_config_dir` follows `bootstrap_home`; `bootstrap_onedrive_interactive` selects the dedicated device-login flow.
- **Symlinks:** `bootstrap_symlinks` – list of `src`/`dest`. Examples: Documents, notes, bashrc, Remmina, SSH config, Pictures, avatar (`.face`, `.face.icon`), `bin/asd`. SSH identity keys come from the user role. Cursor is restored by `bootstrap_cursor_restore`.
- **Bluetooth:** `bootstrap_bluetooth_config` – list of `regexp`/`line` for `/etc/bluetooth/main.conf` (Name, AutoEnable, SessionMode, StreamMode, NameResolving, MultiProfile, ControllerMode, FastConnectable, JustWorksRepairing). `JustWorksRepairing` is `always` so a mouse can initiate Just Works pairing without a confirmation dialog. `FastConnectable` stays `false` because the Aerox 9 Bluetooth link is BLE and classic fast page scan prevents that connection.

## Task Files

| File | Purpose |
|------|---------|
| `main.yml` | Network wait, package install, OneDrive sync/cleanup, symlinks, bluetooth, xfce |
| `onedrive_sync.yml` | First sync (with pause for auth), desktop-aware user service startup |
| `symlinks.yml` | Create symlinks from `bootstrap_symlinks`, keep `~/.ssh` at mode 0700, run `restore-cursor` |
| `bluetooth.yml` | lineinfile on `/etc/bluetooth/main.conf`, notify restart bluetooth |
| `xfce.yml` | xfconf-query for wallpaper, themes, shortcuts, workspaces, sounds, fonts, sessions, compositor and displays |

## Handlers

The role defines `Restart bluetooth` and notifies `restart bluetooth` after changing `/etc/bluetooth/main.conf`.

## Symlinks (from defaults)

Typical links (customize via `bootstrap_symlinks`): OneDrive/Documents → ~/Documents; Documents/notes → ~/.local/share/notes; bashrc.txt → ~/.bashrc; Remmina config; SSH config; Pictures; avatar → .face / .face.icon; bin/asd from script. Cursor is restored by `/srv/code/tekne/bash/bin/restore-cursor`.

## Tags

| Tag | Description |
|-----|-------------|
| `bootstrap` | All bootstrap tasks |
| `network` | Network wait |
| `packages` | Package install and verify |
| `onedrive` | OneDrive sync, cleanup, and service |
| `sync` | First sync and auth pause |
| `service` | OneDrive XFCE autostart and user-service lifecycle |
| `symlinks` | Symlink creation and SSH permissions |
| `ssh` | SSH dir and key permissions (inside symlinks) |
| `bluetooth` | Bluetooth config |
| `xfce` | XFCE desktop config |
| `wallpaper` | Wallpaper per monitor |
| `cursor` | `restore-cursor` and the XFCE cursor theme |
| `theme` | WM/GTK/icon themes |
| `shortcuts` | Keyboard shortcuts |
| `workspaces` | Workspace count |
| `sounds` | Input/event sounds |
| `fonts` | Font and RGBA |
| `verify` | Package verification |
   100|
## Example Playbook

Tekne playbooks set `bootstrap_xfce_monitors` from `inventories/personal/host_vars`. ASTER uses `eDP-1` and `DP-1-1`. YUGEN uses `DP-1`, `DP-2`, and `DP-3`.

```yaml
- hosts: localhost
  roles:
    - tekne.common.user
    - tekne.personal.onedrive
    - role: tekne.personal.bootstrap
      vars:
        bootstrap_user: dvaliente
        bootstrap_xfce_monitors: ["DP-1", "DP-2", "DP-3"]
```

## Notes

- **OneDrive initial authentication** uses `./playbooks/personal/onedrive-auth.sh`; ordinary bootstrap runs print guidance instead of pausing.
- OneDrive is disabled on ASTER, YUGEN, and KVM because `onedrive_hosts` is empty in every current profile.
- OneDrive monitor mode starts only in XFCE after the notification service is available. The user service is intentionally not enabled at `default.target`, and lingering is intentionally disabled.
- Symlinks are created only when the **source** exists; missing sources are reported and skipped.
- XFCE tasks resolve `bootstrap_user` through `getent` and use that account's runtime directory; no fixed UID is assumed.
- The role includes its own `Restart bluetooth` handler.

## License

MIT-0
   130|
## Author

dvaliente
