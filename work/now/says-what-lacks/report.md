# Report: the skill says what a text lacks, and goes for a vanished page by itself

Branch `says-what-lacks`, `dev` merged into it three times, the second with `numbers-and-tables` and `browser-step` in it. Nothing pushed.

## What is done

1. **A public reader's copy says what it lacks.** An `ok` text from a reader now has an `advice:` whose copy it is, why, that such copies often lack
   comments, tables and folded parts, and the web archive's address of the page. Where the copy itself counts comments that it does not hold,
   the number is said. A paywalled page's copy says so and names no archive.
2. **A sign-in page in a reader's copy is known** by two signs together; the next reader is asked, and where nobody has more the
   answer is `login_required` with the reason.
3. **A page that is gone goes to the archive in the same read** (with `--allow-external`): a 404/410, a page whose words say it (the server's,
   the browser's, a reader's), a redirect to the site's own home page. A copy that is itself a notice, a wall, a sign-in or the home page is refused.
   With another site's home page the live text stays and the archive's address is named, for the page may have moved.
4. **A talk's transcript is read from the page's own data** (schema.org `transcript` in JSON-LD), so TED needs no yt-dlp and no request more. A rule of
   the format, not of the site; a page without it costs one search for a word.
5. **Silent cuts said**: a scan's pages past the third, a ZIP's members not opened and why, an archived document's reader note, the end of a long npm
   README, screens not taken, a page still loading when the browser's time ran out, a page given in parts with the next part's address.

6. **A reader's text is judged by itself** (the lead's added item). The page this machine was given no longer speaks for the copy: the wall's and the sign-in's
   rules, the title, the share and `page.md` go by the copy where the page given was a wall, an error or another page (`text_html`, `page_html` in
   `read()`). Two things of that page still count, for without them the reviewer got a false `ok`: a copy that is the same wall in other than listed
   words is `blocked` (`same_wall()`), and a short copy that is a sign-in form is `login_required` where the site gave this machine a sign-in too
   (`copy_login()`). Mended beside it: past a wall that the browser opened, the wall's own 404, 401 or 5xx says nothing of the page; the archive is asked once,
   and at a 404 that is a wall not before the browser; the advice and the first row no longer call a reader's fresh text the archive's copy.
   Left alone, as right: a paywall known from the page's own data; `not_found` for a server's plain 404 or 410 whatever a reader has; the title and share of
   a healthy page read with `--force-external`.

No new status, flag, row, signal or service, and no change of README's promises.

## The five questions, old against new (first answer, live, 2026-12-29 and 30)

| | Old | New |
|---|---|---|
| w1 | `blocked` (the wall shut for browser and readers) | `ok` with the comments, 7.3 s, by `browser-step`'s work after the merge; before it `blocked` as well. Where only a reader's copy comes, the advice leads to the archive's copy, which has the comments |
| w3 | `ok` from the site itself today, table there | the same. With the reader's copy: as w1; the archive's table is of an older day |
| n1 | `ok`: the site's name over two pictures | `not_found`, "Post isn't available", the archive asked and empty |
| n2 | `ok`: the home page | the archive's copy of 2013-08-27 with the headline; 8.9 s |
| v3 | `ok` without the talk | the whole talk in the first answer; 1.8 s |

## How it was checked

- **Suites**, on the last code (1175228, `dev` merged): all with 0 failed: `reading` 142, `statuses` 129, `sources` 134, `contract` 309, `formats` 225,
  `fixes` 230, `security` 123, `docreaders` 177, `images` 56, `props` 85, `browser_live` 73, `mcp_parallel` 30, `mcp_smoke` 44, `channel` 56, `timeouts` 33. ruff and vermin (3.8) are clean. Not run: `environment`, `deadline`, `office`, `callers`,
  `sources_live` and the other suites. New checks: 70, most in `tests/reading.py`, each rule with its false alarms.
- **The added item**: the check in `tests/sources.py` failed first (a whole copy of a few words behind a wall by markup: `blocked`, the wall's title). Then
  the 91 saved reads with a reader's copy, replayed on the code before and on the last: 9 went from `blocked` to `ok`, no other status changed (80 stayed
  `ok`, 2 `not_found`). I read the 9 by eye: an adviser's page and a presentation, by two readers each, a golf club's booking page, a look-up tool,
  a bar member's profile, a court's list of opinions are the pages; one, an offer's "redirecting you" page of 105 words, is a page on the way and no
  wall. The advice of these 9 changed from "a wall" to the reader's-copy line, and of no other. About 80 titles changed, from "Just a moment..." and the like to
  the page's own, and the share went from the wall's 1.0 to none on 61. No saved copy is a sign-in form or a wall, so those two rules are shown by stand-ins alone.
- **Saved pages**: 260 read as files with old and new code (the new at e673186, before the reviews' fixes): the same status, text and advice on
  all. A file has no redirect and no reader, so this shows the text's path alone. The two older rules that the fixes touched (paywall data, not-found
  words) were then compared on all 1 543 saved pages, before the second merge and the added item: no difference.
