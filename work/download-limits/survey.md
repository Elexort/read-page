# What `--download` lifts today

From a survey of the code at 74c2bb9. Nothing here was run but where it says so.

- **Lifted by hand** (`budget.unlimited()`): five places, all of documents, OCR and tables. HTTP and the pictures lift
  theirs by the flag itself.
- **Kept**: every other step, for `budget.cap()` gives the step's own seconds when there is no deadline: yt-dlp 20 s,
  OCR 30 s a page, `pdftotext` and defuddle 10 s, the archive, the readers, the browser.
- **What is said**: "no size and no time limit", or the like, in about ten files: SKILL.md (twice), README.md (twice),
  `references/answer.md` (three times), `references/documents.md`, `references/video.md`, the MCP tool's own text
  (`mcp_server.py`, twice), `--help`, three lines of advice in `readpage.py`, `docs/mcp.md`. The thought behind it was
  that what an agent chooses to pull is not the skill's to cap. What the code does, that most steps keep their bound, is
  written in `docs/deadline.md` alone; of the rest README says in one place that the `curl` program ends at 120 s.

**The faults, to be mended whatever is chosen** (read in the code):
- A download through the `curl` program ends at 120 s. `_fetch_once()` calls `run(cmd, cwd=stage)`, whose default is
  120 s, after which the tree is killed, though `--download` promises no limit. `curl` does it where there is no
  `curl_cffi`, for an internal host, and after every fingerprint was refused. What arrived is lost, its `.part` left
  behind. The mend: a very long bound or the speed floor that curl_cffi has, not "none".
- urllib ends a download after 10 s of silence (`_fetch_urllib()`).

**The choice, open with the maintainer**:
- (a) It lifts what exists for the 55 s deadline and for size; each step keeps its guard against a program that hangs.
  The sentence in those files is then rewritten.
- (b) It lifts everything, as the texts say; a hung program then holds the read for ever.

**The agent's own limit.** `--download` has no time limit, and nothing tells the agent to give its command more time:
a harness that ends a command at 2 minutes ends a large download in its middle. A wording for SKILL.md or the advice,
measured on agents.

**Seen beside it**: the maintainer's private notes.
