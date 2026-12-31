# Brief: a page that does not open has a way on (the last piece before 0.6.0)

You are in charge of the whole piece: worktree `.claude/worktrees/walled-pages`, branch `walled-pages`, cut from `dev`.
The version 0.6.0 goes out as soon as it is accepted, so begin with what is surest and tell at once if one of the three
parts turns out to hold the others up: it can be left out. `dev` is not pushed before the version (`docs/release.md`,
A version that closes vulnerabilities): push nothing.

Read first: `docs/statuses.md` (new), `docs/fetching.md` (Readers, The archive, Discussions),
`work/statuses-and-walls/defects-and-ideas.md`. Since the documents you were given were written: `archive_answer()` is the
shared way in which a page that is gone comes from the archive in the same read; `over_wall()`, `robot_check()`,
`signin_given()` are the rules for a reader's copy and a wall.

## 1. A walled page from the web archive, in the same read

Decided by the developer on 2026-12-31:
- Where a call lets outside services have the address, and HTTP, the browser and the readers have all failed at a wall,
  the read goes on to the archive by itself. Not for a paywalled page, not for one that asks for a sign-in, not for an
  address that is private or looks as if it carried a secret.
- **The answer says it outright: the original did not open and why, this is the archive's copy, of such a date.** In the
  first line, in `url:` and in `advice:`, as today for a page that is gone (`https://groq.com/pricing`: "archive copy of
  2026-08-04"; "the text is the archive's copy of the address asked"; "the live page is gone (...); this text is the
  wayback archive copy of 2026-08-04"). Say the copy's age beside its date, here and for a page that is gone: a weak model
  does not know today's date, and a copy may be five years old.
- The live page, by the browser or a reader, goes before any copy of the archive.

Yours to decide: where it stands in the order, what is asked side by side. A read has 55 s; at a wall the browser takes up to
27, the readers 12, the archive up to 20: once the address may leave, the archive can be asked while the readers are at
work. Without `--allow-external` nothing changes but the advice, which may name the archive beside the readers.

Easy to go wrong: a copy that is itself a wall, a sign-in form, the archive's own page or a stub (six copies of six sites
read `ok` once with the same 203 words); a copy of the site's home page; the seconds of a page that stays shut.

Measure: the 42 walled addresses of `local/browser-step/walls42.jsonl` (public pages whose text is known; "read" = half of
the known words or more), before and after: today HTTP and the browser read 16, with the free readers 28; with the archive
33 are expected. Give the seconds of each before and after, those that stay shut among them. Twenty ordinary pages: no
request goes to the archive, nothing changes.

## 2. One rule for every site: the slash at an address's end

The developer's idea, of the same day: where a page did not open, the same address is tried once more with a slash at its
end. What is known: `pypi.org/project/NAME` is a check for robots at every project, and reads whole with its slash; of 29
other walled addresses none opens by a slash more or less. Not measured: pages that are "not found" (404, 410): some hosts
answer so to one form of an address and give the page at the other.

First measure what the rule would give and cost, each way apart (a slash added, a slash taken away; a wall, a "not found"):
- how often it matters: some 300 saved pages of different hosts that read well, each asked by HTTP alone in its other form;
- what it could spoil: addresses that fail, asked in their other form: how many open, and is it the same page.
Then build what gains something and nothing else: one more request, after HTTP's wall or "not found" and before the browser
and anyone else; its answer is taken only when it is a page read whole (no wall, no "not found" in its words, not the
site's home page). Not where the last part of the path has a file's extension. `url:` says which address the text is from.
A page that is gone still goes to the archive by the address that was asked.

## 3. A discussion of which the text holds a part says so

A Reddit thread through the browser is `ok` today with the post and the 25 comments its page holds at first, of 128, 728
or 22,709, and no word about the rest: README promises that an answer "says when the text may be only a part of the page". A
way of its own for Reddit is not made now: the developer has put all ways of single sites off. This part makes the answer
say the loss, in one line: how many comments the page counts, about how many the text holds, that the rest did not come.

Wanted is a general rule. The count stands in the markup (`<shreddit-comment-tree total-comments="728">`, `comment-count=`),
in the page's data (`commentCount`), or in words; the page's controls say it too ("33 more replies", "View more
comments"; in 1,572 saved pages only 4 have such a control in one tag). `comments_missing()` does it for a reader's copy,
by the words below the count. An article whose comments the page only counts, and does not hold, gets no such line:
it is for a page that is a discussion. Measure on the saved pages how many get the line and whether it is true there. If no
general rule tells it without false alarms, do not build one for Reddit: ask, with what you found.

## For all three

- `CHANGELOG.md`, `README.md` (what `--allow-external` does), `SKILL.md`, `mcp_server.INSTRUCTIONS` and `TOOLS`,
  `references/answer.md`, `docs/fetching.md`, `docs/statuses.md`, `docs/sites.md` go with the code. The command line and
  MCP behave alike.
- Reads by hand run with the readers' keys unset (`env -u FIRECRAWL_API_KEY -u EXA_API_KEY -u TAVILY_API_KEY -u
  JINA_API_KEY`) and a cache of their own: the keys are the developer's money. Your agents too: say it in their briefs.
- The archive slows down who asks it in a burst: one address at a time. Reddit answers 429 to a burst too.
- A long run on the fast cores (`CLAUDE.local.md`). Another program's tests may run on this machine: leave them.
- Reviewed by a separate agent on your model before you report. Suites that the change touches, lint, both on the final
  code: `statuses`, `sources`, `reading`, `contract`, `security`, `fixes`, `mcp_smoke` at least.
- Merge `dev` into your branch before the report. The report: `report.md` in this folder, under 80 lines: what each part
  gives in figures, what it costs in seconds, what is left.
