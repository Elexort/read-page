# Proposed lines, Part 2

What Part 2 (references/answer.md, references/mcp.md, references/endpoints.md; docs/answer.md, docs/mcp.md,
docs/tabs.md, docs/tests.md) asks of files it may not edit. Each item says where it goes and why.

## DECISIONS.md

Under "The answer an agent gets":

- **A paywalled fragment shows `content.md`, with no `next:` leading into `page.md`.** Past the open part `page.md`
  is the site's menus, teasers and imprint; a model that read on through it could not tell whether the article was
  hidden or absent (the bench's two paywalled fragments, Spiegel's and Le Monde's articles).
  - Why: the old answer.md told it as a story (lines 246-250); `docs/answer.md` ("The first line's share of the
    page") now says "`DECISIONS.md` has both reasons", and only the share's reason is there today.

Under "MCP":

- **Each MCP call reads in a child process of its own, never in a thread of the server.** `redirect_stdout` is
  process-wide: two reads in one process caught each other's manifest. Four calls at a time.
  - Why: old mcp.md 248-252 gave the reason; `docs/mcp.md`, "Protocol notes", keeps it. A later change toward
    threads (for speed) would undo it.
- **Two tools, `read_url` and `read`, and no third.** `search`, `screenshot` and `click` belong to a
  browser-automation tool, not to a reader, and the privacy model does not cover them.
  - Why: old mcp.md 288-292; `docs/mcp.md`, "Two tools, not more".
- **Pictures go as `image` blocks; audio, video and other files as text with a path.** An `image` block is the only
  media type most clients render: `audio` is rarely shown, a `resource` blob is usually undecodable, `resource_link`
  is not rendered, video has no block type. Audio goes as a block only with `READ_PAGE_MCP_MEDIA=audio`.
  - Why: old mcp.md 235-239; `docs/mcp.md`, "Media types".
- Optional: **One protocol version.** `initialize` answers with the server's own (`2025-06-18`) whatever the client
  offered; a client that offered an older one is not downgraded.
  - Why: old mcp.md 241-244 said "One protocol era only". It is a choice a later change might undo; it may also be
    too small for DECISIONS.md. The lead's call.

Lines `docs/answer.md` already points at, which the lead said it adds:

- the block's size with its numbers (1.38 against 1.35 calls, 2.4 times the tokens): `docs/answer.md`, "What the
  size and the outline rest on", says "`DECISIONS.md` has the decision on the block's size and what a bigger one
  costs". The block-size line (DECISIONS.md, "A block is at most 7 900 characters") exists; the cost does not yet.
- picture reuse by exact address: `docs/answer.md`, "The saved copy and its address", says "`DECISIONS.md` says
  why". No such line yet.

## ROADMAP.md

- MCP `show` / `explain` (old mcp.md 290-292: "`show`/`explain` are backlog: attach metadata first, then try a
  blob; transcription needs `--allow-external` on that very call"). Not in ROADMAP.md, and not placed anywhere now.
  Question 2 below: if it is alive, a line under "Ideas, not promised"; if not, it stays cut.

## Pointers to change (code, tests, README, CLAUDE.md)

Comments name a section that has moved; none is mine to edit.

| where | says | change to |
|---|---|---|
| `scripts/answer.py` 176 | `references/answer.md, For testing the skill` | `docs/tests.md, A harness's cut, for agent tests` |
| `scripts/answer.py` 906 | `references/answer.md says which` | `docs/answer.md, A page's line that imitates the frame, says which` |
| `tests/contract.py` 668 | `references/answer.md, For testing the skill` | `docs/tests.md, A harness's cut, for agent tests` |
| `tests/contract.py` 1775 | `references/answer.md says which` | `docs/answer.md says which` |
| `tests/contract.py` 1800 | `as references/answer.md says` (in a check's message) | `as docs/answer.md says` |
| `README.md` 540 | `[answer.md](references/answer.md#for-testing-the-skill)` | the anchor is gone. `README.md` goes to `main`, which has no `docs/`: link `docs/tests.md#a-harnesss-cut-for-agent-tests` by its GitHub URL on `dev`, the form README's "Docs" list already uses for `DECISIONS.md`, or drop the link (README's own sentence says what the hook does). Question 3 |
| `README.md` 524 | the MCP probe, `[mcp.md](references/mcp.md)` | mcp.md now says only that the probes are for testing and points back at README's Proof: drop the link, or keep it for the signatures (`references/mcp.md#the-tools`) |
| `README.md` 152 | `references/mcp.md#what-a-model-is-told` | still resolves (the heading was kept); no change |
| `README.md` 561-564 | the references' list ("the answer, its files, statuses, flags, privacy, limits, cookies, pictures, video") | still true; no change |
| `CLAUDE.md`, the map's `docs/` list | names ci, tests, release, pins | add `docs/answer.md` (how the answer is built: size, block ends, outline, the lines around the text and `next:`, the frame's blanking, redirects on `url:`, the saved copy; read before changing any of them), `docs/mcp.md` (how the MCP server is built and how clients count a result; read before changing the server), `docs/tabs.md` (what `tabs.mark` marks and which tab is shown; read before changing it); and in `docs/tests.md`'s line, "the probes" beside "a harness's cut" |
| `SECURITY.md` 18 | "the limits `references/answer.md` states" | still true ("Limits"); no change |
| `.github/workflows/install.yml` 278 | `references/answer.md` exists | still true; no change |
| `SKILL.md` 129-130 | mcp.md; "Files, statuses, markers, cookies, privacy, limits, the manifest: answer.md" | still true; no change |

## What other parts must hold

The reference now points at these, or leaves them to them. Checked in the tree as it stood at this commit:

- Part 1, `references/engines.md`: where the skill's environment lives, what it holds, and `--setup`'s download and
  disk sizes (answer.md's `--setup` paragraph sends the reader there; the old flags row carried 400-445 MB and
  0.85-1.0 GB). The sizes are there today (around its line 812).
- Part 1, `docs/deadline.md`: the full table of each step's bound (answer.md keeps a one-line list a user meets).
- Part 1, `docs/extraction.md`: `signals.script_document`'s mechanism and the 91 paywalled pages, 147 blocks
  (both there).
- Part 1, `docs/fetching.md`: the network guard's mechanism (there).
- Part 3, `references/documents.md`: every field of `signals.tables` and how the tables' time is shared
  (answer.md's "A PDF's tables" ends "Every field, and how the time is shared: documents.md"), and how OCR
  languages are chosen for a scanned page (answer.md's `--ocr N` and `--ocr-langs` point there). Links are to the
  file, no anchor.
- Part 3, `docs/ocr.md`: the two passes' count (7 and 14 of 16 labels) (there).
- Part 3, `references/video.md`: every form of the track's first line, which track is taken, and what a video with
  no transcript answers (answer.md's "Video" ends with that pointer; video.md 27 has the quoted channel's name).

## Questions for the lead

1. `docs/tabs.md` is a file the brief did not list: the tab rules (the cascade, which panels go where, the
   measured pages) did not fit `docs/answer.md`, which is about the answer's frame, and no other part's file holds
   `tabs.py`. Keep it, or fold it into another `docs/` file?
2. Is MCP `show` / `explain` alive? If so, a ROADMAP line (above); if not, it stays cut.
3. README 540's link: a GitHub URL to `dev`'s `docs/tests.md`, or no link?
4. `references/answer.md`, "Limits", keeps a one-line list of each step's bound (HTTP, a site's API, the browser,
   the readers, the archive, converters, OCR, pictures), because an agent meets them as the times in `reason:` and
   `advice:`; the full table is `docs/deadline.md`'s. Keep the line, or cut it to a pointer?
5. The counts of paywalls, sign-ins and pages not found on 1 368 saved pages (from the old plan) have no place in
   Part 2's files: none holds how a status is decided. A home could be a section of `docs/extraction.md` (Part 1)
   on how a status is read from a page, or a new `docs/statuses.md` beside the reference's "Statuses". The lead's
   call; the text is the lead's to give.
