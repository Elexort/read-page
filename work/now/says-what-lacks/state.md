# State: says-what-lacks

Scratch folder: `<the session's scratchpad>/says-what-lacks/` (old code `old/`, `rd.sh old|new ID URL`, agents' round `ag/`, `cmp-*.jsonl`).

## Done and committed on the branch
- Parts 1-3 (reader's copy says what it lacks; a sign-in copy is known; a page gone goes to the archive in the same read), part 4 (a talk's
  transcript from the page's own data), part 5 (silent cuts), each with checks and docs.
- After the agents' round: "already a member" and "want to continue reading" are no paywall phrases any more (agents told of a paywall said
  that a free table needs a membership and did not go to the archive); a paywall's prompt and the reader's line are one advice, and
  beside a paywall no archive address is named.

## What the checks showed
- `reading` 115 ok, `sources` 83 ok, `formats` 212 with the mend, `fixes` 230 with the mend (both to be run again); `statuses` 129 ok on parts 2-3.
- The round (Haiku, medium; w1 and w3 through a stand-in network with saved copies; 41 agents, 7 old ones run again because the stand-in broke):
  - w1: old 0 of 3 (all "no comments on the page"), new 3 of 3 from the archive's copy. w3: old 0 of 2, new first wording 0 of 2
    ("behind a paywall"), after the change 4 of 4 went to the archive, found the table of an older day (5.2 %, 5/31/2026) and said so: no wrong number.
  - n2: old no headline, new the headline in one read. n1: old "a login page" after 2 reads, new "Post isn't available" in one. v3: both right, old
    in 5 commands and 47 s, new in one and 15 s. p1 (the answer is in part 1): nobody went on. p2 (post 25): both sides read page 2.
  - Controls: w1in, w3in (the answer is in the copy): one read on both sides. w1no (the page has no price): new read one document more (2 of 2), old 0 of 2.
- `cmp.py`: 260 saved pages as files, old against new: running (`cmp-old.jsonl`, `cmp-new.jsonl`).

## Left
1. `reading` again, `formats`, `fixes`, `statuses`, `security`, `contract`, `props`, `images`, `timeouts`, `browser_live`, `mcp_*`; vermin.
2. The comparison's result; the live table of the five questions.
3. Review: `general-purpose`, Opus, high, with the brief and the change; mend; the same reviewer again.
4. Merge `dev`, touched suites again. 5. `report.md`, the last message.

## To tell in the report
- MISTAKE: four reads by hand ran with the paid readers' keys in the environment (2026-12-29, about 23:55): two were answered by Firecrawl (two credits).
- For the lead or the developer: a blocked page's advice could name the archive's address (w1 today); a second free reader or the archive asked beside
  the first at a wall (w3's table is in defuddle.md's copy, not in Jina's); Microsoft Learn's shows and PeerTube by yt-dlp (not built: 4-10 s
  of failed tries elsewhere); 4 of 2 730 pages with own text count comments they do not hold (page-text rework); silent cuts left, all rare: EPUB
  rows over 20 000, `--ocr` on a picture of several frames, subtitles over 16 MB, a body over 250 MB without Content-Length, `tabs.py` MAX_HTML 3 MB.
- Lines for `ARCHITECTURE.md`: `archive_answer()`/`archived_copy_why()`, `with_transcript()`, `next_part()`, `reader_copy_said()`; step 4 of "One read".
- Discourse's next parts are named, not followed (23 requests for 443 posts, a check at the second on some sites).
- 2026-12-30: the review came (review.md beside this file, 12 findings, all to be mended); reviewer's id a6569ea90e99469ba (SendMessage), its scripts in the scratch folder review/.
- All 12 findings mended and checked in `tests/reading.py` (125 ok). Second review asked of the same reviewer; its answer goes to the scratch
  folder `review/second.md`.
