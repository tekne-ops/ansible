# XFCE4 Role

Installs XFCE4 desktop environment and related packages for Arch Linux. Optionally installs and configures LightDM (including slick greeter) on a specific hostname.

## What It Does

1. **Resolves hostname** from `hostname`, `cached_hostname`, or gathered Ansible facts. The personal playbooks separately read `/etc/hostname` during pre-tasks.
2. **Installs XFCE4** package groups and packages on all hosts (desktop, themes, portals, Xorg, bluetooth, first-boot apps).
3. **Enables Bluetooth** on all hosts (bluez is in xfce4_packages).
4. **On hosts in `xfce4_lightdm_hosts` (ASTER, YUGEN):** installs LightDM and slick-greeter, enables LightDM, deploys `/etc/lightdm/lightdm.conf.d/50-xfce.conf` with the greeter and Xfce session, clones tekne-ops/backgrounds for slick-greeter, and removes unused greeters.
5. **User configuration** – creates per-user directories, copies portal config and the `minimal-grey2` window theme, writes xfwm4 vertical sync (`vblank_mode=glx`, compositing and fullscreen unredirect on), sets XFCE session/sound/display defaults, and removes saved sessions. ASTER also receives an ACPI media-key handler for `xfce4_acpi_user`.
6. **Removes** the COSMIC desktop portal and restores the package-owned GNOME Keyring portal definition if overwritten.
7. **Verifies** package and service state.

## Requirements

- `community.general` collection (for `pacman` module)
- LightDM selection uses the resolved hostname; no extra role is required

```bash
ansible-galaxy collection install community.general
```

## Role Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `xfce4_packages` | See defaults | XFCE4 packages to install on all hosts |
| `xfce4_lightdm_packages` | See defaults | LightDM packages for specific hosts |
| `xfce4_lightdm_hosts` | `[]` | Hostnames that receive LightDM |
| `xfce4_lightdm_service` | `lightdm` | LightDM service name |
| `xfce4_acpi_hosts` | `[]` | Hostnames that receive ACPI media-key handler (ASTER) |
| `xfce4_acpi_user` | `dvaliente` | User that receives ACPI media-key events |

### XFCE4 Packages (all hosts)

- xfce4, xfce4-goodies
- gnome-keyring, seahorse
- xdg-desktop-portal, xdg-desktop-portal-gtk, xdg-desktop-portal-xapp, libportal
- bibata-cursor-theme-bin, flat-remix, kora-icon-theme
- xorg-server, xdotool, playerctl, xfce4-panel-profiles
- file-roller, gvfs, gvfs-afc, sound-theme-smooth
- bluez, bluez-utils, blueman, virt-manager, pavucontrol
- vlc, vlc-plugins-base, vlc-plugins-all, vlc-plugin-upnp

### LightDM Packages (ASTER, YUGEN)

- lightdm, lightdm-slick-greeter
- light-locker and the GTK and WebKit greeters are removed

The role preserves unrelated package configuration while moving the managed `greeter-session` and `user-session` entries into `/etc/lightdm/lightdm.conf.d/50-xfce.conf`. It removes those two settings from the base `lightdm.conf`.

## Dependencies

None. LightDM is installed when the resolved hostname is in `xfce4_lightdm_hosts` (case-insensitive).

## Example Playbook

```yaml
- hosts: workstations
  roles:
    - tekne.personal.xfce4
```

## Tags

| Tag | Description |
|-----|-------------|
| `xfce4` | All XFCE4 tasks |
| `packages` | Package installation only |
| `lightdm` | LightDM packages, service, and drop-in configuration |
| `config` | LightDM config file and user/portal config |
| `service` | Service management |
| `verify` | Verification tasks |
| `backgrounds` | Background repository clone and sync |
| `slick-greeter` | Slick greeter configuration |
| `acpi` | ACPI media-key handler |
| `portals` | Portal configuration |

## Host-Specific Behavior

| Hostname | XFCE4 Packages | LightDM Packages | LightDM Service | ACPI Handler |
|----------|----------------|------------------|-----------------|--------------|
| ASTER, YUGEN | Installed | Installed | Enabled; runtime state unchanged | ASTER only |
| Others | Installed | Skipped | Skipped | Skipped |

## License

MIT-0

## Author

dvaliente
