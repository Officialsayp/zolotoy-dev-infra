# Web VPS baseline bootstrap — new host only

Status: **reproducible phase-one package/user/directory baseline**, NOT a complete
working-site reconstruction, tested VPS provisioning or provider-specific Terraform.
Created 2026-10-31 after owner-provided Selectel host inspection.

## Evidence and topology

The observed existing VPS runs Ubuntu **26.04.1 LTS** on **x86_64**, with **Nginx** as
its active HTTP(S) server, Certbot for certificate renewal, and Restic for off-site
backups. The required Nginx modules are **njs**, **headers-more**, and **stream**.
Exact observed versions are recorded in
[observed web VPS packages](../../inventory/web-vps-observed-packages.yaml).

The existing Caddy package is **not active** and is deliberately not installed by
this bootstrap. The current VPS has **no Docker**. Go backend Compose, databases
and Kafka are **not deployed here** and are not introduced by this playbook.

## Scope of the Ansible phase-one playbook

The reviewed [web baseline playbook](../../iac/web-baseline.yml) does only:

1. Assert Ubuntu 26.04 x86_64 and require explicit approval outside check mode.
2. Refuse hosts with any existing `current` site pointers (production or staging).
3. Install Ubuntu repository baseline packages: Nginx with njs/headers-more/stream
   modules, Certbot, Restic and operational CLI dependencies.
4. Create separate password-locked, unprivileged `deploy` (Saypix) and
   `zolotoyprod` (frontend) identities with their own primary groups and no
   supplementary groups. The retired staging account `zolotoydeploy` is not
   provisioned. The playbook **does not** authorize SSH keys or grant sudo rights.
5. Create the reviewed production release parents and a root-only
   recovery-directory placeholder.

This is an **idempotent partial bootstrap**, not a full immutable-image rebuild.
Package versions intentionally use `state: present`, not exact historical patch
pins: the 2026-10-31 versions are evidence, while a clean Ubuntu mirror can have
newer security updates. Validate Nginx module compatibility on the new host.

The package task sets `policy_rc_d: 101` to suppress package-triggered
service starts. This does not establish a firewall or prove the absence of
listeners. Keep a new VPS isolated from production DNS and public traffic
with a restrictive provider security group. The package task stops rather
than removing existing packages automatically; if Chrony conflicts with a
preinstalled time-sync service on a particular image, review that conflict
on the disposable host before authorizing a separate package transition. The playbook does not
activate UFW, issue/reuse TLS certificates, write Nginx configuration, install
systemd recovery jobs, reload services, copy credentials, or change the old host.

Both site parents and `releases` directories are now created as empty
placeholders with mode 0755 and their respective deploy identity. A read-only
VPS observation on 2026-12-10 confirmed the matching owner/group/mode of
both directory pairs, separate deploy locks (0600) and active Chrony,
Rsyslog and AppArmor packages. Package names are included in the baseline;
no historical numeric UID/GID is forced and no release lock or current
pointer is copied. Reconcile ownership by identity, not archived numeric IDs,
before enabling deployment workflows. These placeholders are not production releases. The legacy staging
pointer remains a safety guard against applying this playbook on an old live host.

## Controller requirements and safe CI verification

Use a trusted operator machine with Python >=3.12 and the pinned
`ansible-core==2.21.5` from [controller requirements](../../iac/requirements.txt).
A Python virtual environment is recommended. Do not run the playbook on the
current Selectel VPS.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r iac/requirements.txt
.venv/bin/ansible-playbook --syntax-check iac/web-baseline.yml
```

Create a **private, uncommitted inventory**, e.g. at
`/secure/path/recovery.ini` (replace `NEW_HOST_IP` and username yourself):

```ini
[web_recovery]
recovery-node ansible_host=NEW_HOST_IP ansible_user=ubuntu
```

Example **read-only** check against that isolated replacement host:

```bash
.venv/bin/ansible-playbook -i /secure/path/recovery.ini \
  --check iac/web-baseline.yml
```

Check mode is **not** a real installation or recovery test. The `apt` module
may require `python3-apt` on a minimal OS image; resolve prerequisites before
an approved apply. The controller requires a verified SSH host key,
trusted sudo access on the new host, and no `StrictHostKeyChecking=no`.

Only on a **new disposable host**, after reviewing a successful check and
confirming the provider's secure console/rollback path, the operator may
explicitly approve applying the playbook:

```bash
.venv/bin/ansible-playbook -i /secure/path/recovery.ini \
  iac/web-baseline.yml -e web_bootstrap_approved=true
```

The playbook's site-pointer guard rejects the existing Selectel production host.
A user could still bypass safeguards by changing the code; do not treat this as
a universal production protection mechanism.

## Required manual and future IaC stages (not performed)

1. Ensure **out-of-band** independent access to Restic password, S3 credentials,
   DNS/provider control and trusted SSH/deployment keys. No secrets in Git.
2. Restore the *reviewed* recovery set to an isolated path and validate its
   manifest/hash, names, permissions and symlink destinations before carefully
   installing required configuration on the new host.
3. Reinstall/verify the actual Nginx routing wrapper and njs files, all active
   site configurations, Certbot renewal settings and executable reload hook;
   run `nginx -t` and hostname-specific HTTPS smoke tests. Ensure `.dev`
   TLS is ready before any DNS cutover.
4. Restore/rebuild both production website releases and preserve atomic
   `current` semantics. Do not recreate the retired public staging environment;
   follow [the retirement runbook](retire-selectel-staging.md) when reviewing older archives.
5. Restore systemd recovery jobs, timer schedules, off-site Restic credentials
   and monitoring. Recheck off-host snapshot access **from the new host**.
6. Test real CI/CD to the replacement host, rollback and authorized DNS
   cutover. Until this is rehearsed, **zero downtime and full IaC are unproven**.

For a separately approved, pre-cutover Nginx config installation and rollback,
see [reviewed Nginx restore](nginx-reviewed-restore.md). It does not
restore TLS keys or manage systemd. Verify the relevant backup metadata with
[offline Certbot/systemd review](certbot-systemd-recovery.md) before any
separately authorized activation.

Reference: [portable VPS disaster recovery](portable-vps-migration.md) and
[observed backup/recovery evidence](../backups.md).

## Disposable package/bootstrap test — F2 preparation

The existing Ubuntu 26.04 CI container additionally runs the reviewed
playbook against a local, ephemeral inventory with no production credentials,
network target or live-site mount. The fixture checks the authorization
rejection, both locked identities and directory owners/modes, a second
idempotent check-mode run, and rejection of a dangling current pointer.
Package installation runs only inside that disposable container. This is a
partial package/user/directory test, not a restored VM, systemd/AppArmor
runtime test, actual archive recovery, HTTPS or DNS cutover rehearsal.
Do not apply on the original VPS or relax the clean-host guards to pass CI.
