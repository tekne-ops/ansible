# Gerbera

Creates `/srv/docker/gerbera` and `/srv/media`, then starts the pinned Gerbera image with host networking. `/srv/media` is mounted read-only at `/mnt/content`. The created config directory is not mounted into the container; this role currently configures no separate container config volume.

## Variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `gerbera_container_name` | `gerbera` | Container name |
| `gerbera_container_image` | `gerbera/gerbera@sha256:…` | Pinned image digest |
| `gerbera_config_dir` | `/srv/docker/gerbera` | Config directory |
| `gerbera_media_dir` | `/srv/media` | Media library directory |

The container sets `G_LOG=info`, uses `unless-stopped`, and enforces strict image and volume comparisons.

## Tags

`gerbera`, `config`, `docker`
