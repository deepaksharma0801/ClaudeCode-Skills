# Pod Security Standards: what each level enforces

Kubernetes' built-in Pod Security Admission enforces three levels per namespace: **privileged**
(no checks), **baseline** (blocks known escalations), and **restricted** (hardened). Use this to
say which level a workload meets, and which findings the admission controller would block versus
which ones only review catches.

## Turning it on

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: payments
  labels:
    pod-security.kubernetes.io/enforce: restricted
    pod-security.kubernetes.io/enforce-version: latest
    pod-security.kubernetes.io/warn: restricted
    pod-security.kubernetes.io/audit: restricted
```

Roll out with `warn` and `audit` first. `kubectl label --dry-run=server --overwrite ns payments
pod-security.kubernetes.io/enforce=restricted` lists the pods that would be rejected without
changing anything.

## Baseline (blocks)

| Field | Baseline rule |
|---|---|
| `hostNetwork`, `hostPID`, `hostIPC` | Must be unset or `false` |
| `securityContext.privileged` | Must be unset or `false` |
| `capabilities.add` | Only the default set (`AUDIT_WRITE`, `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `FSETID`, `KILL`, `MKNOD`, `NET_BIND_SERVICE`, `SETFCAP`, `SETGID`, `SETPCAP`, `SETUID`, `SYS_CHROOT`). No `SYS_ADMIN`, `NET_ADMIN`, or `NET_RAW` |
| `volumes[*].hostPath` | Forbidden |
| `ports[*].hostPort` | Unset or `0` |
| `seccompProfile.type` | Must not be `Unconfined` |
| AppArmor | Unset, `RuntimeDefault`, or `Localhost` |
| SELinux `type` | Unset, `container_t`, `container_init_t`, or `container_kvm_t`; no custom `user`/`role` |
| `procMount` | `Default` only |
| `sysctls` | Only the safe set (e.g. `net.ipv4.ip_local_port_range`, `net.ipv4.ping_group_range`) |
| Windows `hostProcess` | Forbidden |

## Restricted (baseline plus)

| Field | Restricted rule |
|---|---|
| Volume types | Only `configMap`, `csi`, `downwardAPI`, `emptyDir`, `ephemeral`, `persistentVolumeClaim`, `projected`, `secret` |
| `allowPrivilegeEscalation` | Must be `false` |
| `runAsNonRoot` | Must be `true` (pod or every container) |
| `runAsUser` | Must not be `0` |
| `seccompProfile.type` | Must be set to `RuntimeDefault` or `Localhost` |
| `capabilities` | `drop: ["ALL"]`; `add` may contain only `NET_BIND_SERVICE` |

A container that passes restricted:

```yaml
securityContext:
  runAsNonRoot: true
  runAsUser: 10001
  allowPrivilegeEscalation: false
  readOnlyRootFilesystem: true      # not required by restricted; still recommended
  capabilities:
    drop: ["ALL"]
  seccompProfile:
    type: RuntimeDefault
```

## What Pod Security does NOT check

Don't report a namespace labeled `restricted` as hardened. These findings from the skill's
checklist need review, a policy engine (Kyverno, OPA Gatekeeper, `ValidatingAdmissionPolicy`),
or other settings:

| Gap | Where it's handled |
|---|---|
| `readOnlyRootFilesystem` | Review or policy engine |
| Service account token auto-mount, RBAC breadth | RBAC review; `automountServiceAccountToken: false` |
| `:latest` or unpinned images, untrusted registries | Policy engine; image signing (Sigstore policy-controller) |
| Resource requests and limits | `LimitRange` and `ResourceQuota` per namespace |
| NetworkPolicy presence | Review; default-deny policy per namespace (needs a CNI that enforces it) |
| Secrets in `env.value` or ConfigMaps | Review; secret scanning |
| Probes, replicas, PodDisruptionBudget | Review (reliability, not security admission) |

## Severity guide

| Workload state | Severity |
|---|---|
| Fails **baseline** (privileged, host namespaces, `hostPath`, added `SYS_ADMIN`) | Critical: container escape to the node is one step away |
| Passes baseline, fails **restricted** (root user, privilege escalation allowed, no seccomp) | High for internet-facing workloads, Medium for internal ones |
| Passes restricted, has gaps from the table above | Judge each on its own (RBAC and secrets usually High) |
