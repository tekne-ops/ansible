#!/bin/bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"

HOST="$(tr '[:lower:]' '[:upper:]' </etc/hostname | tr -d '[:space:]')"
if [[ "$HOST" != THEMIS ]]; then
    echo "vault.sh: this playbook is for THEMIS (current host: ${HOST})" >&2
    exit 1
fi

args=(--tags vault,nftables --ask-vault-pass)
# dvaliente sudoers requires a password, so become must prompt here.
if [[ "$(id -u)" -ne 0 ]]; then
    args+=(--ask-become-pass)
fi

exec ansible-playbook playbooks/personal/server.yml \
    -i inventories/personal/hosts.yml \
    "${args[@]}" \
    "$@"
