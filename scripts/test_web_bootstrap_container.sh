#!/usr/bin/env bash
# Synthetic F2 fixture. Run ONLY inside a disposable isolated Ubuntu container.
set -euo pipefail
test -f /.dockerenv
test "$(id -u)" = 0
test -d /workspace/iac
test ! -e /var/www/maxzolotoy/current
test ! -L /var/www/maxzolotoy/current
test ! -e /var/www/zolotoy-dev-production/current
test ! -L /var/www/zolotoy-dev-production/current
test ! -e /var/www/zolotoy-dev/releases/current
test ! -L /var/www/zolotoy-dev/releases/current
for name in deploy zolotoyprod; do
  if getent passwd "$name" >/dev/null; then
    echo "Unexpected existing account: $name"; exit 1
  fi
done
test -f /usr/sbin/policy-rc.d
rc=0
/usr/sbin/policy-rc.d >/dev/null 2>&1 || rc=$?
test "$rc" = 101

scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
printf '[web_recovery]\nlocalhost ansible_connection=local ansible_python_interpreter=/usr/bin/python3\n' > "$scratch/inventory"
python3 -m venv "$scratch/venv"
"$scratch/venv/bin/python" -m pip install --disable-pip-version-check -r /workspace/iac/requirements.txt
export ANSIBLE_NOCOLOR=1
export ANSIBLE_LOCAL_TEMP="$scratch/local"
export ANSIBLE_REMOTE_TEMP="$scratch/remote"
run() {
  "$scratch/venv/bin/ansible-playbook" -i "$scratch/inventory" /workspace/iac/web-baseline.yml "$@"
}
if run > "$scratch/rejected" 2>&1; then
  echo 'Missing authorization was not rejected'; exit 1
fi
grep -Fq 'Refusing to bootstrap' "$scratch/rejected"
for name in deploy zolotoyprod; do
  if getent passwd "$name" >/dev/null; then
    echo "Unexpected existing account: $name"; exit 1
  fi
done
run -e web_bootstrap_approved=true
for name in deploy zolotoyprod; do
  test "$(id -gn "$name")" = "$name"
  test "$(id -Gn "$name")" = "$name"
  test "$(passwd -S "$name" | awk '{print $2}')" = L
done
for name in maxzolotoy zolotoy-dev-production; do
  case "$name" in maxzolotoy) user=deploy;; *) user=zolotoyprod;; esac
  for path in "/var/www/$name" "/var/www/$name/releases"; do
    test "$(stat -c '%U:%G %a' "$path")" = "$user:$user 755"
  done
  test ! -e "/var/www/$name/current"
  test ! -L "/var/www/$name/current"
done
test "$(stat -c '%U:%G %a' /var/backups/site-recovery)" = 'root:root 700'
if getent passwd zolotoydeploy >/dev/null; then
  echo 'Retired staging account was created'; exit 1
fi
for package in apparmor apparmor-utils chrony rsyslog nginx certbot restic libnginx-mod-http-js libnginx-mod-http-headers-more-filter libnginx-mod-stream; do
  test "$(dpkg-query -W -f='${db:Status-Status}' "$package")" = installed
done
run --check > "$scratch/idempotent" 2>&1 || { cat "$scratch/idempotent"; exit 1; }
cat "$scratch/idempotent"
grep -Eq 'changed=0[[:space:]]+unreachable=0[[:space:]]+failed=0' "$scratch/idempotent"
# A dangling pointer must be detected with follow:false before package/user changes.
ln -s releases/fixture-not-present /var/www/maxzolotoy/current
if run --check > "$scratch/pointer" 2>&1; then
  echo 'Existing pointer was not rejected'; exit 1
fi
grep -Fq 'already exists' "$scratch/pointer"
test -L /var/www/maxzolotoy/current
rm /var/www/maxzolotoy/current
echo 'PASS: disposable bootstrap package/account/directory, authorization, idempotence and live-pointer guards'
