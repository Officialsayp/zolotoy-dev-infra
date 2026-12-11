# E4 account recovery and D2 deletion-resistance review

Observed 2026-12-10. This is a read-only account audit and proposed recovery
design, not authorization to create a bucket, rotate credentials, apply IAM
rules, or delete objects. Never store credentials, backup codes, private keys,
recovery phrases, MFA QR codes or raw S3 configuration in this repository.

**2026-12-11 update:** The owner excluded further account-password, MFA and
account-recovery reviews; these are not verified. Independent Mac retrieval
of the exact Dec 10 post-gzip Recovery Set and local ARM64/x86_64 rehearsal
passed in the agreed scope. See [accepted recovery evidence](independent-recovery-rehearsal.md).
This is not evidence that separate S3 recovery/routine/admin identities,
effective IAM or deletion resistance have been proven. Those remain D2
gates; no test writes or policy changes on production storage are authorized.
Further replacement VPS rehearsal is excluded by owner decision.

## Verified controls

- Cloudflare user details returned two_factor_authentication_enabled=true.
  The token inventory request returned 403; token verification via the
  user-token endpoint returned 401, while authorized zone and user operations
  worked. Do not infer the OAuth/API token scope or validity from those
  unsupported/denied endpoints. No privilege expansion was requested.
- The GitHub public API returned custom deployment branch policy on both
  saypix/direct-origin and zolotoy-dev-frontend/selectel-production:
  exactly main (branch), administrative bypass disabled. The earlier Main
  capitalization error in saypix was corrected and subsequent production
  deployment succeeded. Account MFA, sessions, tokens and recovery methods
  are not exposed by the current GitHub connector.
- HetrixTools returned restricted API access to six operations: v3 Ping,
  v3 GET Contact Lists, v3 GET Uptime Monitors, v3 GET Uptime Report,
  v2 Add Uptime Monitor and v2 Edit Uptime Monitor. No per-asset restriction
  was reported. This is not a read-only credential; write privileges are
  intentional during monitor setup. Review narrowing when management is
  no longer needed. Do not revoke the active credential blindly.
- Gateway's managed ED25519 fingerprint matched the sole authorized key
  of the unprivileged gateway-audit login. The SSH password is locked and
  an independent sudo -n probe was denied after maintenance. This is not
  proof of the Gateway account's own MFA or session settings.
- Both website deploy identities remain separate from owner and audit access.
  Do not remove historical owner keys until the owner identifies them and
  confirms an independent new login and provider console access.

## Owner-only acceptance (record status, never secret values)

For GitHub, Cloudflare, Selectel, Proton Mail, Gateway and HetrixTools:
review enabled second factors where supported, backup recovery methods,
recognized sessions/devices, security notifications and authorized apps.
Prefer passkeys/security keys and independent recovery methods where
available. Keep recovery codes in an encrypted vault with an independently
accessible recovery route. Do not force a logout or reset a working factor
as a routine test.

