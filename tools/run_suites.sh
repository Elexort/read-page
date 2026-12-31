#!/bin/sh
# Run read-page's suites one after another: each into OUT/<suite>.log, a line a suite into OUT/summary.txt and on
# stdout, and the run's verdict as the last line. Every suite runs whatever the one before it did. As CI runs them:
# no debug log, none of the paid readers' keys (the skill's READER_KEY_NAMES), PYTHONDONTWRITEBYTECODE=1.
#
# usage: sh tools/run_suites.sh [options] OUT [suite ...]
#   suite ...       the suites to run; none: every suite (CI's offline ones, then browser_live and sources_live);
#                   the word `offline`: CI's offline ones
#   --python PY     the Python that runs each suite, and with it the checks inside a suite's process and the reads
#                   a suite starts unless an environment of the skill takes them (default: python3 if it starts,
#                   else python). The head names its version and which of CI's engines it imports.
#   --venv DIR      run under the venv DIR, which is given the engines CI's offline job installs
#                   (.github/workflows/tests.yml) when it lacks one; a DIR that holds no Python is made from
#                   --python's. A leading ~/ is the home folder.
#   --ci            as CI's offline job: no environment of the skill (READ_PAGE_HOME names a folder that is not
#                   there), each folder of PATH that holds a defuddle left out, and `offline` when no suite is named.
#                   A read still finds some programs off PATH: the head lists what --caps finds beyond CI's engines
#   --tree DIR      the tree whose suites run (default: the checkout this script lies in)
#   --commit REV    run on REV's exact tree: `git archive REV` of the checkout, unpacked into a new temp folder
#   --archive TAR   the same from a tar that `git archive` made (WSL, from a tar made on Windows)
#   --keep          keep the temp folder (the unpacked tree, the setup's environment) at the end
#   --setup         first `readpage.py --setup` into a new READ_PAGE_HOME in the temp folder (its output, time, size
#                   and --caps in OUT/setup.txt and OUT/caps.json). The reads the suites start then go into that
#                   environment by themselves, as on a user's machine; each suite, and the checks inside its process,
#                   still run under --python, so give one with CI's engines and, for browser_live, with Playwright of
#                   the version in scripts/setup-lock.txt. A setup that fails, or is not done within
#                   READ_PAGE_SETUP_WAIT seconds (default 3600), is stopped and no suite runs.
#   --timeout S     a suite's bound in seconds, where GNU `timeout` is on PATH (default 1800; 0: none)
# A suite's line: `<suite> rc=<code> <seconds>s skipped=<its SKIP lines> | <the log's last line>`. A suite is green
# when it exits 0 and its last count says `N ok, 0 failed` with N above 0 (a tree older than 276f2c8, run
# with --commit or --archive, has office_fixtures print no count: its ci_install.NO_COUNT says so, and it is green when it
# exits 0). The last line is `GREEN: ...` or `NOT GREEN: <each suite
# that was not, and why>`, each with the run's skipped checks; a skip alone does not make a run not green.
# Under --ci a suite that makes the no-environment folder is named in `NOT GREEN` and the folder is removed.
# OUT/summary.txt is emptied as soon as OUT is known. Exit: 0 green, 1 not green, 2 the runner's own error
# (`RUNNER ERROR: ...` in the summary when it has one).
# A full pass counts only when it runs alone on its machine (docs/tests.md, Running the suites).

die() {
  [ -n "${summary:-}" ] && [ -f "$summary" ] && printf 'RUNNER ERROR: %s\n' "$*" >> "$summary"
  printf 'run_suites: %s\n' "$*" >&2
  exit 2
}

OFFLINE="reading sources blocks images speed mcp_parallel timeouts deadline formats statuses security contract props \
fixes channel callers callers_stand office_fixtures docreaders office mcp_smoke setup_audit environment browser_start cjk"
LIVE="browser_live sources_live"
# what CI's offline job installs, as pip name:module: keep in step with tests.yml's "install optional engines"
ENGINES="trafilatura:trafilatura html2text:html2text pymupdf:fitz python-docx:docx openpyxl:openpyxl \
python-pptx:pptx pillow:PIL psutil:psutil curl_cffi:curl_cffi"
PIP= MODS=
for e in $ENGINES; do PIP="$PIP ${e%%:*}"; MODS="$MODS ${e#*:}"; done

