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
   by inherited variables; it breaks when the command runs detached); the name a client gives over MCP; a file that a
   program is known to write at the moment it starts a command, if there is such a file (they have the date of one known
   file in mind, not a walk through folders); other hooks you find. Signs that contradict each other: the safe size.
4. **The pieces**: a page that fits into the program's limit comes whole in the first answer. A longer one: a moderate
   first piece with the outline, then, if the agent reads on, the largest pieces the program passes.
5. **The flag**: a known program is not told of `--chars`, neither in the answer nor in the texts; the command under
   `next:` goes without it. An unknown program is told, where it matters, that the size can be raised. The flag stays for
   an answer that came back cut.
6. **The limits are checked by real runs** where what is known is old, thin or disputed; a fresh official document or the
   program's own source is enough for the rest. Programs may be installed for that. They are checked again before each
   version goes out.

## Open

- **How large the first piece of a long page is.** It is being measured elsewhere (right answers, tokens and turns at
  7 900 against 23 000); the lead sends the figures. Until then keep it one number in one place.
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
