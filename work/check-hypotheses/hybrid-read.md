# The hybrid read: its form, what was measured for it, what is owed

The evidence of hypothesis 4 (`hypotheses.md`). The window read that it comes from, and why that one was turned down:
`docs/documents.md`, A PDF read window by window. A detached helper was tried on GitHub's runners on the branch
`ci-detach`.

**The window read**, measured on 2026-12-01 against the read of every page, on six text PDFs, a fast machine, an E-core
profile and an emulated Celeron: the first answer came 1.4 to 6.4 times sooner (IRENA's statistics on the Celeron 16.9
-> 3.6 s), but `content.md` then held 1 of GPT-3's 44 tables, lines moved as pages were laid out, and a read to the end
took 2 to 4 times as long (GPT-3 30 -> 118 s, IRENA 40 -> 134 s): each continuation started the layout model again (1.1
to 2.7 s). Laying out 3 s ahead after an answer won much of it back on the fast machine and next to none on the Celeron;
with 3 s of its own a read to the end was sooner there on three PDFs and slower on two.

**The hybrid read**, the form the window read's measurements point to: the first answer lays out its own window and
prints only what is final - its lines and `next: line k`, no total; an outline row past the laid-out pages carries its
page, not a line (`p.18  ## 13. Yield by variety`), with a line saying how to jump (`--from "13. Yield by variety"`) -
while a helper lays out the rest as the read of every page does and publishes `content.md` once, whole, the same bytes.
Measured for it on 2026-12-01:

- **A helper outlives its command.** Started with no inherited handles, in a process group or session of its own, it
  lived on while the command returned at once, in Git Bash, PowerShell, cmd, WSL's bash and a headless Claude Code
  agent's shell (past the agent's own end), and on GitHub's Linux, macOS and Windows runners, 3 of 3 each. Not tried:
  goose, Cline, Codex's sandbox, Cursor, a container; where a harness kills a command's children, the next call does
  the work itself. A read that stays on after its answer cannot work: a shell tool waits for the command's output to
  close.
- **How long a helper has.** After an answer, a Haiku agent's next tool call came 1.8 to 2.2 s later at the median
  (100 calls of 270 sandboxed runs), its own read of `content.md` 3.2 to 3.5 s later, over MCP 1.4 to 1.6 s. The
  rest of GPT-3's tables takes 4.5 s more on a fast machine and 10 s or more on the Celeron: an agent that asks the
  skill again can be made to wait, one that opens the file early itself is the one hole, and an agent with MCP alone
  has none.
- **The file while it is not whole.** 44 sandboxed Haiku agents, two made PDFs of 19 pages with the asked cell on page
  17 or 18, the file held back 8 or 20 s: none left the skill, whether the first answer named the file as today, named
  no file until it was whole, or named a stub. A stub is out all the same: agents wasted reads on it or never saw it
  (`docs/answer.md`, The lines around the text). Naming no file cost a wait inside a call that does
  work. The one failure in each of the two new arms had one cause: a sandbox refused the agent's `grep`, it took
  that for every command refused, and never ran the one under `next:`. A first answer that names no file needs
  `--json` to wait too (of 16 agents, 2 looked for the folder through it and 1 by a guessed path), the command
  under `next:` enough alone, and a line saying the files come with the next answer (not tested).
- **What it would not do.** Write a table later into the lines its plain text held: no page of 219 laid out in 40 PDFs
  needs more lines than its plain text, but the rest of each range would be blank, 86 % of IRENA's `content.md` and 41 %
  of GPT-3's. Reserve a scan's lines ahead (`work/ocr-reading/plans.md`, Reading a scan past its third page): a scan's
  pages would be appended in order instead. Put a picture's text under its marker, which added 2 to 42 lines: a file
  beside the picture moves none.

Owed before a helper is switched on, for the CLI and for MCP: tests that every printed answer is wholly laid
out, that no printed line number goes stale, and that the final `content.md` is byte for byte the read of every
page's; agent rounds on jumping from an outline row with no line number, and in a sandbox that allows the skill's
command alone. A helper that outlives its read reverses the rule that no worker of a read does (one left behind
crashed the interpreter's exit on Windows). Over MCP
the server would keep the read's child until its piece is done, the child dying with the server.