here=$(cd "$(dirname "$0")" && pwd) || exit 2
start=$(pwd)
# a path given relative is the caller's, not the tree's (the runner changes into the tree)
abs() { case "$1" in /*|[A-Za-z]:[\\/]*) printf '%s\n' "$1" ;; *) printf '%s/%s\n' "$start" "${1#./}" ;; esac; }
summary=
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
    -h|--help) awk 'NR == 1 { next } /^#/ { sub(/^# ?/, ""); print; next } { exit }' "$0"; exit 0 ;;
    --) shift; break ;;
    -*) die "unknown option $1 (--help lists them)" ;;
    *) break ;;
  esac
done
[ $# -ge 1 ] || die "usage: sh tools/run_suites.sh [options] OUT [suite ...] (--help)"
out=$1; shift
# OUT's summary is begun at once, so that a run that dies from here on never leaves an earlier run's verdict in it
mkdir -p "$out" || exit 2
out=$(cd "$out" && pwd) || exit 2
summary=$out/summary.txt
: > "$summary" || exit 2
[ -z "$ci" ] || [ -z "$setup" ] || die "--ci runs with no environment, --setup builds one: not both"
n=0; for x in "$tree" "$commit" "$archive"; do [ -n "$x" ] && n=$((n + 1)); done
[ "$n" -le 1 ] || die "one of --tree, --commit, --archive"
case "$tmo" in ''|*[!0-9]*) die "--timeout takes whole seconds, not $tmo" ;; esac
case "$py" in */*|*\\*) py=$(abs "$py") ;; esac          # a bare name is looked up on PATH
case "$venv" in "~/"*) venv=$HOME/${venv#\~/} ;; esac
[ -z "$venv" ] || venv=$(abs "$venv")
[ -z "$tree" ] || tree=$(abs "$tree")
[ -z "$archive" ] || archive=$(abs "$archive")

suites="$*"
[ -n "$suites" ] || { if [ -n "$ci" ]; then suites=offline; else suites="$OFFLINE $LIVE"; fi; }
[ "$suites" != offline ] || suites=$OFFLINE

# a native Windows program reads C:/... paths, not Git Bash's /c/...
native() { if command -v cygpath >/dev/null 2>&1; then cygpath -m "$1"; else printf '%s\n' "$1"; fi; }

tmp=$(mktemp -d "${TMPDIR:-/tmp}/rp-suites.XXXXXX") || die "no temp folder"
cleanup() { [ -n "$keep" ] || rm -rf "$tmp"; }
trap cleanup EXIT
trap 'exit 130' INT TERM

if [ -n "$commit" ]; then
  sha=$(git -C "$here/.." rev-parse --verify --quiet "$commit^{commit}") || die "no commit $commit"
  mkdir "$tmp/tree" && git -C "$here/.." archive "$sha" | tar -x -C "$tmp/tree" || die "git archive $commit failed"
  tree=$tmp/tree
  what="commit $sha ($commit), unpacked into $tree"
elif [ -n "$archive" ]; then
  mkdir "$tmp/tree" && tar -xf "$archive" -C "$tmp/tree" || die "cannot unpack $archive"
  tree=$tmp/tree
  sha=$(git get-tar-commit-id < "$archive" 2>/dev/null)
  what="archive $archive (commit ${sha:-unknown: git get-tar-commit-id found none})"
else
  [ -n "$tree" ] || tree=$(cd "$here/.." && pwd)
  what=
fi
cd "$tree" || die "no tree at $tree"
[ -f scripts/readpage.py ] || die "$tree holds no scripts/readpage.py"
if [ -z "$what" ]; then
  if git rev-parse --is-inside-work-tree >/dev/null 2>&1 && [ -z "$(git rev-parse --show-cdup 2>/dev/null)" ] \
      && sha=$(git rev-parse HEAD 2>/dev/null); then
    changed=$(git status --porcelain 2>/dev/null | wc -l | tr -d ' ')
    what="checkout $(pwd) at $sha, $([ "$changed" = 0 ] && echo clean || echo "$changed paths differ from it (git status)")"
  else
    what="$(pwd) (not the top of a git checkout)"
  fi
fi

if [ -z "$py" ]; then
  for c in python3 python; do
    if "$c" -c "import sys" >/dev/null 2>&1; then py=$c; break; fi
  done
  [ -n "$py" ] || die "no python3 or python starts here: name one with --python"
else
  "$py" -c "import sys" >/dev/null 2>&1 || die "--python $py does not start"
fi
if [ -n "$venv" ]; then
  vpy=
  for c in "$venv/bin/python" "$venv/Scripts/python.exe"; do [ -x "$c" ] && { vpy=$c; break; }; done
  if [ -z "$vpy" ]; then
    echo "making the venv $venv from $py"
    "$py" -m venv "$venv" || die "cannot make the venv $venv"
    for c in "$venv/bin/python" "$venv/Scripts/python.exe"; do [ -x "$c" ] && { vpy=$c; break; }; done
    [ -n "$vpy" ] || die "the venv $venv has no Python"
  fi
  # a venv whose install failed once is given the engines again, not reused without them
  # shellcheck disable=SC2086
  if ! "$vpy" -c "import $(echo $MODS | tr ' ' ',')" >/dev/null 2>&1; then
    echo "installing CI's engines into $venv"
    # shellcheck disable=SC2086
    "$vpy" -m pip install --quiet --disable-pip-version-check $PIP || die "the engines did not install into $venv"
  fi
  py=$vpy
  PATH=$(dirname "$vpy"):$PATH
fi

export PYTHONDONTWRITEBYTECODE=1
# what a Python prints, without the CR a Windows one ends its lines with (`unset` of a name with a CR unsets nothing)
pyout() { "$py" "$@" | tr -d '\r'; }
# the paid readers' keys by the skill's own list (the tree's, else the runner's checkout's)
keys=$(pyout "$(native "$here/reader_keys.py")" "$(native "$tree/scripts/readpage.py")")
[ -n "$keys" ] || die "no reader key names (tools/reader_keys.py)"
# shellcheck disable=SC2086
unset READ_PAGE_DEBUG READ_PAGE_DEBUG_DIR $keys
for k in $keys; do eval "[ -z \"\${$k+set}\" ]" || die "$k is still set"; done
# the suites that print no count, whose exit code alone is their verdict: the tree's ci_install.NO_COUNT, which only
# a tree older than 276f2c8 has (office_fixtures); this checkout has none, and the lookup then finds nothing
NO_COUNT=
for d in "$tree/tools" "$here"; do
  NO_COUNT=$(pyout -c 'import sys; sys.path.insert(0, sys.argv[1]); import ci_install; print(" ".join(ci_install.NO_COUNT))' \
    "$(native "$d")" 2>/dev/null)
  [ -z "$NO_COUNT" ] || break
done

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

note() { printf '%s\n' "$*" >> "$summary"; printf '%s\n' "$*"; }
note "# tree: $what"
# shellcheck disable=SC2086
has=$(pyout -c 'import importlib, io, sys
out, sys.stdout, got = sys.stdout, io.StringIO(), []          # what an import prints is not the answer
for m in sys.argv[1:]:
    try:
        importlib.import_module(m)
        got.append(m)
    except Exception:
        pass
sys.stdout = out
print(" ".join(got))' $MODS 2>/dev/null)
lacks=
for m in $MODS; do case " $has " in *" $m "*) ;; *) lacks="$lacks $m" ;; esac; done
# shellcheck disable=SC2086
nhas=$(echo $has | wc -w | tr -d ' '); nall=$(echo $MODS | wc -w | tr -d ' ')
note "# $(pyout -c 'import sys; print("Python %d.%d.%d" % sys.version_info[:3])' 2>&1) ($py): imports $nhas of CI's $nall engines${lacks:+, not$lacks}"
[ "$nhas" != 0 ] || note "# WARNING: this Python imports none of CI's engines: the checks inside a suite's process that need one skip; --python names one that has them"
if [ -n "$ci" ]; then
  [ "$nwin" = 0 ] || dropped="$dropped ($nwin folders of Windows, /mnt/...)"
  note "# as CI: READ_PAGE_HOME=$READ_PAGE_HOME (not there); off PATH:${dropped:- nothing}"
