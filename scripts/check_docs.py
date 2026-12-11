#!/usr/bin/env python3
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    'README.md', 'AGENTS.md', 'inventory/services.yaml',
    'docs/architecture.md', 'docs/environments.md', 'docs/deployment-plan.md',
    'docs/security.md', 'docs/observability.md', 'docs/backups.md',
    'docs/runbooks/bootstrap-selectel.md', 'docs/runbooks/deploy.md',
    'docs/runbooks/rollback.md', 'docs/runbooks/portable-vps-migration.md',
    'docs/runbooks/web-vps-bootstrap.md', 'inventory/web-vps-observed-packages.yaml',
    'iac/web-baseline.yml', 'iac/requirements.txt',
    'scripts/recovery_archive.py', 'tests/test_recovery_archive.py',
    'docs/runbooks/recovery-archive-staging.md',
    'docs/runbooks/nginx-reviewed-restore.md', 'scripts/restore_nginx.py',
    'tests/test_restore_nginx.py',
    'scripts/review_certbot_systemd.py', 'tests/test_review_certbot_systemd.py',
    'docs/runbooks/certbot-systemd-recovery.md',
    'scripts/review_backup_wrappers.py', 'tests/test_review_backup_wrappers.py',
    'docs/runbooks/restic-wrapper-dependency-review.md',
    'docs/runbooks/independent-macos-restic-restore.md',
    'docs/runbooks/current-vps-operational-check.md',
    'docs/runbooks/release-retention-audit.md',
    'docs/runbooks/retire-selectel-staging.md',
    'docs/adr/README.md',
    'docs/runbooks/recovery-health.md', 'scripts/recovery_health.py',
    'scripts/recovery_heartbeat_check.py', 'tests/test_recovery_health.py',
    'docs/runbooks/e2-security-drift.md', 'inventory/web-vps-drift.json',
    'scripts/check_web_vps_drift.py', 'tests/test_web_vps_drift.py',
    'docs/runbooks/account-and-backup-access.md',
    'scripts/test_web_bootstrap_container.sh',
    'scripts/rehearse_independent_recovery.py', 'tests/test_rehearse_independent_recovery.py',
    'docs/runbooks/independent-recovery-rehearsal.md',
    'docs/runbooks/operational-acceptance.md',
    'README.ru.md', 'docs/runbooks/operational-acceptance.ru.md',
    'docs/runbooks/independent-recovery-rehearsal.ru.md',
]
LINK_RE = re.compile(r'(?<!!)\[[^\]]+\]\(([^)]+)\)')
SECRET_NAMES = {'.env', 'id_rsa', 'id_ed25519', 'terraform.tfvars'}

def fail(message: str) -> None:
    print(f'ERROR: {message}', file=sys.stderr)
    raise SystemExit(1)

for rel in REQUIRED:
    if not (ROOT / rel).is_file():
        fail(f'missing required file: {rel}')

errors = []
# Human-readable documentation is maintained in English/Russian pairs.
# Limit the scope to repository-owned documentation, not installed dependencies.
doc_paths = {ROOT / 'README.md', ROOT / 'AGENTS.md',
             ROOT / '.github/pull_request_template.md'}
doc_paths.update((ROOT / 'docs').rglob('*.md'))
for original in sorted(doc_paths):
    if original.name.endswith('.ru.md'):
        counterpart = original.with_name(original.name.removesuffix('.ru.md') + '.md')
    else:
        counterpart = original.with_name(original.stem + '.ru.md')
    if not counterpart.is_file():
        errors.append(f'{original.relative_to(ROOT)}: missing language counterpart: {counterpart.relative_to(ROOT)}')
for md in ROOT.rglob('*.md'):
    text = md.read_text(encoding='utf-8')
    if not text.endswith('\n'):
        errors.append(f'{md.relative_to(ROOT)}: missing final newline')
    for target in LINK_RE.findall(text):
        target = target.strip()
        if not target or target.startswith(('#', 'http://', 'https://', 'mailto:')):
            continue
        path_part = target.split('#', 1)[0].split('?', 1)[0]
        if not path_part:
            continue
        resolved = (md.parent / path_part).resolve()
        try:
            resolved.relative_to(ROOT.resolve())
        except ValueError:
            errors.append(f'{md.relative_to(ROOT)}: link escapes repo: {target}')
            continue
        if not resolved.exists():
            errors.append(f'{md.relative_to(ROOT)}: broken relative link: {target}')

for p in ROOT.rglob('*'):
    if p.is_file() and p.name in SECRET_NAMES:
        errors.append(f'forbidden secret-like file committed: {p.relative_to(ROOT)}')

inventory = (ROOT / 'inventory/services.yaml').read_text(encoding='utf-8')
for forbidden_status in ['deployed: true', 'deployment_status: deployed']:
    if forbidden_status in inventory:
        errors.append('bootstrap inventory must not claim backend production is deployed')

if errors:
    for error in errors:
        print(f'ERROR: {error}', file=sys.stderr)
    raise SystemExit(1)

print('Infrastructure repository checks passed.')
