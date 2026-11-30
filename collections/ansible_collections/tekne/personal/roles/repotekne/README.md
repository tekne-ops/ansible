# repotekne

Creates the Tekne package-repo data and AUR cache directories, then starts `fiercebrake/arch:1.1.0` on the `dockers` network at `192.168.75.13`.

`/srv/docker/repotekne` is the published repo. `/mnt/cache/aur-build-tekne` is the build cache. Image, network, and volume comparisons are strict. The role waits until the container accepts an exec.

A version-marked setup then configures the `repo` account and sudoers, links `vi` to Vim, points nginx at the repository directory, clones `tekne-ops/bash`, fixes ownership, and restarts the container. The marker is stored as `/var/local/repo/tekne/.ansible-setup-<repotekne_setup_version>`; increasing the setup version applies a new setup revision.

## Variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `repotekne_container_name` | `repotekne` | Container name |
| `repotekne_container_image` | `fiercebrake/arch:1.1.0` | Image tag |
| `repotekne_docker_network` | `dockers` | Container network |
| `repotekne_docker_ip` | `192.168.75.13` | Address on `dockers` |
| `repotekne_data_dir` | `/srv/docker/repotekne` | Repository data |
| `repotekne_cache_dir` | `/mnt/cache/aur-build-tekne` | AUR build cache |
| `repotekne_setup_version` | See defaults | Version marker controlling one-time container setup |

## Tags

`repotekne`, `config`, `docker`, `setup`