- **How often a new line appears** on saved reads: the reader's line on 81 of 90 readers' copies among some 3 100 reads, with a number on 2;
  the next part on 15 of 3 175 `ok` reads, all true; the sign-in rule on 0 of 4 292 read right; a transcript on none of 1 512 corpus pages.
- **Agents** (Haiku, in the sandbox after its self-test; ten questions; w1 and w3 through a stand-in network with saved copies). The final
  wording was run on w3 and w3in alone; the other questions were run before the last changes to the code, whose lines for them are the same but for
  the paywall's.

  | | Old | New |
  |---|---|---|
  | w1 (comment not in the copy) | 0 of 3: "no comments on the page" | 3 of 3, from the archive |
  | w3 (table not in the copy) | 0 of 2: "the page does not give it" | 4 of 4 read the archive's table and said that it is of another day; no right figure, for that copy has none |
  | n1, n2, v3 | v3 right after 5 commands; n1, n2 no answer | v3, n2 right, n1 "not available"; one read each |
  | p1, p2 (a thread in parts) | right | right; nobody read on where part 1 was enough |
  | w1in, w3in (the answer is in the copy) | one read | one read |
  | w1no (the page does not say) | one read, 2 of 2 | one document more, 2 of 2 |

  The numbers are small, one to four agents a cell. The first wording failed on w3 (0 of 2): it took "already a member" for a paywall, and the agents
  stopped there; the phrase is gone.
- **Review**: Opus, high. Parts 1-5: three rounds, 12, 5 and 3 findings; a fourth on the second merge's seams in `read()`, 4 findings, 3 mended. The added item: another
  reviewer, four looks (8, 6, 6 and 4 findings), each of the first three finding faults in the mends before it. The mends of the last look only narrow a
  rule and were checked by that reviewer's 65 cases and the suites, not by a fifth look. Not mended, by my choice:
  - an archived article whose title and `<h1>` are both the home page's is refused; the count of comments is silent where many short lines follow it;
  - an address sent to the home page whose answer is a wall by its words alone, with code 200: the archive is asked though the browser then opens the page;
  - behind a 401, a real short copy with the site's sign-in box in it is `login_required`, as before this work: its words do not tell it from a form;
  - a wall in no list's words that differs from the wall this machine got is `ok` (it was `blocked`, as every short copy there was).

## Doubtful

- The added item grew: the rule asked for, taken plainly, let sign-in forms and unlisted walls through as `ok`, and `same_wall()` and `copy_login()` are the
  answer to that. They are the place to look at when you accept.
- Replacing a live 200 answer by the archive's copy, when the site sends the address to its own home page: the brief asks for it; a page that moved within
  its site and is sent home by mistake gets an old copy, which the advice says.
- `advice` is put together in about six places of `read()`, none of which knows the final length. Two of the review's faults came from it. `fitted()`
  mends the lines with an address; one helper that takes the parts by weight would end it. Debt, older than this work.
- `formats` failed one check in each of two earlier runs under the machine's load (the tables' clock, then the measure of the CPU's cores); the last run is clean.
- Found and not begun: the readers' step takes a copy only when it is longer than the text at hand, so a short whole copy behind a wordy wall is thrown away
  and the answer stays `blocked`.
- Debt, older than this work: a challenge's script in the HTML makes an ordinary page of under 300 words `blocked` with code 200 (`WALL_MARKUP` in `wall_signal()`);
  the reviewer proved it with a stand-in, how common it is nobody measured.

## A mistake of mine

Four reads by hand ran with the paid readers' keys in the environment (2026-12-29): Firecrawl answered two of them, two credits of the developer's.
The reviewer also read one public video page live beyond its bounds.

## Questions

None open. The archive's address in a blocked page's advice is with the developer through the lead; a second free reader at a wall: not now, by the lead's word.

## Not built, for the ROADMAP

- Microsoft Learn's shows and PeerTube have captions that yt-dlp reads; a try on every page with a player costs 4-10 s where there are none.
- A thread's next parts are named, not followed: 443 posts are 23 requests, and some sites answer the second with a check.
- Silent cuts left, all rare: EPUB tables over 20 000 rows, `--ocr` on a picture of several frames, subtitles over 16 MB, a body over 250 MB without a
  Content-Length, `tabs.py` past 3 MB of HTML.
- 4 of 2 730 pages with a text of their own count comments that the text does not hold: for the work on a page's text.

## Lines for `ARCHITECTURE.md`

- One read, step 4: "a redirect to the site's own home page (`home_instead()`) counts as gone".
- One read, step 7: "a public reader's text is judged by itself: `text_html` and `page_html`, not `html`, for what tells of the text and of its page".
- Mechanisms, Telling the agent something: "An advice that ends with an address goes through `fitted()`: cut at 400 characters, it would still look like one."
- Shared things: "`archive_answer()`: the archive's copy in place of a page that is gone, with the reasons to refuse one (`archived_copy_why()`)";
  "`ld_json()`: a page's JSON-LD scripts in one pass"; "`next_part()`: the address of a page's next part, safe to print";
  "`with_transcript()`: what is said in a page's video, from its data".
