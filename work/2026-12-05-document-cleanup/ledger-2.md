# Ledger, Part 2: references/answer.md, references/mcp.md, references/endpoints.md

Where each row of the inventory (`references-answer-mcp-endpoints.md`) went. Line ranges are the old files'
(`git show 8720f15:references/<file>`: answer.md 570 lines, mcp.md 292, endpoints.md 35). "Kept" means the
reference keeps it, under the heading named; "moved" names the `docs/` file and section; "cut" gives the reason.
Every `KNOWN-ISSUES n` mention (47) is cut: the rule beside each stands without it, and `git show e4e3192` keeps
the rows.

## references/answer.md

| old lines | what | where now |
|---|---|---|
| 1-4 | intro | kept, rewritten as the file's index; points to video.md, documents.md, mcp.md |
| 6-17 | the header's rows | kept: "The header", a table of every row and four bullets. Added from `answer.header()`: the `environment:` and `note:` rows, which the old text did not name. The `improve:` rule kept (an agent reads why a key is or is not named) |
| 19-30 | sample answer | kept: "The answer" |
| 32-35 | frame lines blanked, short | kept: "A page's line that imitates the frame"; the fake-EOF story cut (history; DECISIONS.md has the decision) |
| 36-68 | the matching rules | moved: `docs/answer.md`, "A page's line that imitates the frame" (What counts as the frame; How a line is read). The Unicode 17.0 data file is pointed at in `docs/pins.md`, not repeated |
| 69-72 | what gets past | kept, two sentences, pointing at SKILL.md's Rules (said once there); `docs/answer.md` keeps the "Not covered" list for whoever changes the defence |
| 74-79 | the line above the text names its start | kept: "The lines around the text"; the Zed story cut (DECISIONS.md has the decision and its count) |
| 79-86 | how the `next:` command is built | user part kept (what the command holds, the flags carried); how it is built (`agent_python()`, `READ_PAGE_PYTHON_NAME`, `py -3.13`, `CARRIED` and why each flag is or is not carried) moved: `docs/answer.md`, "The command under `next:`" |
| 86-92 | run as printed; words instead | kept; "write the command itself" mended to "run the command that started the read with those flags added"; U+FFFD and a lone surrogate named from `UNQUOTABLE` |
| 92-96 | IRI for percent-escapes | kept (what the agent sees); `iri_form()` moved: `docs/answer.md` |
| 96-98 | EOF, stray `──` | kept |
| 100-104 | outline size and thinning | kept: "The outline" ("deepest levels that fit" reworded "as many levels, from the top, as fit", as `_outline()` does); `_outline()`, `_thinned()` moved: `docs/answer.md`, "The outline" |
| 104-112 | outline row forms | kept; four stories of a misread row cut (history); why the title says "first words" moved: `docs/answer.md` |
| 114-119 | block size and the harnesses' cuts | the three limits kept: "How much one answer holds"; the harnesses' figures moved: `docs/answer.md`, "The size of an answer" (the date dropped: "as their code had it when the budget was set") |
| 119-121 | what the block size costs | moved: `docs/answer.md`, "The size of an answer" (7 700 against 9 850; 54 answers against 43) |
| 121-125 | where a block ends | kept (what the agent sees); `window()`, `_wrapped_end()`, `_before_headings()` moved: `docs/answer.md`, "Where a block ends" |
| 126-132 | `--from N` | kept: "Going on: --from" |
| 134-144 | `--from "text"` | kept; mcp.md's copy cut to a pointer here |
| 146-156 | `--chars C`, `--to` gone | kept: "How much one answer holds"; the `--to` history cut, its rule kept ("`--to` is no flag") |
| 158-159 | no line numbers in the text | kept |
| 161-168 | the files | kept: "The files" |
| 170-172 | 1 998-character lines | kept; why 1 998 moved: `docs/answer.md`, "`--chars`, and the longest line" |
| 176-185 | statuses table | kept: "Statuses", a short table and "What each status covers", a bullet a status (the cells' detail out of the table). DPG Media's consent page kept as the example of a consent redirect; "opened none of 8 measured" kept beside its rule |
| 187-198 | engine labels | kept: "What made the text", a bullet a label |
| 198-204 | `reader:fxtwitter`, what the flag governs | kept: "What made the text" and "Privacy and the network" (What `--allow-external` governs); endpoints.md's copy cut to its table row |
| 204-210 | `api:NAME`, `chain.tried` | kept: "What made the text" |
| 211-214 | `server:markdown`, menus first | kept: "What made the text"; endpoints.md's copy cut |
| 215-222 | `+ N blocks`, `outside the text:`, notices | kept: "What made the text" |
| 222-228 | `maybe a fragment` | kept: "A fragment, a paywall" |
| 229-232 | `signals.script_document` | a clause kept (such a text is no fragment); the mechanism is Part 1's (`docs/extraction.md` has it) |
| 233-237 | the share shown only for a fragment | a sentence kept; the bench's count (7 of 40 under 70 %) moved: `docs/answer.md`, "The first line's share of the page"; the decision is DECISIONS.md's |
| 237-243 | `partial`, `signals.paywall` | kept: "A fragment, a paywall" (and see "From the old plan": a cut JSON) |
| 243-246 | what the block rule puts back on a paywalled page | what the agent sees kept (the open part's standfirst, captions, embeds; `page.md` past it is the site's); the count (91 pages, 147 blocks) is Part 1's (`docs/extraction.md` has it) |
| 246-250 | `paywalled:` first line | kept; Spiegel, Le Monde and the bench's two fragments cut (history); the decision proposed for DECISIONS.md (`proposed-lines-2.md`) |
| 250-253 | `signals.redirect_root` | kept: "Redirects, and whose copy the text is"; the rule's code and the 292 addresses moved: `docs/answer.md`, "A redirect on the `url:` line" |
| 253-258 | redirects on the `url:` line | kept, a bullet each; "the path's case" added from `redirected_from()`; the 1 750 addresses' count (from the code's docstring) in `docs/answer.md` |
| 258-264 | saved copy, `copy_of_asked` | what the agent sees kept; `store_final()`'s rules moved: `docs/answer.md`, "The saved copy and its address" |
| 265-273 | reader's paywall prompt, charset, `reason:` | kept: "A fragment, a paywall", "Redirects ...", "Statuses" |
| 275-283 | exit code, bad flags | kept: "Exit code, and flags that are not read-page's" |
| 285-286 | robots.txt | kept: "Privacy and the network" |
| 288 | PDF tables | what the agent reads kept: "A PDF's tables"; the thresholds and the time rule are Part 3's (`references/documents.md` and `docs/documents.md` have them) |
| 292-310 | flags table | kept; the `--alternate` A/B kept as a paragraph under the table without its date (72 pages, 6.8 s against 2.5, 7 more, 3 less); the `--setup` row's sizes go to `engines.md` (Part 1's; it has them) and the row points below |
| 312-319 | setup report, `--setup` | kept; "running it is the consent" mended to "it asks nothing once started, so run it only on the user's yes (SKILL.md)"; "to its end in a terminal" added from `envsetup` |
| 321-327 | one URL, one folder | kept: "The cache" |
| 329-332 | cache lifetime | kept: "The cache" |
| 336-353 | privacy's two rules | kept: "Privacy and the network" |
| 355-363 | the network guard | what the agent sees kept (http(s) only, internal addresses refused, `browser_blocked`, `browser_inside`, the cache's modes); the proxy's mechanism is Part 1's (`docs/fetching.md` has it) |
| 365-369 | Google exports, site APIs | kept: "What `--allow-external` governs"; endpoints.md's copy cut to a pointer |
| 371-382 | the manifest | kept |
| 384-394 | limits | kept: "Limits"; "the browser 20 s" mended by the code to "25 s, its page's load 20 s of it"; the full table of steps is Part 1's (`docs/deadline.md`). The 55 s deadline as a user meets it is said here once, with its reason |
| 396-405 | cookies | kept |
| 409-421 | picture markers | kept: "Pictures", "Markers"; "Until 2026-11-26 the state came after the alt" cut (history) |
| 423-440 | what is downloaded | kept: "What is downloaded" (see "From the old plan": what `--download` takes) |
| 442-453 | `--ocr N` | kept; the grey-and-ink count is Part 3's (`docs/ocr.md` has it); the language choice points at documents.md |
| 457-476 | tabs' markers | kept: "Tabs, sections and selects"; the 3.4 KB of 34 pages moved: `docs/tabs.md`, "What a panel keeps" |
| 478-494 | which tab is shown, what is marked | the rules an agent reads by kept as bullets; the cascade of attributes and the 1 602 pages moved: `docs/tabs.md` |
| 496-501 | not marked yet | the limits kept ("Not marked"); the plan is ROADMAP.md's (it has the line); the one-time run on 34 and 109 pages cut (it showed nothing changed) |
| 503-523 | video | short form kept with a pointer; the track's first-line forms and the order of tracks are Part 3's (`references/video.md` has them). The channel's name mended to its quoted form, as `answer.py` prints it |
| 525-540 | MCP | a paragraph and a pointer to mcp.md; the signatures (stale: no `ocr`) cut here, mended in mcp.md |
| 542-546 | a page's words in quotes | kept |
| 548-570 | For testing the skill | moved: `docs/tests.md`, "A harness's cut, for agent tests" (the table whole), "The probes: what a harness shows, and what it counts" (new), "A read that does not end" (`READ_PAGE_TEST_STACKS_AFTER`) |

## references/mcp.md

| old lines | what | where now |
|---|---|---|
| 1-8 | why a thin adapter | moved: `docs/mcp.md`, "A thin adapter"; the reference's intro keeps the two tools and "the rules are the CLI's" |
| 10-13 | run, protocol, stdlib, tests | kept: "Running it"; the tests named moved: `docs/mcp.md`, "A thin adapter" |
| 15-23 | instructions and Claude Code's 4 096 | "Claude Code keeps their first 4 096 characters" kept; the measurement (version, codeword) moved: `docs/mcp.md`, "What a model is told"; the decision is DECISIONS.md's |
| 25-33 | what the instructions carry | the list kept: "What a model is told"; the contract test moved: `docs/mcp.md` |
| 34-36 | what the descriptions carry | kept |
| 37-40 | rows in the tools' terms | kept |
| 40-46 | the rewording rules | what is and is not reworded kept; the rule's detail moved: `docs/mcp.md`, "The answer's rows in the tools' terms"; a review's code name cut |
| 48-51 | flags with no argument | kept: "The tools" |
| 53-58 | `read`'s scope | kept: "What the server opens" (said once; it was said twice) |
| 60-66 | signatures | kept, mended by the code: `ocr` on both tools, `probe` and `probe_units` on `read_url` |
| 68-74 | arguments are the flags | kept; the old argument names cut (history) |
| 76-102 | what `read_url` answers | kept: "What read_url answers" |
| 104-110 | `from` as a quote | a summary and a pointer to answer.md's "Going on" (one place) |
| 112-116 | `chars`, `to` gone | the same |
| 118-124 | `read` by file type | kept |
| 126-133 | the probe | moved: `docs/tests.md`, "The probes"; the reference says they are for testing and points at README's Proof |
| 135-142 | `probe_units` | moved: `docs/tests.md`, "The probes" |
| 144-146 | `READ_PAGE_TEST_CUT` | moved: `docs/tests.md`, "A harness's cut" (MCP's `test_cut()` named there) |
| 148-157 | the header | cut: answer.md's "The header" is the one place; "the header's own rows name the tools' arguments" kept |
| 159-174 | pictures | kept: "Pictures"; "SKILL.md, Pictures" (no such section) mended to answer.md's Pictures |
| 176-187 | limits table | the values kept; which client enforces each moved: `docs/mcp.md`, "What one result may carry, and who enforces it" |
| 189-195 | which pictures go in | kept; an SVG story's issue number cut |
| 196-202 | the text rendered again | kept; `counted()` and `fitted()` moved: `docs/mcp.md` |
| 204-229 | how a client counts a result | moved: `docs/mcp.md`, "How a client counts a result" (the date dropped; the commits read kept, as what was read); its one rule for a user (with Cline, `inline_images` and `screenshots` off, `ocr` for a picture's words) kept in "Pictures" |
| 231-233 | the probe in Cline's runtime | moved: `docs/tests.md`, "The probes" (docs/mcp.md points there) |
| 235-239 | degradation | a sentence kept under "read, by file type"; `docs/mcp.md`, "Media types"; proposed for DECISIONS.md |
| 241-247 | protocol version, batch | moved: `docs/mcp.md`, "Protocol notes"; "0.4.0 fixed a client hang" cut (history) |
| 248-252 | calls at once | what the user sees kept: "Time and calls at once"; the process-not-thread reason moved: `docs/mcp.md`; proposed for DECISIONS.md |
| 253-258 | cancel, deadline | kept: "Time and calls at once" (the deadline points at answer.md's Limits; `references/engines.md` was the old pointer) |
| 259-262 | a file on this machine | kept: "What the server opens" |
| 263-265 | an address that starts with `-` | kept; the `--` and why (`url="--setup"` once ran the installer) moved: `docs/mcp.md` |
| 266-269 | a warm process | moved: `docs/mcp.md`, "Protocol notes" |
| 271-278 | client config | kept: "Running it" |
| 280-286 | UTF-8 | what the user sees kept; the streams' reconfiguring moved: `docs/mcp.md`; "the first message was a parse error" cut (history) |
| 288-292 | why not a third tool | moved: `docs/mcp.md`, "Two tools, not more"; proposed for DECISIONS.md; `show`/`explain` a question (`proposed-lines-2.md`) |

## references/endpoints.md

| old lines | what | where now |
|---|---|---|
| 1-5 | `Accept: text/markdown`, two sizes | kept; a sentence added on what the list is for (Without Python, a site's data), as the inventory found the file never said |
| 5-8 | menus-first Markdown | cut: answer.md's `server:markdown` is the one place |
| 10-25 | the table | kept; PubMed's long cell moved below the table |
| 27-30 | the five APIs the skill uses | cut to a pointer to answer.md's "Privacy and the network" (one place) |
| 32-35 | `/edit` rewrite, a private document | kept; "a different skill's job" mended: the skill answers `login_required`, and SKILL.md's "When nothing works" says what to do |

## From the old plan

Placed:

- What the budget and the outline rest on (main texts' sizes on 52 pages; how many of 84 print whole at 9.5 and
  24 KB; calls a question took with and without the outline; the outline's median size): `docs/answer.md`, "What
  the size and the outline rest on"; the decision is pointed at in DECISIONS.md (the lead adds its numbers).
- Why `content.md` is printed first (page furniture before the main text; 12 of 54 pages): `docs/answer.md`, the
  same section.
- A page's folder kept 24 hours against its text's 15 minutes, and why not 72: `docs/answer.md`, "The saved copy
  and its address"; the reference's "The cache" says the folder is kept a day, its pictures with it. Picture reuse
  by exact address is pointed at in DECISIONS.md (the lead's line).
- What `--download` takes of a page's pictures (`<img>` and `<picture>`, not an inline `<svg>` or a CSS background;
  `[diagram: ...]`; `raw.html` keeps the markup): references/answer.md, "What is downloaded". Checked against the
  code: `html_image_refs()` takes `<img>` and `<source>` alone; the `[diagram: ...]` line is the extractor's.
- A static file's content hash taken for a secret (read here all the same, only its advice warns needlessly):
  references/answer.md, "Privacy and the network". Checked against `url_has_secret()` (a run of 32+ letters and
  digits in a path segment).
- A cut JSON left as it came, and the advice's "of how much": references/answer.md, "A fragment, a paywall".
  Checked against the code: the cut advice (`cut_said()`, `cut_transfer()`) names the total only where the server
  said it, and the text a server sent as JSON is taken as it came.

Not placed:

- The counts of paywalls, sign-ins and pages not found on 1 368 saved pages: none of my files has a place for how a
  status is decided (`docs/answer.md` is the answer's build, not the statuses' rules). Where it could live is a
  question in `proposed-lines-2.md`.
- The decision on the block's size with its numbers, and picture reuse by exact address: the lead's lines for
  DECISIONS.md; `docs/answer.md` points there.

## Other additions

- The picture marker's alt (the coordinator's message, from the register of test findings): references/answer.md,
  "Markers", says the marker's alt is cut at 60 characters, at a word, with `…`, and that the whole alt is in
  `manifest.json`, the picture's entry of `images`. Checked: `pictures.clean_alt(n=60)` cuts it for the marker
  (`pictures.marker()`); `_picture_entry()` and the entries made before a download keep the text's alt as found.
  "`content.md` keeps every marker full" became "in its long form", since its alt is cut too.
- `environment:` and `note:` rows of the header, from `answer.header()`; "the path's case" among the redirects that
  are the same page, from `redirected_from()`; U+FFFD and a lone surrogate among what gets words instead of the
  command, from `UNQUOTABLE`.
