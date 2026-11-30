# Gaming Role

Installs gaming packages and configures game performance on Arch Linux gaming hosts (ASTER, YUGEN). Manages GameMode, MangoHud, gamescope, Wine/Proton, NTSync kernel module, and a dedicated X-session game launcher for YUGEN.

## What It Does

1. **Installs gaming packages** (Steam, Lutris, Wine/Proton, GameMode, MangoHud, gamescope) on every host that runs this role. `gaming_hosts` gates later configuration, not package installation.
2. **On `gaming_xorg_hosts`** (YUGEN only) copies the NVIDIA game-session config to `/etc/X11/yugen-game.conf` and removes the old `/etc/X11/xorg.conf.d/20-yugen-nvidia.conf` drop-in so the XFCE session does not inherit the game metamode
3. **Copies** limits (`@audio` and `@gamemode` nice/rtprio), schedtoold (gamescope, pressure-vessel, pv-adverb), gamemode.ini, ntsync.conf, and `/usr/local/bin/game`
4. **On `gaming_library_hosts`** (YUGEN only) ensures the `games` group exists and sets the game library to `root:games` mode `2775` (default `/home/dvaliente/Games`)
5. **Publishes** Wine (FSYNC/ESYNC/NTSYNC), NVAPI, and NVIDIA shader-cache variables to `/etc/environment` and `/etc/profile.d/gaming-performance.sh`
6. **Loads ntsync** immediately when available and configures it at boot; warns if the running kernel does not ship it. Enables and starts `schedtoold`, creates the `games` and `gamemode` groups, and adds configured users to `gamemode`.
7. **Verifies** packages and deployed files

## Requirements

- `community.general` collection (for `pacman` module)

```bash
    20|ansible-galaxy collection install community.general
```

## Role Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `gaming_packages` | See defaults | List of gaming packages |
| `gaming_hosts` | `[]` | Hostnames that receive gaming packages, limits, schedtoold, gamemode |
| `gaming_xorg_hosts` | `[]` | Hostnames that receive the NVIDIA Xorg game config |
| `gaming_xorg_conf_dest` | `/etc/X11/yugen-game.conf` | Game-session Xorg config, passed to `-xf86config` |
| `gaming_limits_conf_dest` | `/etc/security/limits.d/gaming.conf` | `@audio` and `@gamemode` limits |
| `gaming_script_dest` | `/usr/local/bin/game` | Dedicated X session launcher |
| `gaming_library_hosts` | `[]` | Hostnames with a dedicated game-library mount |
| `gaming_library_path` | `/mnt/games` | Game library path (overridden per-host) |
| `gaming_environment` | See defaults | Wine, NTSync, NVAPI, and shader-cache variables |
| `gaming_gamemode_users` | `dvaliente`, `devops` | Users added to the gamemode group |
| `gaming_xorg_conf_legacy_dest` | `/etc/X11/xorg.conf.d/20-yugen-nvidia.conf` | Legacy game drop-in removed from the desktop session |
| `gaming_schedtoold_conf_dest` | `/etc/schedtoold.conf` | schedtoold policy |
| `gaming_gamemode_ini_dest` | `/etc/gamemode.ini` | GameMode configuration |

### Packages Installed

**Game launchers:** lutris, steam, gamescope

**Wine stack:** wine-tkg-valve-exp-bleeding, winetricks, wine-gecko, wine-mono, proton-ge-custom-bin

**Session and overlays:** openbox, gamemode, lib32-gamemode, mangohud, lib32-mangohud

**Fonts and libraries:** noto-fonts-cjk, lib32-systemd
    50|
## Files Deployed

| Source | Destination | Mode |
|--------|-------------|------|
| `files/game.conf` | `/etc/X11/yugen-game.conf` | 0644 |
| `files/gaming-limits.conf` | `/etc/security/limits.d/gaming.conf` | 0644 |
| `files/game` | `/usr/local/bin/game` | 0755 |
| `files/gamemode.ini` | `/etc/gamemode.ini` | 0644 |
| `files/schedtoold.conf` | `/etc/schedtoold.conf` | 0644 |
| `files/ntsync.conf` | `/etc/modules-load.d/ntsync.conf` | 0644 |
| `files/steam.desktop` | `/usr/local/share/applications/steam.desktop` | 0644 |
| (template) | `/etc/profile.d/gaming-performance.sh` | 0644 |

## Game Script Usage

The `game` script launches games in a dedicated X session with Openbox and GameMode:

```bash
game steam
game lutris
    70|```

## Example Playbook

```yaml
- hosts: gaming-pc
  roles:
    - tekne.personal.gaming
```

## Tags

    80|| Tag | Description |
|-----|-------------|
| `gaming` | All gaming tasks |
| `network` | Network connectivity wait (before packages) |
| `packages` | Package installation only |
| `config` | game.conf and game script deployment |
| `verify` | Verification tasks |

## License

MIT-0

## Author

dvaliente
