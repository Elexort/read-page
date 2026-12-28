#!/usr/bin/env bash
# seal.sh make REV DIR    DIR gets the files of the branch ci-mac: REV's tree encrypted with a new key (next.bin), the
#                         workflow and its scripts. RUNNERS and SUITES in the environment stand in for the two lists.
# seal.sh push DIR        gives the key to the repository (secret NEXT_KEY) and DIR to the branch ci-mac, as its one commit
# seal.sh read BIN OUT    decrypts a result (an artifact's plain.bin or setup.bin) into the folder OUT
# From the project's root, in Git Bash. The key is never written in the open: on this machine it lies in KEYFILE as Windows
# encrypts it for this account alone (DPAPI).
set -eu
KEYFILE=${KEYFILE:-local/release-0.5.5/next-key.dpapi}
here=$(cd "$(dirname "$0")" && pwd)
key_out() { KEYFILE=$(cygpath -w "$KEYFILE") powershell.exe -NoProfile -Command \
  '[Console]::Write([Net.NetworkCredential]::new("", (Get-Content $env:KEYFILE | ConvertTo-SecureString)).Password)'; }
aes() { openssl enc -aes-256-cbc -pbkdf2 -pass env:KEY "$@"; }

case ${1:-} in
make)
  rev=$(git rev-parse --verify "$2^{commit}") dir=$3
  [ ! -e "$dir" ] || { echo "$dir is there already"; exit 1; }
  mkdir -p "$dir/.github/workflows"
  KEY=$(openssl rand -base64 32); export KEY
  KEYFILE=$(cygpath -w "$KEYFILE") powershell.exe -NoProfile -Command \
    '$env:KEY | ConvertTo-SecureString -AsPlainText -Force | ConvertFrom-SecureString | Set-Content -Encoding ascii $env:KEYFILE'
  [ "$(key_out)" = "$KEY" ] || { echo "the key does not come back from $KEYFILE"; exit 1; }
  git archive --format=tar.gz "$rev" | aes -out "$dir/next.bin"
  cp "$here/mac.yml" "$dir/.github/workflows/"
  cp "$here/run.sh" "$here/again.py" "$here/runners.json" "$here/suites.txt" "$dir/"
  [ -z "${RUNNERS:-}" ] || printf '%s\n' "$RUNNERS" > "$dir/runners.json"
  [ -z "${SUITES:-}" ] || printf '%s\n' "$SUITES" > "$dir/suites.txt"
  printf '* -text\n' > "$dir/.gitattributes"
  printf '%s\n' "# The next version's suites on a Mac" "" \
    "A working branch of CI, no part of the skill: it runs the suites of the next version on GitHub's Macs before that" \
    "version is published, and goes away with its release. \`next.bin\` is that version's tree, encrypted until then." > "$dir/README.md"
  echo "$dir: $rev, $(wc -c < "$dir/next.bin") bytes" ;;
push)
  dir=$2 name=$(git config user.name) mail=$(git config user.email)
  case $mail in *@users.noreply.github.com) ;; *) echo "the commit's address is not GitHub's own: $mail"; exit 1 ;; esac
  key_out | gh secret set NEXT_KEY --repo Elexort/read-page
  rm -rf "$dir/.git"
  git -C "$dir" init -q -b ci-mac
  git -C "$dir" -c core.autocrlf=false add -A
  git -C "$dir" -c user.name="$name" -c user.email="$mail" commit -q -m "The next version's suites on a Mac, before it is published" \
    -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
  git -C "$dir" ls-files -s
  git -C "$dir" push -q --force git@github.com:Elexort/read-page.git ci-mac
  echo "pushed $(git -C "$dir" rev-parse --short HEAD)" ;;
read)
  mkdir -p "$3"; KEY=$(key_out); export KEY
  aes -d -in "$2" | tar -xzf - -C "$3"; ls "$3" ;;
*) sed -n '2,8p' "$0"; exit 2 ;;
esac
