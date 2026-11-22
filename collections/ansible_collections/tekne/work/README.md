# tekne.work

Kubernetes node preparation and service-platform roles. This collection does not depend on tekne.personal. The personal server playbook imports these roles for THEMIS.

Depends on `tekne.common`, `community.docker`, and `community.general`.

## Roles

- `k8s` — Kubernetes node preparation: containerd, runc, CNI, kubeadm, Calico
- `consul` — Consul service discovery with TLS and ACL bootstrap
- `jenkins` — Jenkins CI/CD container
- `haproxy` — HAProxy load balancer with TLS (Certbot/Cloudflare or PEM)
- `vault` — HashiCorp Vault TLS server with persistent storage and opt-in initialization