- GitHub: [authentication settings](https://github.com/settings/security),
  [SSH keys](https://github.com/settings/keys), [applications](https://github.com/settings/applications).
  Review account security and unused keys/tokens without disclosing values.
- Cloudflare: review profile authentication and API-token permission/resource
  scope in the dashboard. Retain the active DNSSEC operation and do not
  revoke an integration needed for its staged acceptance.
- Selectel: verify account security, project roles, service-user identity,
  S3 key scope, bucket policy and emergency console access.
- Proton Mail: review account recovery and authentication independently of
  the VPS. Email recovery must survive the loss of the server.
- Gateway and HetrixTools: review the provider account security settings
  and connected app sessions, separate from the verified server/API scope.

Only mark an item passed from actual owner/provider evidence. Do not request
passwords, recovery codes or key material in chat. GitHub recommends at
least two authentication methods and secure offline recovery:
[account security guidance](https://docs.github.com/en/code-security/tutorials/implement-supply-chain-best-practices/securing-accounts).

## D2 proposed credential separation, not yet deployed

The [December 12 candidate permission matrix](d2-restic-s3-permission-plan.md)
specifies scoped actions and the future test, cutover and rollback gates.

The existing private Selectel S3 bucket has versioning enabled, no observed
Object Lock/lifecycle policy, no public group ACL grants and no observed
wildcard-principal Allow policy. These facts do not prove deletion resistance
or effective IAM. The production Restic client must not keep unrestricted
bucket administrator permissions merely for routine backup/check.

Selectel evaluates project/account role before the bucket policy. The role
s3.user can be combined with a bucket-specific policy:
[access model](https://docs.selectel.ru/s3/about/manage-access/),
[bucket policy operations](https://docs.selectel.ru/s3/buckets/bucket-policy/about-bucket-policy/).

Proposed separate identities, subject to provider and Restic compatibility:

1. Routine VPS client: only required list/read/write operations on the
   actual Restic repository prefix. Permit normal lock creation/removal
   only as needed; deny permanent object-version deletion, bucket/policy/
   versioning administration and governance bypass. A blanket denial of
   all DeleteObject can break Restic lock cleanup. Establish the exact
   supported role/policy semantics before applying anything.
2. Independent recovery client: read/list and, for version recovery where
   appropriate, version-specific read/list; no routine mutation. Use
   Restic --no-lock for the supported read-only operations.
3. Maintenance/admin identity: off-host, securely controlled, separately
   authorized for destructive maintenance only. Never copy it to the VPS.
   Do not automate remote forget/prune until policy and retention are
   reviewed. The Restic documentation describes separate administrative
   maintenance for append-only setups:
   [Restic retention security](https://restic.readthedocs.io/en/stable/060_forget.html).

Do not interpret versioning as immutability. Default Object Lock on all
Restic objects can interfere with lock cleanup and repository maintenance;
Compliance retention cannot be bypassed before expiration. See
[Selectel Object Lock](https://docs.selectel.ru/s3/buckets/object-lock/).
Consider a separately protected recovery copy rather than enabling a
blanket retention rule on the existing working repository.

## Acceptance plan on a disposable test repository

Requires separately approved storage scope and a named independent
operator. No actual production bucket, existing backup, version or
credential may be modified for these tests.

- Record actual principal, project role, allowed actions and test prefix
  privately. Build a minimal policy against the provider-supported syntax.
- Initialize only a disposable repository with synthetic non-secret files.
  Prove routine backup, lock cleanup, check and retrieval work.
- Prove routine identity cannot delete a protected data/snapshot version,
  administer versioning/policy, or bypass retention. Destructive negative
  tests target synthetic objects exclusively, never production snapshots.
- Prove a separate recovery identity can list and retrieve the original
  data with exact SHA-256 from an independent host.
- Record provider version-storage cost and retention behavior. Restore
  from an old version after simulated deletion of a synthetic object.
- Only after these pass, prepare a separately authorized credential/
  policy migration with backup, rollback and health-monitor acceptance.
  Existing production jobs and credentials remain unchanged until then.

## F2 recovery independence

The October 31 Mac restore was successful for that specific historical
snapshot; see [independent restore](independent-macos-restic-restore.md).
The December 10 18:36 UTC Recovery Set was retrieved and verified on
the existing VPS after all E2 changes and temporary privilege revocation.
Repeat the independent Mac test for the new exact snapshot and four-file
Recovery Set, using credentials stored independently of the VPS. Do not
reuse the historical snapshot identifier in the old runbook when claiming
current recovery. The current exact identifier and archive manifest are
held privately by the owner.

This recheck does not require provisioning another server. A full
replacement-host rehearsal remains unverified and requires a separately
approved disposable host, package/bootstrap plan, reviewed archive
staging, deployment credential rebind, private TLS recovery, smoke and
rollback. Do not alter live DNS or route production traffic to a test host.

## Current recovery preparation

The 20:02 UTC post-gzip four-file remote retrieval and 141-file comparison
superseded the earlier 18:36 observation; see [backup evidence](../backups.md).
The new [independent rehearsal](independent-recovery-rehearsal.md) consolidates
exact snapshot retrieval and selective staging; its local Restic round trip,
Ubuntu CI and same-host isolated serving fixture passed. The current off-host
Mac test, IAM negative tests and full replacement-host recovery remain open.
