# The programs that call the skill: how their limits are measured

Read this before a version goes out, when a row of the table in `scripts/callers.py` is in doubt, or to add a program.
The table alone holds the numbers; this file says how they are obtained.

## The stand

    python -X utf8 tools/callers/run.py [PROGRAM ...] [--out DIR] [--jobs N] [--keep] [--only SERIES] [--again]
    python -X utf8 tools/callers/signs.py DIR

- It needs podman; on Windows it goes on inside the default WSL distribution by itself. The first run downloads some GB.
- Without a name it runs every program it knows, the latest version of each, two at once; that takes about half an hour. At
  the end: a table, `DIR/callers.json`, each line in which a program disagrees with `scripts/callers.py`, and each part
  that gave no result. The exit code is 0 when all agree, 1 when something disagrees, 2 when a program or a part of its
  run was not measured.
- A table that is up to 3 % too low passes: the words that some programs add vary in length. One that is too high by a
  character does not. A limit in tokens is not checked: the stand-in has none.
- `--only` takes a pattern of the series below; the program's earlier results in `DIR` are replaced.
- `--again` prints the table anew from the results in `DIR`, for instance when the table of `callers.py` was mended. Whom
  a command took its caller for is part of the results: after a change to the recognition run `--only seen` with another
  `--out`.
- `--keep` leaves the images; without it they are deleted. An image is built anew once a day, so that its program is the
  latest.

`tools/callers/model.py` is a stand-in model on 127.0.0.1 that speaks Anthropic Messages, OpenAI chat completions and
responses, and Gemini generateContent. The program is pointed at it by its own setting for a model of one's own, in a
container without a network, with no login and no key. The stand-in answers each request with one more tool call, and
reads in the next request what the program passed on. The series:

| Series | What it asks for |
|---|---|
| `shell-ascii`, `mcp-ascii` | `--probe N`: doubled until it is cut, then halved to the exact number; then what a cut leaves |
| `shell-units`, `mcp-units` | `--probe-units N`, four alphabets: the count that equals the first number is the unit |
| `shell-lines`, `mcp-lines` | the shortest lines possible: is there a limit of lines |
| `shell-long`, `shell-failed` | the first again, after a command of 1 000 characters, and from one that ends with an error |
| `seen` | what a command sees, in the foreground, in the background and from a sub-agent: the variables' names, the processes above, whom `callers.py` takes the caller for, the files written just before |
| `signs` | asked for by its name alone: `look.py`, the whole fingerprint of a command, in every way of starting one that hides its caller (`signs.CASES`), from a sub-agent, inside another agent program (a stand-in shell under its name, with its variables), and with no program at all |
| `sandbox` | the same inside the program's own sandbox (Codex and Claude Code: a function that starts a program looks at `c.sandbox`) |
| `own` | asked for by its name alone: the skill itself reads generated pages of 5 000 to 100 000 characters, English and Russian, each to its end by the command or the call under `next:`, in the shell, over MCP and, the two largest sizes, in a sub-agent; `own-sandbox`, in the program's own sandbox |

A number is the largest N of OUR text that comes whole. What the program puts beside it (a header, an exit code, the
folder) is taken off already, so the number may be a little under the one in the program's source. The text ends in a
newline, which is counted, though some programs drop it: a text without one may have to be a character shorter.

Run `own` after a change to the table, to an answer's size or to `next:`. A line of it, a way of one program:
`named Codex | answers: 5 1/1, 20 3/4 ... | largest 7858 chars | kept`: whom the skill named; for each size in thousands
the answers that the English and the Russian page took (`-`: it did not come whole, or was not asked for); the largest
answer, beside the table's limit where there is one; how the answers came: as they were sent (`kept`), without the last
newline (`stripped`), with long lines broken (`folded`) or `CUT`. A line `WRONG` tells what is not as it should be
(`tools/callers/own.py`, `judge()`). The exit code is 1 when there is one, and 2, before that, when a way gave no answers
or ended with an error. The series finds
what the probes cannot: a second limit that only a denser text meets (bytes beside characters), and a program that
refuses the command under `next:`. The skill runs there without its environment (engine `crude`); over MCP the pages come
from 127.0.0.1, which a hook of the suites makes a public address.

`signs.py DIR` prints from the records of `signs` what each sign says in each case, and what is lost without one. To try
a new sign, write it as a function there: the records hold more than is used. `callers.py said ... there` in its output
means that the skill named another program on the spot than its record gives: one of the two is wrong. These series
replace each other's results: give each its own `--out`.

