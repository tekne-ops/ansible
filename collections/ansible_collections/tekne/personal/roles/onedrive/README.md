# OneDrive Role

Installs and configures the abraunegg OneDrive client for `onedrive_owner`. Only runs on hosts in `onedrive_hosts`.

## What It Does

1. **Decides** whether this host installs OneDrive based on `onedrive_hosts` membership
2. **Installs OneDrive and notification support** (`onedrive-abraunegg`, `libnotify`)
3. **Creates the owner's config directory** (`~/.config/onedrive`)
4. **Creates sync directory** (`/srv/OneDrive`) owned by `dvaliente`
5. **Copies config file and `sync_list`** to dvaliente's config directory. GUI notifications and per-file action notifications are enabled; one remote change is enough to notify.
6. **Verifies installation** and configuration, including that the executable is linked to `libnotify` (the package was built with GUI support)

All current personal host profiles leave `onedrive_hosts` empty, so ASTER, YUGEN, and KVM skip installation and configuration. Enabling OneDrive requires adding the hostname to that list and including `onedrive` in the host's maintenance tags.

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
| `onedrive_home` | `/home/{{ onedrive_owner }}` | Owner home used for configuration paths |
| `onedrive_notification_packages` | `libnotify` | Packages required by the client's compiled GUI notification support |

## Files Deployed

| Source | Destination | Mode |
|--------|-------------|------|
| `templates/onedrive.j2` | `~/.config/onedrive/config` | 0600 |
| `files/sync_list` | `~/.config/onedrive/sync_list` | 0600 |

## Directories Created

- `/home/dvaliente/.config/onedrive/` (mode 0700)
- `/home/dvaliente/.config/onedrive/logs/`
- `/srv/OneDrive/` (owner `dvaliente`, mode 0700, user ACL `rwx`)

The rendered client template currently writes `sync_dir = "/srv/OneDrive"` directly, so overriding `onedrive_sync_dir` changes the directory creation task but does not change the client's configured sync directory.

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
| `directories` | `~/.config/onedrive/logs` and per-user config/sync directories |
| `config` | Config file and directory creation |
| `verify` | Verification tasks |

## Post-Installation

After enabling OneDrive for a host, authenticate through the repository's dedicated workflow:

```bash
./playbooks/personal/onedrive-auth.sh
```

That play enables interactive first sync, exposes the Microsoft device-login URL and code, and performs the required `--resync --resync-auth` flow. Ordinary maintenance runs do not pause for authentication.

The bootstrap role starts monitor mode from XFCE only after
`org.freedesktop.Notifications` responds on the user D-Bus. Starting the
monitor from a lingering user manager at boot causes the client to detect no
GUI notification service and continue without desktop notifications.

## License

MIT-0

## Author

dvaliente
