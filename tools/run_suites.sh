#!/bin/sh
# Run read-page's suites one after another: each into OUT/<suite>.log, a line a suite into OUT/summary.txt and on
# stdout (`<suite> rc=<code> <seconds>s | <the log's last line>`), DONE at the end. Every suite runs whatever the one
# before it did. As CI runs them: no debug log, none of the paid readers' keys, PYTHONDONTWRITEBYTECODE=1.
#
# usage: sh tools/run_suites.sh [options] OUT [suite ...]
#   suite ...       the suites to run; none: every suite (CI's offline ones, then browser_live and sources_live);
#                   the word `offline`: CI's offline ones
#   --python PY     the Python that runs them (default: python3 if it starts, else python)
#   --venv DIR      run under the venv DIR; a DIR that holds no Python is made from --python's, with the engines CI's
#                   offline job installs (.github/workflows/tests.yml). A leading ~/ is the home folder.
#   --ci            as CI's offline job: no environment of the skill (READ_PAGE_HOME names a folder that is not
#                   there), each folder of PATH that holds a defuddle left out (a read may find one off PATH too,
#                   as on Windows from npm: the summary's head says so), and `offline` when no suite is named
#   --tree DIR      the tree whose suites run (default: the checkout this script lies in)
#   --commit REV    run on REV's exact tree: `git archive REV` of the checkout, unpacked into a new temp folder
#   --archive TAR   the same from a tar that `git archive` made (WSL, from a tar made on Windows)
#   --keep          keep the temp folder (the unpacked tree, the setup's environment) at the end
#   --setup         first `readpage.py --setup` into a new READ_PAGE_HOME in the temp folder (its output, time, size
#                   and --caps in OUT/setup.txt and OUT/caps.json); the suites then run with that environment
#   --timeout S     a suite's bound in seconds, where GNU `timeout` is on PATH (default 1800; 0: none)
# A full pass gates a push only when it runs alone on its machine (CLAUDE.md, Tests).

die() { echo "run_suites: $*" >&2; exit 2; }

OFFLINE="reading sources blocks images speed mcp_parallel timeouts deadline formats statuses security contract props \
fixes channel office_fixtures docreaders mcp_smoke setup_audit environment cjk"
LIVE="browser_live sources_live"
# what CI's offline job installs: keep in step with tests.yml's "install optional engines"
ENGINES="trafilatura html2text pymupdf python-docx openpyxl python-pptx pillow psutil curl_cffi"

here=$(cd "$(dirname "$0")" && pwd) || exit 2
py= venv= ci= tree= commit= archive= keep= setup= tmo=1800
while [ $# -gt 0 ]; do
  case "$1" in
    --python) [ $# -ge 2 ] || die "--python needs a value"; py=$2; shift 2 ;;
    --venv) [ $# -ge 2 ] || die "--venv needs a value"; venv=$2; shift 2 ;;
    --ci) ci=1; shift ;;
    --tree) [ $# -ge 2 ] || die "--tree needs a value"; tree=$2; shift 2 ;;
    --commit) [ $# -ge 2 ] || die "--commit needs a value"; commit=$2; shift 2 ;;
    --archive) [ $# -ge 2 ] || die "--archive needs a value"; archive=$2; shift 2 ;;
    --keep) keep=1; shift ;;
    --setup) setup=1; shift ;;
    --timeout) [ $# -ge 2 ] || die "--timeout needs a value"; tmo=$2; shift 2 ;;
    -h|--help) sed -n '2,23p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    --) shift; break ;;
    -*) die "unknown option $1 (--help lists them)" ;;
    *) break ;;
  esac
