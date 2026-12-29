# One answer as large as the calling program passes on

Item `caller-size` of `ROADMAP.md`. You are in charge of the whole piece: the stand that measures, the file about the
programs, the size of an answer, its texts, its tests. You work on the branch `caller-size` in a checkout of your own
and commit there; the lead merges.

## What it is for

One answer holds 7 900 characters today, the smallest output that any agent program passes on whole. Claude Code passes
30 000 bytes. On 247 pages of real research 36 % fit into one answer of today's size and 79 % into 28 000 characters; a
page read whole takes 3.8 answers on average, and 1.5 at that size. An agent that researches reads pages whole.

What is known about the programs: `harness-limits/report.md` beside this file, with its `sources/`. Read it whole.

## Decided by the developer (2026-12-29)

1. **One file about the calling programs**, apart from the main code: a table on top, the code that recognises below it.
   In a row: the program, by what it is recognised, its limit for a command's output and for a tool's result over MCP in
   the unit that the program counts, when and how that was checked. They want to be able to read and correct the table by
   itself, without the code. It is not joined with the project's other parameters.
2. **Every program we know has a row**, one whose limit is the default too: then the skill does not advise a greater size
   where it knows that there is none.
3. **Any sign that works for a program may be used**, each program its own: the variables it sets; who started us (the
   chain of parent processes: tried on Windows, 7-12 ms, it names the nearest program from two shells and is not fooled
   by inherited variables; it breaks when the command runs detached); the name a client gives over MCP. Signs that
   contradict each other: the safe size.
   **Made wider by the developer the same day**: "one has to find tricks in general, by which more harnesses can be
   determined with confidence where there is no obvious way" (a file written at a command's start was only an invented
   example). So recognising is a search of its own. The nearest parent with its own variable is a floor. It is needed
   where a program sets no variable of its own: Cline's CLI and JetBrains, Droid, Aider, Devin inside another program,
   Zed, Codex's app, an IDE's agent against the user's own terminal in the same IDE.
   - Tried by the lead in Claude Code on Windows, each held where variables fail (detached, piped, `env -i`): the parent
     shell's own command line holds the wrapper the program puts round a command (`shell-snapshots/snapshot-bash-...`,
     `$__claudeCodeScript`), never inherited, 1-2 ms; where our output goes (stdout or stderr is the file
     `.../claude/.../tasks/<id>.output`; who made the pipe), 0.3 ms, on Linux `/proc/self/fd/1` and the holder of the
     pipe's other end.
   - To try: PATH entries put in front; the set of PAGER, GIT_PAGER, TERM, NO_COLOR, GIT_EDITOR, COLUMNS, TMPDIR,
     ZDOTDIR, BASH_ENV as a fingerprint; `__CFBundleIdentifier` and the responsible process on macOS; the systemd scope
     in `/proc/self/cgroup`; the exe's path, version data, package name; the command line of a node or python parent;
     the sandbox; the terminal's size; process group, job, console list; the script's path as the agent wrote it; over
     MCP the server's parent and the maker of its stdin, the capabilities, protocol version, form of ids, `_meta`, order
     of the first requests, a name in the `env` of the program's own MCP config; names and dates of a known file.
   - Method: the stand records the whole fingerprint in each program and in a plain terminal; each difference is a
     candidate; then a matrix, programs x signs, with the hard cases (one program inside another, a sub-agent,
     background, a sandbox, the user's own terminal in the same IDE). A sign is taken only if it fires in its own
     program and nowhere else. The report says how many programs are recognised for certain by variables alone and how
     many with the tricks, and for each left out what was tried.
   - Limits: some 20 ms in all, never raises, no walk through folders, names and dates of others' files only, never
     what they hold. A program's signs stand in its row, readable without the code.
   - Not to be built, only weighed and brought to the lead: (a) an unknown program measured once on this machine by
     `--probe`, asked for by our own answer, its limit remembered for "the same program as last time"; (b) the agent is
     asked to name the program it runs in.
4. **The pieces**: a page that fits into the program's limit comes whole in the first answer. A longer one: a moderate
   first piece with the outline, then, if the agent reads on, the largest pieces the program passes.
5. **The flag**: a known program is not told of `--chars`, neither in the answer nor in the texts; the command under
   `next:` goes without it. An unknown program is told, where it matters, that the size can be raised. The flag stays for
   an answer that came back cut.
6. **The limits are checked by real runs** where what is known is old, thin or disputed; a fresh official document or the
   program's own source is enough for the rest. Programs may be installed for that. They are checked again before each
   version goes out.

## Open

- **The first piece of a page that does not fit: settled, 7 900 characters** (the lead's figures, 2026-12-29: 52 questions
  and 12 whole-page questions twice, Sonnet and Haiku, 7 900 against 23 000). One line of the reason in the code, the
  table in `docs/answer.md`:
  - page of 7 900-23 000 characters, one-fact questions: Sonnet 2.68 -> 2.27 calls, 29.8k -> 26.9k tokens, $ +9 %; Haiku
    3.00 -> 2.27 calls, 38.7k -> 29.6k tokens, $ -8 %. Whole-page questions: Sonnet 2.25 -> 2.00 calls, tokens -10 %,
    $ -1 %; Haiku 3.08 -> 2.00 calls, tokens -33 %, $ -12 %.
  - page over 23 000: Sonnet 3.52 -> 3.12 calls, the same tokens, $ +19 %; Haiku 3.80 -> 3.73 calls, tokens +23 %, $ +32 %.
  - right answers: no difference that could be told from chance. No size between the two was tried.
- **Two finds of the same runs, to settle here**: (1) a GitHub issue page of 8.5 KB came as 3 680 characters and a `next:`
  for the other 5 500, though the window is 7 900: why, and how often is a first piece under some 70 % of the window with
  text left? (2) 11 runs of 208 asked for `--chars 200` ... `3000` first, only to have the file saved, and got 7 000: can
  a small value be honoured without breaking the reason of `CHARS_MIN`? If not, leave it and say why.
- Ask before: a new file beside that one in `scripts/` (some programs list every file of a skill's folder to the model),
  a new promise in `README.md`, a rule of `CLAUDE.md`. The rule "It is not fitted to one program or one machine" needs new
  wording for this work: propose it in your report, the developer decides.

## What else belongs to it

- **A fault that is there today**: `--chars C` lets an answer have C x 1.26 bytes, and Claude Code's 30 000 are bytes. An
  answer asked at `--chars 30000` goes to a file and the model sees 2 KB; `SKILL.md` tells an agent to raise the size "to
  your tool's output limit", and in a test with agents a strong model asked for 30 000 three times in 61 reads. An answer
  never passes the limit of a known program in its own unit; for an unknown one C bounds the bytes as well.
- **A stand that measures a program**, for the table to be checked again before each version with one command: a stand-in
  model on this machine that speaks what the programs speak (Anthropic, OpenAI chat and responses, Gemini) and asks the
  program to run `readpage.py --probe N` in its shell and over MCP; then it records what came back in the next request:
  how much, cut where, in which unit; the variables' names; the chain of parents; `clientInfo`; which files the program
  wrote in the moment before the command started (that answers point 3's question for each program by observation). In
  containers of WSL Debian, no login, no key. The report has shown that this works for several programs. A program that
  allows no stand-in model is told as such, with how else its limit was checked; what only a logged-in person can measure
  goes into a short list for the developer, one line to paste for each.
- **The texts**: the numbers for the programs in `references/answer.md`, `README.md`, `docs/answer.md` (which says that
  the skill does not try to detect its harness), `docs/deadline.md`, the docstring of `scripts/answer.py`,
  `docs/agent-tests.md`; `SKILL.md`'s and the MCP server's advice on the size, shorter than today; `docs/adding.md`: how a
  program is added; `docs/release.md`: the check before a version; `docs/mcp.md`: what differs there; `CHANGELOG.md`.

## Tricky places

- **The suites and the tests with agents run inside Claude Code**: without care the recognition changes what every suite
  sees. A test hook (`READ_PAGE_TEST_*`) fixes the program, `tests/harness.py` sets it to "none known" for all, and the
  recognising has a suite of its own that fakes each sign.
- An unmarked program started inside a marked one; a marked one inside another; a sub-agent; a command run in the
  background or in a container, where the chain ends early; Windows, Linux and macOS each have their own way to the
  chain (macOS cannot be tried here: CI has Macs, but few).
- It never raises, never waits, costs at most some 20 ms, reads no file's content that is another program's, and says
  nothing in the answer about who was recognised beyond what the agent needs. The debug log may say it.
- MCP: the server learns the name at `initialize`; its own environment says nothing reliable about the client. The tool's
  descriptions are given after that, so a known client need not read about `chars`.
- `next:` must give the same pieces when an agent runs it later from another program.
- No line of `content.md` moves (`ARCHITECTURE.md`, What the skill promises).
- Python 3.8, the standard library alone, nothing in `scripts/` that needs `tools/` or `tests/`.

## How it is judged

- The stand's table: for each program that could be run, the largest answer that comes whole, and that ours is under it.
- A read in Claude Code (command line, a sub-agent, over MCP) of pages of 5 000, 20 000, 28 000 and 100 000 characters,
  in English and in Russian: what arrives, whole or not.
- The suites that the change touches, the lint, and a review by a separate Opus agent before you report; fixes that
  change behaviour are reviewed once more.

The report: `report.md` here, short; with ready lines for `ARCHITECTURE.md` (the mechanism), and for the lead what the
developer has to decide. Your state: `state.md` here. The repository is public: nothing personal in it, no paths of this
machine, no names of accounts.
