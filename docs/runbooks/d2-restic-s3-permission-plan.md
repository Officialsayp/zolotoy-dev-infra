# D2 — Selectel S3 permissions for Restic

Proposed 2026-12-12 MSK. The installed VPS client reported Restic 0.18.1.
The daily offsite and weekly full-check units were enabled and active, and
the latest observed service exits were successful. The Selectel console
review on December 11 showed a private vHosted bucket with versioning on,
Object Lock off, and both service identities granted
`s3:DeleteObjectVersion`. This is a candidate access design. No S3
requests were sent during preparation. Credentials, policies and storage
settings were untouched. [Provider and host evidence](operational-provider-recheck-2026-12-11.md)

**Owner disposition (2026-12-12 MSK): deferred for the present two-static-site
scope.** Retain this candidate as a future design, not an active work order.
The owner accepted the residual risk of permanent version deletion by the
currently broad S3 identities in exchange for preserving the working backup
system and proportionate complexity. The existing repository, credentials,
policies, versioning, Object Lock and schedules remain unchanged. No isolated
IAM compatibility or denial tests have passed because they were not run.
Revisit before introducing production databases, valuable customer/business
data, additional operators, or materially increased recovery impact.
[Current acceptance index](operational-acceptance.md).

## Permission matrix

Use the existing project and separately named service users with the
project-scoped `s3.bucket.user` role for backup and recovery. The recovery
identity should be independent of the existing Mac/iPhone user until its
other uses are accounted for. The role and the bucket policy must both
allow a request. Replace the broad grants during a separately authorized
cutover. Check direct and group grants and avoid wildcard principals or
actions. Keep admin authority in the existing owner's Selectel console
outside the VPS. Selectel documents that the project `s3.admin` role
cannot edit Bucket Policy from the console.
[Selectel IAM](https://docs.selectel.ru/en/s3/about/manage-access/) and
[Bucket Policy](https://docs.selectel.ru/en/s3/buckets/bucket-policy/about-bucket-policy/)

Let `B` be the existing private bucket and `P` the exact repository key
prefix, either empty or ending in `/`. Confirm both privately from the
existing configuration before generating policy. The object paths below
are relative to `P`. Use `arn:aws:s3:::B` for bucket actions and
`arn:aws:s3:::B/P…` for object actions, substituting the verified values.

| Identity | Bucket actions on `B` | Object actions under `P` |
| --- | --- | --- |
| VPS backup and weekly check | `s3:GetBucketLocation`, `s3:ListBucket` | `s3:GetObject` on `config`, `keys/*`, `data/*`, `index/*`, `snapshots/*` and `locks/*`. `s3:PutObject` on `data/*`, `index/*`, `snapshots/*` and `locks/*`. `s3:DeleteObject` only on `locks/*`. Allow `s3:AbortMultipartUpload` on the writable paths for upload cleanup. |
| Independent recovery client | `s3:GetBucketLocation`, `s3:ListBucket`, `s3:ListBucketVersions` | `s3:GetObject` and `s3:GetObjectVersion` on `config`, `keys/*`, `data/*`, `index/*` and `snapshots/*`. No write, delete, lock or administration grants. |
| Administration | Existing owner console for IAM, Bucket Policy, versioning and retention. No admin S3 credential in the VPS or routine client. | Initialization and any approved maintenance use separate, time-bounded access outside the VPS. Grant only the actions and resources named in that operation. Permanent version deletion and retention bypass require separate approval. |

Use `s3:prefix` on the list statements with the exact request prefixes
used by the client. Include only the repository subpaths it needs. Keep
`GetBucketLocation` in a separate statement without a prefix condition.
Verify that Selectel enforces the condition on both current-key and
version listing, including empty-prefix and sibling-prefix requests. If
the provider or client cannot enforce the boundary, stop before rollout.
A bucket-wide list scope requires its own review, including proof that
the bucket is dedicated to this repository. Leave
`s3:ListMultipartUploadParts` or `s3:ListBucketMultipartUploads` ungranted
unless a targeted compatibility test demonstrates a requirement.

## Restic behavior and residual risk

The existing repository is initialized. Normal backup and full
`check --read-data` need repository locks. Restic 0.18.1 deletes lock
objects through the S3 client's unversioned remove operation. The
explicit deletion allowance therefore covers only keys under `locks/`.
Keep version deletion, snapshot and pack deletion, writes to `config`
and `keys/`, bucket deletion, versioning suspension, policy changes and
Governance bypass outside the two service identities. Exclude routine
`init`, repository migrations, `forget`, `prune` and repair operations.
[Restic 0.18.1 S3 code](https://github.com/restic/restic/blob/v0.18.1/internal/backend/s3/s3.go),
[check locking](https://github.com/restic/restic/blob/v0.18.1/cmd/restic/cmd_check.go)
and [backup locking](https://github.com/restic/restic/blob/v0.18.1/cmd/restic/cmd_backup.go)

Recovery uses `restic --no-lock snapshots` and
`restic --no-lock restore <snapshot-id> --target <isolated-directory>`.
Use an independent host and encrypted storage, outside retention or repair
activity. Keep the Restic decryption secret independently available and
separate from the S3 credential. Use a reviewed recovery client with
current restore security fixes, including those in Restic 0.20.0. This
plan does not upgrade the VPS.
[Recovery runbook](independent-macos-restic-restore.md) and
[Restic 0.20.0 release notes](https://github.com/restic/restic/releases/tag/v0.20.0)

Versioning permits retrieval of older object versions and leaves room
for malicious overwrites of current writable keys. It provides no
immutability against a principal that can delete versions or change the
policy. Restic reads current S3 objects by default. For recovery from
version history, use the read-only identity to select a coherent set of
version IDs at a known-good repository point, accounting for deletion
markers. Download those versions to a protected local repository, check
the pack and index state, and restore the pinned snapshot there. Avoid
reconstructing production objects in place. Measure version and lock
marker growth before considering retention. Keep Object Lock and object
expiration outside this change.
[Selectel versioning](https://docs.selectel.ru/en/s3/buckets/versioning/) and
[Restic repository layout](https://restic.readthedocs.io/en/v0.18.1/100_references.html#repository-layout)

## Acceptance and rollback for a later authorized change

1. Privately capture the exact endpoint, region, addressing, prefix,
   effective IAM/policy and principal-to-credential mapping. Save the
   original Bucket Policy and the current VPS credential configuration in
   protected storage. Confirm the latest successful backup/check and a
   known independently recoverable snapshot.
2. Obtain approval for an isolated, named provider test scope with
   synthetic data and zero additional cost. Use the same versioning and
   addressing model. Initialize the disposable repository with separate
   setup access. With only the backup policy, prove an initial and
   incremental backup, `check --read-data`, lock cleanup and expected
   multipart cleanup. Use only disposable keys to verify denial of
   overwrites of `config` and `keys/`, unversioned deletion outside
   `locks/`, deletion by version ID, and access outside the prefix.
3. With the recovery identity, verify off-host S3 credential custody,
   listing and a restore by exact snapshot with
   `--no-lock`, and SHA-256 equality for the synthetic files. Retrieve an
   earlier object version in the isolated scope. Verify denial of Put,
   both delete actions and policy/versioning changes for the recovery
   principal. Use a known existing synthetic version for denial tests.
   Record results without raw credentials. This tests IAM compatibility
   and does not repeat the accepted disaster-recovery rehearsal.
4. After the test passes and production authorization is granted, stage
   the narrow identities with the original access available for rollback.
   Verify recovery first, then switch only the VPS backup S3 credential
   between jobs using the existing lock discipline. Keep the endpoint,
   repository password, schedule and repository format unchanged.
   Accept after the first scheduled backup, the full scheduled check,
   independent retrieval and a healthy external heartbeat. Restore the
   previous policy and credential configuration if any check fails.
   Retire the broad service grants only after acceptance and separate
   authorization. The broader deletion capability persists until then.