done
[ $# -ge 1 ] || die "usage: sh tools/run_suites.sh [options] OUT [suite ...] (--help)"
out=$1; shift
[ -z "$ci" ] || [ -z "$setup" ] || die "--ci runs with no environment, --setup builds one: not both"
n=0; for x in "$tree" "$commit" "$archive"; do [ -n "$x" ] && n=$((n + 1)); done
[ "$n" -le 1 ] || die "one of --tree, --commit, --archive"

suites="$*"
[ -n "$suites" ] || { if [ -n "$ci" ]; then suites=offline; else suites="$OFFLINE $LIVE"; fi; }
[ "$suites" != offline ] || suites=$OFFLINE

mkdir -p "$out" || exit 2
out=$(cd "$out" && pwd) || exit 2

# a native Windows program reads C:/... paths, not Git Bash's /c/...
native() { if command -v cygpath >/dev/null 2>&1; then cygpath -m "$1"; else printf '%s\n' "$1"; fi; }

tmp=$(mktemp -d "${TMPDIR:-/tmp}/rp-suites.XXXXXX") || die "no temp folder"
cleanup() { [ -n "$keep" ] || rm -rf "$tmp"; }
trap cleanup EXIT
trap 'exit 130' INT TERM

if [ -n "$commit" ]; then
  mkdir "$tmp/tree" && git -C "$here/.." archive "$commit" | tar -x -C "$tmp/tree" || die "git archive $commit failed"
  tree=$tmp/tree
elif [ -n "$archive" ]; then
  mkdir "$tmp/tree" && tar -xf "$archive" -C "$tmp/tree" || die "cannot unpack $archive"
  tree=$tmp/tree
fi
[ -n "$tree" ] || tree=$here/..
cd "$tree" || die "no tree at $tree"
[ -f scripts/readpage.py ] || die "$tree holds no scripts/readpage.py"

if [ -z "$py" ]; then
  for c in python3 python; do
    if "$c" -c "import sys" >/dev/null 2>&1; then py=$c; break; fi
  done
  [ -n "$py" ] || die "no python3 or python starts here: name one with --python"
fi
if [ -n "$venv" ]; then
  case "$venv" in "~/"*) venv=$HOME/${venv#\~/} ;; esac
  vpy=
  for c in "$venv/bin/python" "$venv/Scripts/python.exe"; do [ -x "$c" ] && { vpy=$c; break; }; done
  if [ -z "$vpy" ]; then
    echo "making the venv $venv from $py, with CI's engines"
    "$py" -m venv "$venv" || die "cannot make the venv $venv"
    for c in "$venv/bin/python" "$venv/Scripts/python.exe"; do [ -x "$c" ] && { vpy=$c; break; }; done
    [ -n "$vpy" ] || die "the venv $venv has no Python"
    # shellcheck disable=SC2086
    "$vpy" -m pip install --quiet --disable-pip-version-check $ENGINES || die "the engines did not install"
  fi
  py=$vpy
  PATH=$(dirname "$vpy"):$PATH
fi

export PYTHONDONTWRITEBYTECODE=1
unset READ_PAGE_DEBUG READ_PAGE_DEBUG_DIR FIRECRAWL_API_KEY EXA_API_KEY TAVILY_API_KEY JINA_API_KEY

nohome=
if [ -n "$ci" ]; then
  nohome=$tmp/no-environment                    # never made: --caps says "not set up", as on CI
  READ_PAGE_HOME=$(native "$nohome"); export READ_PAGE_HOME
  dropped= wsl= nwin=0
  grep -qi microsoft /proc/version 2>/dev/null && wsl=1
  set -f; old_ifs=$IFS; IFS=:; kept=
  for d in $PATH; do
    if [ -e "$d/defuddle" ] || [ -e "$d/defuddle.cmd" ] || [ -e "$d/defuddle.exe" ]; then
      dropped="$dropped $d"
    elif [ -n "$wsl" ] && case $d in /mnt/*) true ;; *) false ;; esac; then
      nwin=$((nwin + 1))                        # WSL: Windows' own programs are not CI's Linux
    else
      kept=${kept:+$kept:}$d
    fi
  done
  IFS=$old_ifs; set +f
  PATH=$kept
fi
export PATH

: > "$out/summary.txt"
note() { echo "$*" >> "$out/summary.txt"; echo "$*"; }
note "# tree $(pwd), $("$py" -c 'import sys; print("Python %d.%d.%d" % sys.version_info[:3])' 2>&1) ($py)"
if [ -n "$ci" ]; then
  [ "$nwin" = 0 ] || dropped="$dropped ($nwin folders of Windows, /mnt/...)"
  note "# as CI: READ_PAGE_HOME=$READ_PAGE_HOME (not there); off PATH:${dropped:- nothing}"
  "$py" -X utf8 scripts/readpage.py --caps > "$out/caps.json" 2>&1
  # a read also looks for a program in folders off PATH (readpage._which: on Windows %APPDATA%\npm and others, on
  # Linux ~/.local/bin, /usr/local/bin...), which no PATH edit reaches: say so when it finds defuddle, which CI has not
  note "# --caps: $("$py" -c 'import json, sys
c = json.load(open(sys.argv[1], encoding="utf-8"))
e, d = c.get("env") or {}, (c.get("cli") or {}).get("defuddle")
print(("the environment used, " + str(e.get("python")) if e.get("used") else "no environment (" + str(e.get("why")) + ")")
      + ("; defuddle still found at %s, off PATH: CI has none" % d if d else "; no defuddle"))' \
    "$(native "$out/caps.json")" 2>&1 | tail -n 1)"
fi

if [ -n "$setup" ]; then
  home=$tmp/home
  mkdir -p "$home" || die "cannot make $home"
  READ_PAGE_HOME=$(native "$home"); export READ_PAGE_HOME
  {
    echo "== readpage.py --setup into $READ_PAGE_HOME"
    t0=$(date +%s)
    READ_PAGE_SETUP_WAIT=3600 "$py" -X utf8 scripts/readpage.py --setup
    echo "rc=$? $(( $(date +%s) - t0 ))s"
    du -sh "$home"
    for d in envs python node npm browsers tessdata uv cache; do [ -e "$home/$d" ] && du -sh "$home/$d"; done
  } > "$out/setup.txt" 2>&1
  "$py" -X utf8 scripts/readpage.py --caps > "$out/caps.json" 2>&1
  note "# setup: $(grep '^rc=' "$out/setup.txt" | tail -n 1) (OUT/setup.txt, OUT/caps.json)"
fi

bound=
if [ "$tmo" != 0 ] && timeout --version >/dev/null 2>&1; then bound=$tmo; fi
for s in $suites; do
  t0=$(date +%s)
  if [ ! -f "tests/$s.py" ]; then
    note "$s rc=- 0s | no tests/$s.py"
    continue
  fi
  if [ -n "$bound" ]; then
    timeout "$bound" "$py" -X utf8 "tests/$s.py" > "$out/$s.log" 2>&1
  else
    "$py" -X utf8 "tests/$s.py" > "$out/$s.log" 2>&1
  fi
  rc=$?
  last=$(grep -v '^[[:space:]]*$' "$out/$s.log" | tail -n 1 | cut -c1-160)
  note "$s rc=$rc $(( $(date +%s) - t0 ))s | $last"
done
if [ -n "$nohome" ] && [ -e "$nohome" ]; then
  note "# READ_PAGE_HOME was created during the run: the pass was not without an environment throughout"
fi
note DONE