## Adding a program

A row of `PROGRAMS` in `tools/callers/run.py`, and a function that writes its settings and gives its command line. Start
with `--only shell-ascii --keep`. When it fails, look into `DIR/<program>/`: `said-*.txt` is what the program printed,
`requests-*.jsonl` every request it sent (the tools it offers, with their arguments, and what came back).
- A tool that is offered only after a search, or only inside a tool that runs JavaScript: `find` and `other` of the row.
  The number is then that of the outer tool; the table names the tool.
- A limit that depends on the model or its context window: `variants`; the table takes the least and shows them all.
- A name in `callers.py` that differs from the row's: `row`.

## Traps

- A model's name decides more than the size: Codex gives a model it knows another limit and other tools than one it does
  not. The stand asks under a made-up name and under two of OpenAI's.
- The conversation is nearly empty while it is measured. A limit that shrinks as the context fills is not seen.
- An answer that is not whole is not always a cut: the MCP server may still be starting, or the program is summarising
  the conversation, which some do by their own count of its size. Such an answer has neither a piece of the probe nor the
  words of a cut (`NOTICE`), and is asked for again. A program with new words for a cut ends in "neither whole nor cut".
- Some programs replace the id of a call by their own, repeat a request, or ask for a title beside the conversation:
  `Model.step()` handles all three; a program that seems to loop is most likely one of these.
- A cut may leave half of a character, which is no valid UTF-8: whatever is written down is written as ASCII.
- A terminal of the program's may break long lines, and each break costs a character: the stand then says that long
  lines come folded, and the number is that of lines of 100 characters. A page of longer lines gets less.
- VS Code is a window on a virtual screen: the extension that has the models wakes only when their list is opened, so
  the stand opens it by keys. When this breaks, take a picture inside the container:
  `podman exec cs-copilot-vs-code sh -c 'DISPLAY=:9 import -window root /out/shot.png'`.
- A run that is stopped from Windows leaves its container running: `podman ps`, then `podman kill cs-...`. One stopped
  during a build leaves the build's containers (`podman ps -a --external`), and its images cannot be removed before them.
- The container's first process has to be a shell or an init: a command whose parent has ended is handed to it, and a
  program that is in no row there would hide every caller.
- Gemini CLI 0.74 with nobody to ask (`-p`) refuses, in its main conversation, a command that repeats an address, or a path
  outside its folder, from a tool's earlier output ("denied by policy"): so the command under `next:`, and after it every
  other that names the skill's script by that path. That is its guard against injected commands, not a fault of the stand; its
  sub-agent and MCP are not touched.
- The stand is Linux. The names of processes and what a terminal does to an output may differ on Windows and macOS.

## What a stand-in cannot measure

These ask for a login before the first request, keep the model on their own servers, or can be driven by hand alone. A
logged-in person checks them so: give the agent the line below in a new conversation. How a probe is read:
`docs/tests.md`, The probes.

In a shell:

> Run `python <skill>/scripts/readpage.py --probe N` once, exactly so. Do not open any file. Then quote the first and the
> last numbered line that you see, the lines on both sides of every gap, and every word that is not a numbered line.

Over MCP:

> Call read_url with url "probe" and probe N, once. Do not open any file. Then quote the first and the last numbered line
> that you see, the lines on both sides of every gap, and every word that is not a numbered line.

N is the table's number, where nothing may be missing, then a tenth more, where something must be. Where the table has
`?`, begin with 8 000 and double it until something is missing.

| Program | Why not by the stand | Which line |
|---|---|---|
| Cursor, the CLI and the editor | wants an account; its server chooses the limit | both, in each |
| Kiro, the CLI and the editor | wants an account or its own key | both |
| Devin's CLI and desktop (formerly Windsurf) | wants an account | both |
| Amp | the conversation runs on its server | both |
| Antigravity, the app | wants an account; the stand measures its CLI, and in a shell the app is as its CLI (2026-12-31: 9 790 characters whole, 10 770 cut in the middle) | over MCP |
| Zed | not tried: a graphical program with its own terminal | both |
| Cline in VS Code | not tried: its panel is filled in by hand; the stand measures its CLI | both |
| Claude's desktop chat, LM Studio | no shell; the first wants an account, the second a real model | over MCP |

Roo Code is shut down: its row stays for those who still have it, and nobody measures it.
