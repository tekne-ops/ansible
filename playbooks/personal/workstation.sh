#!/bin/bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"

HOST="$(tr '[:lower:]' '[:upper:]' </etc/hostname | tr -d '[:space:]')"
PROFILE="${ROOT}/install/profiles/hosts.json"

if ! jq -e --arg host "$HOST" '.hosts[$host].maintenance_playbook' "$PROFILE" >/dev/null; then
    echo "workstation.sh: ${HOST} has no maintenance_playbook in install/profiles/hosts.json" >&2
    exit 1
fi

playbook="$(jq -er --arg host "$HOST" '.hosts[$host].maintenance_playbook' "$PROFILE")"
inventory="$(jq -er --arg host "$HOST" '.hosts[$host].maintenance_inventory' "$PROFILE")"
tags="$(jq -er --arg host "$HOST" '.hosts[$host].maintenance_tags | join(",")' "$PROFILE")"

# If the caller already passed --tags / --tags=..., do not inject the host
# maintenance tag list. Multiple --tags flags are OR'd by ansible-playbook,
# so injecting maintenance tags would run every default role alongside the
# requested ones (for example --tags ssh_config would also run os).
user_supplied_tags=0
for arg in "$@"; do
    case "$arg" in
        --tags | --tags=*)
            user_supplied_tags=1
            break
            ;;
    esac
done

args=()
if [[ "$user_supplied_tags" -eq 0 ]]; then
    args+=(--tags "$tags")
fi

# dvaliente sudoers requires a password. The playbook used to be started
# through sudo, so become never had to ask. Ask here when the login is not root
# and the caller did not already request a become prompt.
if [[ "$(id -u)" -ne 0 ]]; then
    has_become_prompt=0
    for arg in "$@"; do
        case "$arg" in
            --ask-become-pass | -K)
                has_become_prompt=1
                break
                ;;
        esac
    done
    if [[ "$has_become_prompt" -eq 0 ]]; then
        args+=(--ask-become-pass)
    fi
fi

if [[ $# -eq 0 ]]; then
    args+=(--ask-vault-pass)
else
    args+=("$@")
fi

exec ansible-playbook "$playbook" \
    -i "$inventory" \
    "${args[@]}"
