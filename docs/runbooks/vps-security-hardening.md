# VPS security hardening — C1 observation and acceptance

**Observed and implemented 2026-12-10 on the existing Selectel VPS.** This is
operational evidence, not a new-host restore procedure. Do not copy production
keys, private recovery identifiers, temporary sudo rules or raw authentication
logs into Git.

## Observed controls

- Ubuntu 26.04.1 LTS, running kernel 7.0.0-48-generic; Nginx and SSH
  active. Public-address TCP listeners limited to 22, 80 and 443 on IPv4 and
  IPv6; other observed listeners were loopback. Effective UFW/nftables rules
  showed INPUT and FORWARD DROP, OUTPUT ACCEPT, the three intended TCP
  allowances and standard stateful/ICMP/DHCP/multicast rules for both families.
  Provider-side firewall and independent IPv6 reachability were not verified.
- SSH syntax and sudoers syntax passed. Password and keyboard-interactive
  SSH authentication disabled; at the initial audit root key login remained allowed
  (PermitRootLogin prohibit-password). See the subsequent hardening below. Deployment and audit accounts have locked
  passwords and no permanent sudo. Home, .ssh and authorized_keys ownership
  and modes were checked; the active deployment and Gateway keys are distinct.
  Admin keys overlap across root/maxim and one also appears under deploy.
  Unobserved keys were not deleted or rotated; owner identity review remains.
- The owner independently logged in as maxim and authenticated sudo to root.
  Direct root access was retained until emergency Selectel console access and
  a fresh alternative administrative session were confirmed.
- The owner's seven-day journal window showed 104 accepted public-key events,
  zero accepted password events, and approximately 4,709 Invalid user events
  from 381 source addresses. Counts are log events, not unique attacks;
  there is no evidence here of a successful unauthorized login. Configured
  OpenSSH PerSourcePenalties min=15s/max=600s and MaxStartups=10:30:100
  already limit some unauthenticated traffic; actual penalty effectiveness was
  not measured. No additional Fail2ban service or SSH-port/IP changes were made.

## Implemented changes

1. Appended one Match User block to the active SSH configuration for deploy,
   zolotoyprod and gateway-audit: DisableForwarding yes, PermitTTY no,
   X11Forwarding no. Retained shell command execution, SCP/SFTP, existing
   key authentication and all admin settings. Verified 15 user/address
   contexts before and after each transactional change, exact config backup,
   sshd -t, graceful reload, and fresh Gateway connections. Both website
   deploy clients already disable forwarding and request no terminal; actual
   CI/CD compatibility with the new live SSH restrictions must be confirmed
   at the next normal deployments, not by manufacturing a production release.
   The Gateway restriction used an independent timed rollback, cancelled only
   after fresh unprivileged and sudo connections succeeded.
2. Installed only the four reviewed Ubuntu AppArmor packages at
   5.0.2-0ubuntu1~26.04.1. The stock package's two user-namespace sysctl
   defaults (kernel.apparmor_restrict_unprivileged_userns and
   kernel.apparmor_restrict_unprivileged_unconfined) are both 1 at runtime.
   AppArmor is enabled and active; 178 profiles loaded, 102 enforcing, two
   complain at acceptance. No new DENIED events in the brief acceptance window.
   Independent rollback protected activation; new SSH sessions, sudo,
   Nginx/SSH/Chrony/Rsyslog and website smoke passed before cancellation.
   Existing Nginx, SSH, Chrony and Rsyslog main processes were still unconfined
   when inspected. Chrony and Rsyslog enforce profiles are loaded; no claim of
   actual confinement until future controlled service start and verification.
   No custom Nginx or SSH profile was created, and no production services
   were restarted just to attach profiles.
3. Upgraded tar only, from 1.35+dfsg-4ubuntu0.4 to
   1.35+dfsg-4ubuntu0.5 from Ubuntu resolute-security. Exact package plan,
   previous signed-repository package availability, isolated archive
   creation/extraction before/after, and clean dpkg audit verified. Four
   available normal APT-family updates were not applied. Existing fallback
   kernels 7.0.0-44 and 7.0.0-38 were retained; no autoremove.
4. Removed the temporary Gateway sudoers entry and its persistent expiry
   service/timer before backup. A new Gateway connection afterward showed
   unprivileged UID, sudo denied, and timer absent. Both sites retained their
   release pointers and five representative public HTTPS requests returned
   200 with verified TLS; no failed systemd units. These public probes
   originated from the VPS, not an independent regional monitor.

## Recovery and residual scope

Existing root-only backup/prune scripts had mode 0750. The regular offsite
backup and integrity check both completed successfully at approximately
05:57 UTC, after privilege revocation. Independently verified fresh archive
length and SHA-256, archived SSH configuration and three Nginx files against
live bytes, four active certificate renewal lineages, both production trees,
and new AppArmor/tar package versions. The temporary privilege and rollback
units and retired staging tree were absent. Queried the exact new remote
Restic snapshot and confirmed all four Recovery Set files were present.
Existing verified local retention remains 14 sets; no manual remote prune.

The 05:57 UTC Recovery Set initially lacked /etc/apparmor.d and /etc/sysctl.d.
This gap was closed in the subsequent maintenance window: the 06:35 UTC
Recovery Set includes /etc/apparmor, /etc/apparmor.d and /etc/sysctl.d,
with all 345 regular files verified against live bytes and metadata. See
[expanded backup evidence](../backups.md). Neither a full clean-host recovery nor
actual certificate renewal was tested here. Certbot and offsite timers
remain active; the recent Certbot invocation succeeded without proving
certificate issuance. Unattended security origins remain configured.
Journal retention is persistent, SystemMaxUse=200M, SystemKeepFree=1G,
MaxRetentionSec=30day; logrotate dry run reported no errors. No OOM
events in the observed seven-day window; no swap changes.

Outstanding operator gates at the initial checkpoint included Selectel console/
provider firewall confirmation, owner identification of unused/overlapping
admin keys, direct root key login decision and the next ordinary deployments.
The console and alternative access gates have since been verified. Do not broaden privilege permanently or add a
standing bypass. C1 server-side work is accepted with these explicit
residual checks; it is not a claim of exhaustive system security.

C2 was subsequently installed and accepted; see the
[default-reject runbook and live evidence](nginx-default-reject.md).

## Subsequent C1.4–C1.7 evidence — 2026-12-10

After independent emergency-console and maxim + sudo verification, a staged
SSH transaction disabled X11/agent forwarding, set LoginGraceTime 30 and
MaxAuthTries 4, then separately disabled direct root SSH login. Both steps
used exact backups and timed rollback. New maxim and unprivileged Gateway
connections succeeded, rollback timers were cancelled, effective policy
for all five accounts matched, and a fresh Recovery Set and Restic check
passed. No accepted root SSH login was observed in the subsequent sampled
window. Existing deploy shell/SCP/SFTP behavior was preserved by configuration;
later ordinary production deployments for both sites passed, confirming CI
compatibility with the restricted SSH identities. Owner key identification,
provider firewall and independent account recovery remain separate checks.

The already installed stock Chrony and Rsyslog AppArmor profiles now apply
to the running processes following individually controlled service restarts.
Clock sync and actual journal/syslog delivery were verified; no new denials
for either daemon during acceptance. No custom Nginx/SSH profile or new
Fail2ban service was introduced. No swap or firewall changes were justified.
See [recovery health](recovery-health.md) for the independent backup monitor.
