#!/usr/bin/env bash
# run.sh open | plain | setup: decrypts next.bin; runs its suites; leaves what they wrote in <part>.bin, encrypted.
# The log of a public repository is read by anyone, so all that is printed here is a suite's name and its counts: whatever
# a suite, a setup or a tool says goes into files that are encrypted.
set -u
key=${KEY:?no key}; unset KEY
part=$1
top=$RUNNER_TEMP/next; tree=$top/tree; out=$top/$part
mkdir -p "$tree" "$out"
aes() { KEY=$key openssl enc -aes-256-cbc -pbkdf2 -pass env:KEY "$@"; }
bad=0

# pass NAME OPTION [suite ...]: tools/run_suites.sh with its results in $out/NAME; of its summary the counts alone
pass() {
  local name=$1 opt=$2; shift 2
  echo "== $name"
  # shellcheck disable=SC2086
  sh "$tree/tools/run_suites.sh" --tree "$tree" --python "$(command -v python)" $opt "$out/$name" "$@" \
    > "$out/$name.txt" 2>&1 || bad=1
  sed -nE -e 's/^([a-z_]+) rc=([0-9-]+) ([0-9]+)s skipped=([0-9]+) \| ([0-9]+ ok, [0-9]+ failed).*/  \1: \5, exit \2, \3 s, \4 skipped/p' \
          -e 's/^([a-z_]+) rc=([0-9-]+) ([0-9]+)s skipped=([0-9]+) \| .*/  \1: no counts, exit \2, \3 s/p' \
          -e 's/^(GREEN|NOT GREEN|RUNNER ERROR).*/  \1/p' "$out/$name/summary.txt"
}

# ci COMMAND ...: a step of tools/ci_install.py, its words kept in $out
ci() {
  local rc=0
  (cd "$tree" && python -X utf8 tools/ci_install.py "$@") > "$out/ci-$1-${3:-}.txt" 2>&1 || { rc=$?; bad=1; }
  echo "  $1: exit $rc"
}

case $part in
open)
  aes -d -in next.bin -out "$top/next.tgz" 2> "$out/err.txt" && tar -xzf "$top/next.tgz" -C "$tree" 2>> "$out/err.txt" \
    && [ -f "$tree/scripts/readpage.py" ] || { echo "next.bin does not open"; exit 1; }
  echo "opened"
  exit 0 ;;
plain)
  # shellcheck disable=SC2046
  pass offline --ci $(cat suites.txt)
  { python -m pip install --quiet --disable-pip-version-check playwright && python -m playwright install chromium
  } > "$out/playwright.txt" 2>&1 || { echo "  no Playwright"; bad=1; }
  pass browser "" browser_live ;;
setup)
  export CI_LOGS=$out/logs GITHUB_ENV=$top/env GITHUB_STEP_SUMMARY=$out/step-summary.md
  mkdir -p "$CI_LOGS"; : > "$GITHUB_ENV"
  ci machine
  ci home
  while IFS= read -r line; do case $line in *=*) export "${line?}" ;; esac; done < "$GITHUB_ENV"
  [ -n "${READ_PAGE_HOME:-}" ] || { echo "  no READ_PAGE_HOME"; bad=1; }
  ci setup --label first --follow
  ci check
  ci nodecheck
  ci read --ocr
  only=$(tr ' ' ',' < suites.txt)
  if [ "$only" = offline ]; then ci suites; else ci suites --only "$only"; fi
  sed -nE -e 's/^(ok|FAIL) +([a-z_]+) +([0-9]+ ok, [0-9]+ failed).*/    \2: \3/p' \
          -e 's/^(ok|FAIL) +([a-z_]+) +no result line.*/    \2: no counts/p' "$out"/ci-suites-*.txt
  ci setup --label second --max-seconds 120 --max-mb 50
  ci collect ;;
*) echo "run.sh open | plain | setup"; exit 2 ;;
esac

tar -czf "$top/$part.tgz" -C "$top" "$part" && aes -in "$top/$part.tgz" -out "$part.bin" || { echo "no $part.bin"; bad=1; }
[ "$bad" = 0 ] && echo "GREEN" || echo "NOT GREEN"
exit "$bad"
