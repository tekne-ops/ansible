# OneDrive Role

Installs and configures the abraunegg OneDrive client for `onedrive_owner`. Only runs on hosts in `onedrive_hosts`.

## What It Does

1. **Decides** whether this host installs OneDrive based on `onedrive_hosts` membership
2. **Installs OneDrive and notification support** (`onedrive-abraunegg`, `libnotify`)
3. **Creates the owner's config directory** (`~/.config/onedrive`)
4. **Creates sync directory** (`/srv/OneDrive`) owned by `dvaliente`
5. **Copies config file and `sync_list`** to dvaliente's config directory. GUI notifications and per-file action notifications are enabled; one remote change is enough to notify.
6. **Verifies installation** and configuration, including that the executable is linked to `libnotify` (the package was built with GUI support)

ASTER and YUGEN set `onedrive_hosts: []` so this role skips installation and configuration on those hosts.

## Requirements

- `community.general` collection (for `pacman` module)
- `ansible.posix` collection (for `acl` module)
- `onedrive_owner` must already exist.

```bash
ansible-galaxy collection install community.general ansible.posix
```

## Role Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `onedrive_hosts` | `[]` | Hosts that install and configure OneDrive; empty skips all tasks |
| `onedrive_package` | `onedrive-abraunegg` | OneDrive package to install |
| `onedrive_owner` | `dvaliente` | Owner of the sync directory |
| `onedrive_group` | `users` | Group of the sync directory |
| `onedrive_sync_dir` | `/srv/OneDrive` | Sync directory |
| `onedrive_config_dir` | `.config/onedrive` | Config directory in home |
| `onedrive_notification_packages` | `libnotify` | Packages required by the client's compiled GUI notification support |

## Files Deployed

| Source | Destination | Mode |
|--------|-------------|------|
| `templates/onedrive.j2` | `~/.config/onedrive/config` | 0600 |
| `files/sync_list` | `~/.config/onedrive/sync_list` | 0600 |

## Directories Created

- `/home/dvaliente/.config/onedrive/` (mode 0700)
- `/srv/OneDrive/` (owner `dvaliente`, mode 0700, user ACL `rwx`)

## Dependencies

- Run `tekne.common.user` first when it creates `onedrive_owner`.

## Example Playbook

```yaml
- hosts: workstations
  roles:
    - tekne.common.user
    - tekne.personal.onedrive
```

## Tags

| Tag | Description |
|-----|-------------|
| `onedrive` | All OneDrive tasks |
| `packages` | Package installation only |
| `directories` | /var/log/onedrive and per-user dirs |
| `config` | Config file and directory creation |
| `verify` | Verification tasks |

## Post-Installation

After running the role, each user needs to authenticate:

```bash
onedrive --synchronize --single-directory
```

The bootstrap role starts monitor mode from XFCE only after
`org.freedesktop.Notifications` responds on the user D-Bus. Starting the
monitor from a lingering user manager at boot causes the client to detect no
GUI notification service and continue without desktop notifications.

## License

MIT-0

## Author

dvaliente
