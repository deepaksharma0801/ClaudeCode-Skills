---
name: terraform-security-review
description: Reviews Terraform plans and modules for public exposure, missing encryption, open security groups, secrets in state, and unsafe destroys, with fixes and scanner rules. Use when reviewing IaC changes.
---

# Detailed Instructions

Terraform turns a one-line change into real infrastructure, so one line can make a bucket public or open
a database to the internet. Review the **plan**, not just the diff, because modules and defaults hide
what will actually change. Check exposure first (who can reach it), then data protection (encryption,
backups, deletion protection), then secrets and state. Back the review with a scanner in CI so the same
mistakes don't come back.

## When to Use

- Reviewing a Terraform/OpenTofu PR or `terraform plan` output
- "Is this module secure?", "review our IaC", "why did Checkov fail?"
- Before applying changes to networking, storage, databases, or IAM
- Setting up IaC scanning in CI

**Don't use when:** the change is mainly IAM policy documents (use `iam-policy-review`), or
Kubernetes manifests and Helm charts (use `kubernetes-manifest-review`).

## Overview

Common Terraform security issues:
- S3 buckets or storage accounts without public access blocks.
- Security groups with `0.0.0.0/0` on SSH, RDP, or database ports.
- Databases with `publicly_accessible = true`.
- Unencrypted volumes, snapshots, and queues.
- Secrets as variable defaults or in `.tfvars` committed to git.
- State files with plaintext secrets in an unencrypted, widely readable bucket.
- Plans that quietly destroy and recreate a stateful resource.

## Workflow Rules

1. **Read the plan**: `terraform plan -out=tfplan && terraform show -json tfplan`. Note every
   create, update, **replace** (`-/+`), and destroy. A replace on a database, volume, or bucket is a
   data-loss risk; stop and confirm.
2. **Network exposure**: security group or firewall rules with `0.0.0.0/0` or `::/0` (only 80/443 on
   load balancers should be open), `publicly_accessible` databases, public IPs on instances that don't
   need them, and load balancers marked internet-facing.
3. **Storage exposure**: S3 `aws_s3_bucket_public_access_block` with all four settings true, no public
   ACLs or `Principal: "*"` policies, CloudFront with origin access control instead of public buckets.
   Same idea for GCS (`uniform_bucket_level_access`, no `allUsers`) and Azure (`allow_blob_public_access = false`).
4. **Encryption**: at rest for volumes, databases, snapshots, buckets, queues, and logs (KMS keys
   with rotation for sensitive data); TLS-only policies on buckets; TLS listeners on load balancers.
5. **Data protection**: `deletion_protection`, backups and retention, `prevent_destroy` lifecycle on
   critical resources, versioning on important buckets.
6. **Secrets**: no secrets in code, variable defaults, or committed `.tfvars`. Mark variables
   `sensitive = true`, read secrets from a secret manager at runtime, and generate passwords with
   managed rotation (e.g. `manage_master_user_password` for RDS).
7. **State**: remote backend with encryption, locking, versioning, and access limited to CI and a few
   admins. State contains secrets even when variables are marked sensitive.
8. **Logging**: CloudTrail/audit logs, VPC flow logs, and access logs for buckets and load balancers
   where required.
9. **Scan in CI**: Checkov, tfsec/Trivy, or KICS on every PR, with justified, dated suppressions
   inline. Pin provider and module versions.

## Checklist

```text
- [ ] Plan read; replaces/destroys of stateful resources confirmed
- [ ] No 0.0.0.0/0 on admin or DB ports; no public DBs
- [ ] Buckets: public access blocked; no wildcard principals
- [ ] Encryption at rest and in transit
- [ ] Deletion protection, backups, versioning, prevent_destroy
- [ ] No secrets in code/tfvars; sensitive variables; managed secrets
- [ ] State: encrypted, locked, versioned, restricted
- [ ] Audit/flow/access logging; scanner in CI; versions pinned
```

## Red Flags

- `cidr_blocks = ["0.0.0.0/0"]` with `from_port = 22`.
- `publicly_accessible = true` on `aws_db_instance`.
- `variable "db_password" { default = "..." }`.
- `-/+ resource "aws_db_instance"` in the plan for a "rename".
- `# checkov:skip` with no reason.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "It's just for testing." | Test environments get scanned and breached too, and often hold copies of real data. |
| "The diff looks small." | Defaults and module changes show up only in the plan. |
| "We marked the variable sensitive." | That hides it in output; it's still plaintext in state. |
| "We'll lock it down later." | Public resources are found by scanners within minutes. |

## Anti-Patterns (What NOT to do)

* **Reviewing the diff only:** missing replacements and module defaults.
* **World-open admin ports:** SSH/RDP/DB exposed to the internet.
* **Secrets in variables or tfvars:** leaked through git and state.
* **Unprotected state:** a readable bucket full of credentials.
* **Blanket scanner suppressions:** the tool runs but checks nothing.

## Examples

### Example 1: database module PR

**User:** "Review this Terraform for our new Postgres."

```hcl
resource "aws_db_instance" "main" {
  identifier          = "app-db"
  engine              = "postgres"
  instance_class      = "db.t4g.large"
  username            = "app"
  password            = var.db_password
  publicly_accessible = true
  skip_final_snapshot = true
  vpc_security_group_ids = [aws_security_group.db.id]
}
resource "aws_security_group_rule" "db_in" {
  type              = "ingress"
  from_port         = 5432
  to_port           = 5432
  protocol          = "tcp"
  cidr_blocks       = ["0.0.0.0/0"]
  security_group_id = aws_security_group.db.id
}
variable "db_password" { default = "ChangeMe123!" }
```

**Expected output:**

```text
CRITICAL  Database reachable from the internet: publicly_accessible = true and 5432 open to 0.0.0.0/0.
          → publicly_accessible = false; ingress only from the app security group
            (source_security_group_id = aws_security_group.app.id).
HIGH      Password as a variable default, committed and stored in state.
          → manage_master_user_password = true (Secrets Manager, rotated); remove var.db_password.
HIGH      No encryption at rest specified → storage_encrypted = true, kms_key_id = aws_kms_key.db.arn.
MEDIUM    No backups or deletion safety → backup_retention_period = 7, deletion_protection = true,
          skip_final_snapshot = false, lifecycle { prevent_destroy = true }.
LOW       Add iam_database_authentication_enabled and enforce TLS (rds.force_ssl = 1 parameter group).
CI: add Checkov or Trivy; this file fails their RDS public-access, encryption, and backup checks.
```

### Example 2: surprising plan

**User:** "I renamed the bucket resource in Terraform and the plan shows `-/+` for it. Fine to apply?"

**Expected output:**

```text
No. -/+ means destroy and recreate; a bucket destroy loses its contents (or fails if not empty,
then recreates with a new name). For a rename in code, use a moved block:
  moved {
    from = aws_s3_bucket.assets
    to   = aws_s3_bucket.static_assets
  }
Re-plan; it should show no changes. Add lifecycle { prevent_destroy = true } on stateful buckets.
```

## Quick Reference

| Area | Rule |
|---|---|
| Plan | Read it; stop on replace/destroy of stateful resources |
| Network | No 0.0.0.0/0 on admin/DB ports; private DBs |
| Storage | Public access blocked; no `*` principals |
| Data | Encryption, backups, deletion protection, versioning |
| Secrets/State | No secrets in code; managed secrets; locked, encrypted state |
| CI | Scanner on every PR; justified suppressions; pinned versions |
