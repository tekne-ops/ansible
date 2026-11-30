# GPU Role

Installs GPU drivers and configures power management based on hostname. YUGEN gets discrete NVIDIA drivers with performance tuning. ASTER gets hybrid Intel plus NVIDIA, including PRIME. Every unmatched hostname falls back to Intel/Mesa; current profiles include THEMIS and KVM.

## What It Does

1. **Detects GPU type** from the hostname lists (`nvidia`, `hybrid`, or `intel`)
2. **Installs the matching drivers**
3. **On discrete NVIDIA hosts** (YUGEN): writes `/etc/modprobe.d/nvidia.conf` with `NVreg_UsePageAttributeTable=1` and `NVreg_PreserveVideoMemoryAllocations=1` (when suspend units exist); enables nvidia-persistenced, nvidia-suspend, nvidia-hibernate, and nvidia-resume units
4. **Verifies installation** of those packages

## Requirements

- `community.general` collection (for `pacman` module)
- GPU host check uses `ansible_hostname` (from gathered facts); no extra role required

```bash
ansible-galaxy collection install community.general
```

## Role Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `gpu_nvidia_hostnames` | `[]` | Discrete NVIDIA hosts (YUGEN) |
| `gpu_hybrid_hostnames` | `[]` | Hybrid Intel iGPU plus NVIDIA dGPU hosts (ASTER) |
| `gpu_intel_hostnames` | `[]` | Informational host list; unmatched hosts use Intel/Mesa regardless of membership |
| `gpu_install_chroot_phase` | `install_chroot_phase` | Skip network checks and leave NVIDIA services stopped in the install chroot |
| `gpu_nvidia_packages` | See defaults | NVIDIA packages for YUGEN and ASTER |
| `gpu_hybrid_extra_packages` | `nvidia-prime` | Extra packages for hybrid hosts |
| `gpu_intel_packages` | See defaults | Intel/Mesa packages for Intel and hybrid hosts |

### NVIDIA Packages (YUGEN and ASTER)

- lib32-opencl-nvidia-tkg, lib32-vulkan-icd-loader, lib32-nvidia-utils-tkg
- nvidia-open-dkms-tkg, nvidia-settings-tkg, opencl-nvidia-tkg
- vulkan-icd-loader, nvidia-utils-tkg, libva-nvidia-driver

Discrete NVIDIA hosts also get `/etc/modprobe.d/nvidia.conf` (`NVreg_UsePageAttributeTable=1`, and `NVreg_PreserveVideoMemoryAllocations=1` when the suspend units exist), `nvidia-persistenced`, and the NVIDIA suspend units.

### Intel/Mesa Packages (fallback hosts and ASTER)

- mesa, lib32-mesa, vulkan-intel, lib32-vulkan-intel, intel-media-driver

## Dependencies

None. The role selects hybrid first, then discrete NVIDIA, and otherwise falls back to Intel/Mesa.

## Example Playbook

```yaml
- hosts: workstations
  roles:
    - tekne.personal.gpu
```

## Tags

| Tag | Description |
|-----|-------------|
| `gpu` | All GPU tasks |
| `config` | Configuration/detection |
| `nvidia` | NVIDIA specific tasks |
| `intel` | Intel/Mesa specific tasks |
| `packages` | Package installation |
| `verify` | Verification tasks |

## Host-Specific Behavior

| Hostname | GPU Type | Packages Installed |
|----------|----------|-------------------|
| YUGEN | NVIDIA | NVIDIA/TKG packages + modprobe tuning + persistenced |
| ASTER | Hybrid | NVIDIA/TKG, Intel/Mesa, and `nvidia-prime` |
| THEMIS, KVM, and unmatched hosts | Intel/Mesa | Mesa and Vulkan packages |

## License

MIT-0

## Author

dvaliente
