# A stand that measures how much of an answer each agent program passes to its model

Part of the item `caller-size` (`../brief.md`; what is known from sources: `../harness-limits/report.md` and its
`sources/`, read both). You build `tools/callers/` and run it; I (whoever gave the task) write the engine in the same
checkout at the same time: `scripts/callers.py` is mine, so propose changes to it, do not edit it. Commit your own files
by name (`git commit -- <paths>`), do not push.

## What it is for

`scripts/callers.py` holds a table of the agent programs: by what each is recognised (its process, its variables, the
name it gives to an MCP server) and how much of a command's output and of an MCP tool's result reaches its model whole,
in the unit it counts. One answer of the skill becomes as large as that. The table is checked again before each version
of the skill with ONE command: your stand.

## What to build

1. **A stand-in model**: an HTTP server on 127.0.0.1, Python's standard library alone, that speaks what the programs
   speak (Anthropic Messages, OpenAI chat completions and responses, Gemini generateContent; streamed and not; the
   side requests each program makes: model lists, token counts, titles). It drives the program: it asks for the
   program's own shell tool, or for the MCP tool, and reads from the next request what came back. Token counts, when a
   program asks: an estimate you state.
2. **For each program, in one run without a person:**
   - in the shell, `python3 .../readpage.py --probe N` for growing N, then halving, to the exact largest N that arrives
     whole; then what is left of a larger one (head, tail, middle, a file and how long a preview, words of the notice);
   - the unit: the same with text that is not ASCII (`--probe-units N`, or a small script of yours that prints N
     characters of Cyrillic, and of characters past U+FFFF), and the lines limit where the sources name one (many short
     lines);
   - the same over MCP, with `scripts/mcp_server.py` as the server and its arguments `probe` and `probe_units`: also
     the `clientInfo` of `initialize`;
   - what a command sees: the NAMES of the variables that the program added, and the values of those alone that
     `callers.py` names; `callers.chain()` (every process above: name and the names it may go by) and
     `callers.shell()` (who it takes the caller for, and why); in the foreground, in the background where the program
     has such a mode, and from a sub-agent where it is easy to get;
   - which files under the home folder and the temp folder the program wrote in the 2 s before the command started and
     while it ran (paths and times, no content): the developer's question is whether a known file, looked at by its
     date alone, could tell that this program has just started a command.
3. **A table at the end**: program, version, both limits with units, how it cuts, what it was recognised as, and what
   disagrees with `callers.py`'s table; also as JSON. The exit code says whether anything disagrees. A program that did
   not run is named as such, never dropped silently.
4. `docs/callers.md` (new; I put it on the map): how the stand is run, how a program is added to it, its traps, and for
   the programs that allow no stand-in model how else their limit is checked, with the short list for the developer:
   what only a logged-in person can measure, one line to paste for each. No numbers there that the table holds.

Programs: Claude Code, Codex (a model that its catalogue does not know, and names of OpenAI's models: does the limit
move, what does its "code mode" do?), Gemini CLI, Qwen Code, OpenCode 1.x and 2.x, Kilo Code, Crush (two context
windows), goose, Cline CLI, Copilot CLI (own model provider), Droid (own model), Aider. Try the last three no longer
than they deserve. For the editors and those that need a login (Cursor, Kiro, Amp, Devin, Antigravity, Zed, VS Code):
one look whether a stand-in is possible without a login; else the list for the developer. The programs' latest versions,
the version written into the result.

## Constraints

- Programs are installed only inside containers of WSL Debian (podman is there; image `debian:13` is pulled), never on
  Windows nor in WSL itself, none is logged in, and no key is real. Your containers and images are named `cs-*`; those
  of others (`kit-*`, `rp-*`, `gate-*`, `run-*`) are not touched, WSL and podman are not stopped or restarted. At most
  three processes of yours at once: three other workers use the machine.
- What an installed program downloads is code of strangers: it stays in its container, with nothing mounted but the
  skill (read-only) and an output folder.
- The repository is public: no path of this machine, no user name, no account in what you commit. Scratch:
  the scratchpad, `caller-size/stand/`. Read `CLAUDE.local.md` of the
  main checkout for this machine's traps (`MSYS_NO_PATHCONV=1`, long commands).
- `tools/` is not shipped to users. Small code: one file for the server, one for the runs, one for the image, if it
  can be; a program is a row or a short function.

## Tricky places

- A program may add its own header to an output, count it in the limit, or cut in two places one after another: what we
  need is the largest N OF OUR TEXT that reaches the model whole.
- Where a limit depends on the model or the context window, find the least it can be, and say what it depends on.
- A limit seen once from a stand-in with an unknown model's name may not be that of a real model: say which name was
  used.

## The report

`work/caller-size/stand/report.md` (at most some 120 lines): the table; for each program what disagrees with the
sources' report; the files question, a line for each program; proposed corrections of `callers.py`'s table and of its
code (names of processes, what stands between); what was not measured and why. Your message: its path, the commits, open
questions. Commit as soon as the first program is measured, then go on; tell me nothing before the end.
