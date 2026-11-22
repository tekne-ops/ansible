"""Repair SSH identities whose vault YAML folded line breaks into spaces.

A folded or plain multiline YAML scalar joins wrapped lines with a space.
OpenSSH public keys are one line (type, one Base64 blob, optional comment).
A 4096-bit ``ssh-rsa`` body wrapped near column 128 becomes six Base64
chunks and five spaces, which OpenSSH reads as extra fields. PEM private
keys lose their line breaks the same way. This filter joins the public
blob back into one field and restores PEM line breaks.
"""

from __future__ import annotations

import base64
import re
import struct

from ansible.errors import AnsibleFilterError

_B64_TOKEN = re.compile(r'^[A-Za-z0-9+/]+={0,2}$')
_PEM = re.compile(
    r'-----BEGIN ([A-Z0-9 ]+)-----(.*)-----END \1-----',
    re.DOTALL,
)
_KEY_TYPES = ('ssh-', 'ecdsa-', 'sk-')


def _read_string(raw: bytes, offset: int) -> tuple[bytes, int]:
    if offset + 4 > len(raw):
        raise ValueError('truncated ssh string length')
    size = struct.unpack('>I', raw[offset:offset + 4])[0]
    offset += 4
    end = offset + size
    if end > len(raw):
        raise ValueError('truncated ssh string')
    return raw[offset:end], end


def _public_blob_complete(key_type: str, material: str) -> bool:
    """True when ``material`` is one complete OpenSSH public-key blob."""
    if not _B64_TOKEN.match(material):
        return False
    try:
        raw = base64.b64decode(material, validate=True)
        algorithm, offset = _read_string(raw, 0)
        if algorithm.decode('ascii') != key_type:
            return False
        if key_type == 'ssh-rsa':
            _, offset = _read_string(raw, offset)
            _, offset = _read_string(raw, offset)
        elif key_type == 'ssh-ed25519':
            _, offset = _read_string(raw, offset)
        elif key_type.startswith('ecdsa-sha2-'):
            _, offset = _read_string(raw, offset)
            _, offset = _read_string(raw, offset)
        elif key_type == 'sk-ssh-ed25519@openssh.com':
            _, offset = _read_string(raw, offset)
            _, offset = _read_string(raw, offset)
        elif key_type == 'sk-ecdsa-sha2-nistp256@openssh.com':
            _, offset = _read_string(raw, offset)
            _, offset = _read_string(raw, offset)
            _, offset = _read_string(raw, offset)
        else:
            return False
    except (ValueError, UnicodeDecodeError):
        return False
    return offset == len(raw)


def openssh_public_key(value: str) -> str:
    """Return ``type <one-base64-blob> [comment]``."""
    if not isinstance(value, str):
        raise AnsibleFilterError('SSH public key must be a string.')
    tokens = value.split()
    if len(tokens) < 2 or not tokens[0].startswith(_KEY_TYPES):
        raise AnsibleFilterError('SSH public key must start with its key type and Base64 material.')

    key_type = tokens[0]
    body = ''
    index = 1
    while index < len(tokens) and _B64_TOKEN.match(tokens[index]):
        candidate = body + tokens[index]
        index += 1
        body = candidate
        if _public_blob_complete(key_type, body):
            break
    if not _public_blob_complete(key_type, body):
        raise AnsibleFilterError('SSH public key Base64 is not a complete OpenSSH key after joining split segments.')

    comment = ' '.join(tokens[index:])
    line = f'{key_type} {body}'
    if comment:
        line = f'{line} {comment}'
    return line


def openssh_private_key(value: str) -> str:
    """Return a PEM private key with Base64 wrapped onto its own lines."""
    if not isinstance(value, str):
        raise AnsibleFilterError('SSH private key must be a string.')
    match = _PEM.search(value.strip())
    if match is None:
        raise AnsibleFilterError('SSH private key must be a PEM block.')

    label = match.group(1)
    body = match.group(2)
    lines = [line.strip() for line in body.splitlines() if line.strip()]
    if lines and all(_B64_TOKEN.match(line) for line in lines) and not any(' ' in line for line in lines):
        wrapped = lines
    else:
        compact = re.sub(r'\s+', '', body)
        if not compact or _B64_TOKEN.match(compact) is None:
            raise AnsibleFilterError('SSH private key body is not Base64.')
        width = 64 if label == 'RSA PRIVATE KEY' else 70
        wrapped = [compact[start:start + width] for start in range(0, len(compact), width)]

    return f'-----BEGIN {label}-----\n' + '\n'.join(wrapped) + f'\n-----END {label}-----\n'


def openssh_identity(value: str, kind: str) -> str:
    """Normalize ``id_rsa`` or ``id_rsa.pub`` vault text before it is written."""
    if kind == 'id_rsa.pub':
        return openssh_public_key(value)
    if kind == 'id_rsa':
        return openssh_private_key(value)
    raise AnsibleFilterError(f'Unsupported SSH identity file {kind!r}.')


class FilterModule:
    def filters(self):
        return {'openssh_identity': openssh_identity}
