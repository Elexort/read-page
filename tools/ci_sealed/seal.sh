#!/usr/bin/env bash
# seal.sh make REV DIR    DIR gets the files of the branch ci-mac: REV's tree encrypted with a new key (next.bin), the
#                         workflow and its scripts. RUNNERS and SUITES in the environment stand in for the two lists.
# seal.sh push DIR        gives the key to the repository (secret NEXT_KEY) and DIR to the branch ci-mac, as its one commit
# seal.sh read BIN OUT    decrypts a result (an artifact's plain.bin or setup.bin) into the folder OUT
# seal.sh clean           takes the branch, the secret, the environment mac-pause and the workflow's runs off GitHub, and
#                         KEYFILE off this machine: when the version is out
# From the project's root, in Git Bash; what it is for: docs/ci.md. The key is never written in the open: on this machine
# it lies in KEYFILE as Windows encrypts it for this account alone (DPAPI). A new `make` writes a new key over it, so while
# results of the old tree are still to be read, give the new one another KEYFILE.
set -eu
KEYFILE=${KEYFILE:-local/ci-sealed-key.dpapi}
REPO=Elexort/read-page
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
  sed "s/LAST_DAY: .*/LAST_DAY: \"$(date -d '+30 days' +%F)\"/" "$here/mac.yml" > "$dir/.github/workflows/mac.yml"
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
  gh api --silent -X PUT "repos/$REPO/environments/mac-pause" -F wait_timer=45
  key_out | gh secret set NEXT_KEY --repo "$REPO"
  rm -rf "$dir/.git"
  git -C "$dir" init -q -b ci-mac
  git -C "$dir" -c core.autocrlf=false add -A
  git -C "$dir" -c user.name="$name" -c user.email="$mail" commit -q -m "The next version's suites on a Mac, before it is published" \
    -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
  git -C "$dir" ls-files -s
  git -C "$dir" push -q --force "git@github.com:$REPO.git" ci-mac
  echo "pushed $(git -C "$dir" rev-parse --short HEAD)" ;;
read)
  mkdir -p "$3"; KEY=$(key_out); export KEY
  aes -d -in "$2" | tar -xzf - -C "$3"; ls "$3" ;;
clean)
  runs() { gh api "repos/$REPO/actions/runs?branch=ci-mac&per_page=100" --jq ".workflow_runs[] | select($1) | .id"; }
  for id in $(runs '.status != "completed"'); do gh api --silent -X POST "repos/$REPO/actions/runs/$id/force-cancel" || :; done
  for n in 1 2 3 4 5 6; do [ -n "$(runs '.status != "completed"')" ] || break; sleep 10; done
  for id in $(runs true); do gh api --silent -X DELETE "repos/$REPO/actions/runs/$id" || echo "run $id stays"; done
  gh api --silent -X DELETE "repos/$REPO/git/refs/heads/ci-mac" || echo "no branch ci-mac"
  gh secret delete NEXT_KEY --repo "$REPO" || :
  gh api --silent -X DELETE "repos/$REPO/environments/mac-pause" || echo "no environment mac-pause"
  rm -f "$KEYFILE"; echo "clean" ;;
*) sed -n '2,10p' "$0"; exit 2 ;;
esac