fi

if [ -n "$setup" ]; then
  home=$tmp/home
  mkdir -p "$home" || die "cannot make $home"
  READ_PAGE_HOME=$(native "$home"); export READ_PAGE_HOME
  wait=${READ_PAGE_SETUP_WAIT:-3600}
  {
    echo "== readpage.py --setup into $READ_PAGE_HOME, followed for at most ${wait}s"
    t0=$(date +%s)
    READ_PAGE_SETUP_WAIT=$wait "$py" -X utf8 scripts/readpage.py --setup
    echo "rc=$? $(( $(date +%s) - t0 ))s"
    du -sh "$home"
    for d in envs python node npm browsers tessdata uv cache; do [ -e "$home/$d" ] && du -sh "$home/$d"; done
  } > "$out/setup.txt" 2>&1
  # the work runs detached: its state says whether it ended, and well; one still at work is stopped, tree and all,
  # before its home is removed
  state=$(pyout -c 'import json, os, signal, subprocess, sys, time
d = sys.argv[1]
try:
    with open(os.path.join(d, "setup.state"), encoding="utf-8") as fh:
        st = json.load(fh)
except (OSError, ValueError):
    st = {}
if st.get("done"):
    print("done, ok" if st.get("ok") else "done, not ok")
    sys.exit(0)
pid = int(st.get("pid") or 0)
if pid:
    if os.name == "nt":
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(pid)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        for kill in (lambda: os.killpg(pid, signal.SIGKILL), lambda: os.kill(pid, signal.SIGKILL)):
            try:
                kill()
            except OSError:
                pass
    time.sleep(2)
print("not done (%s), its work stopped" % (st.get("name") or "no state") if pid else "not started")' "$(native "$home")" 2>&1)
  note "# setup: $(grep '^rc=' "$out/setup.txt" | tail -n 1), $state (OUT/setup.txt)"
  [ "$state" = "done, ok" ] || die "the setup did not end well: $state; no suite ran (OUT/setup.txt)"
fi

"$py" -X utf8 scripts/readpage.py --caps > "$out/caps.json" 2>&1
note "# --caps (the reads a suite starts as a process): $(pyout -c 'import json, sys
try:
    with open(sys.argv[1], encoding="utf-8") as fh:
        c = json.load(fh)
except (OSError, ValueError):
    print("no answer (OUT/caps.json)")
    sys.exit(0)
e = c.get("env") or {}
ci = set(sys.argv[2:])
libs = [k for k, v in sorted((c.get("libs") or {}).items()) if v and k not in ci]
progs = [k for k, v in sorted((c.get("cli") or {}).items()) if v and k != "curl"]
print(("the environment, Python %s (%s)" % (c.get("python"), e.get("python")) if e.get("used")
       else "no environment (%s), Python %s" % (e.get("why"), c.get("python")))
      + "; libs beyond the offline job engines: " + (" ".join(libs) or "none")
      + "; programs, which the offline job installs none of: " + (" ".join(progs) or "none"))' \
  "$(native "$out/caps.json")" $PIP $MODS 2>&1 | tail -n 1)"

bad=
if [ -n "$nohome" ] && [ -e "$nohome" ]; then        # before any suite: the runner's own --caps made it
  bad="--caps made READ_PAGE_HOME, so the pass was not without an environment"
  rm -rf "$nohome"
fi
bound=
if [ "$tmo" != 0 ] && timeout --version >/dev/null 2>&1; then bound=$tmo; fi
skipped=0 ran=0
for s in $suites; do
  ran=$((ran + 1))
  t0=$(date +%s)
  if [ ! -f "tests/$s.py" ]; then
    note "$s rc=- 0s skipped=0 | no tests/$s.py"
    bad="${bad:+$bad, }$s (no tests/$s.py)"
    continue
  fi
  log=$out/$s.log
  if [ -n "$bound" ]; then
    timeout "$bound" "$py" -X utf8 "tests/$s.py" > "$log" 2>&1
  else
    "$py" -X utf8 "tests/$s.py" > "$log" 2>&1
  fi
  rc=$?
  last=$(grep -v '^[[:space:]]*$' "$log" | tail -n 1 | cut -c1-160)
  k=$(grep -c '^SKIP' "$log")
  skipped=$((skipped + k))
  count=$(grep -E '^[0-9]+ ok, [0-9]+ failed' "$log" | tail -n 1)
  okn=$(printf '%s\n' "$count" | sed -n 's/^\([0-9]*\) ok, \([0-9]*\) failed.*/\1/p')
  fn=$(printf '%s\n' "$count" | sed -n 's/^\([0-9]*\) ok, \([0-9]*\) failed.*/\2/p')
  why=
  if [ "$rc" != 0 ]; then
    why="rc=$rc"
    [ "$rc" != 124 ] || [ -z "$bound" ] || why="timed out after ${bound}s"
    [ -z "$fn" ] || [ "$fn" = 0 ] || why="$why, $fn failed"
  elif [ -z "$count" ]; then
    case " $NO_COUNT " in *" $s "*) ;; *) why="no count line" ;; esac
  elif [ "$fn" != 0 ]; then
    why="$fn failed"
  elif [ "$okn" = 0 ]; then
    why="nothing checked (0 ok)"
  fi
  if [ -n "$nohome" ] && [ -e "$nohome" ]; then
    # this suite made the folder that --ci keeps out: say which, and take it away so that the next one is judged alone
    made=$(ls -A "$nohome" 2>/dev/null | head -n 5 | tr '\n' ' ')
    why="${why:+$why; }made READ_PAGE_HOME${made:+ ($made)}, so it was not without an environment"
    rm -rf "$nohome"
  fi
  [ -z "$why" ] || bad="${bad:+$bad, }$s ($why)"
  note "$s rc=$rc $(( $(date +%s) - t0 ))s skipped=$k | $last"
done
if [ -z "$bad" ]; then
  note "GREEN: $ran suites; skipped checks: $skipped"
  exit 0
fi
note "NOT GREEN: $bad; skipped checks: $skipped"
exit 1
