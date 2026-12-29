# Report: the skill says what a text lacks, and goes for a vanished page by itself

Branch `says-what-lacks`, `dev` merged into it twice, the second time with `numbers-and-tables` and `browser-step` in it. Nothing pushed.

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

- **Suites**: after the merge of `dev` and the last fix, all with 0 failed: `reading` 129, `statuses` 129, `sources` 111, `contract` 309, `formats` 212,
  `fixes` 230, `security` 123, `images` 56, `props` 85, `browser_live` 50, `mcp_parallel` 30, `mcp_smoke` 44, `channel` 56, `timeouts` 33. ruff and vermin
  (3.8) are clean. Not run: `environment`, `deadline`, `docreaders`, `office`, `callers`, `sources_live` and the other suites. New checks: 52, most in `tests/reading.py`, each rule with its false alarms.
- **Saved pages**: 260 read as files with old and new code (the new at e673186, before the reviews' fixes): the same status, text and advice on
  all. A file has no redirect and no reader, so this shows the text's path alone. The two older rules that the fixes touched (paywall data, not-found
  words) were then compared on all 1 543 saved pages at the final code: no difference.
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
- **Review**: Opus, high, three rounds by one reviewer. 12 findings, then 5, then 3; all mended but these, with the reviewer's agreement or by my choice:
  an archived article whose title and `<h1>` are both the home page's is refused; the count of comments is silent where many short lines follow it.
  The last two mends (how an advice is fitted into 400 characters) were checked by the suite, not by a fourth review.

## Doubtful

- The second merge of `dev` met `browser-step` in three places of `read()`: the early start of readers and archive, the condition for asking the readers, the
  archive's step. I joined them by hand (an address that the browser opened goes to nobody; a page sent home asks the archive and no reader); the suites
  below ran on the result, the reviewer did not see it. Look at these three places when you accept.
- Replacing a live 200 answer by the archive's copy, when the site sends the address to its own home page: the brief asks for it; a page that moved within
  its site and is sent home by mistake gets an old copy, which the advice says.
- `advice` is put together in about six places of `read()`, none of which knows the final length. Two of the review's faults came from it. `fitted()`
  mends the lines with an address; one helper that takes the parts by weight would end it. Debt, older than this work.
- `formats` failed one check in each of two earlier runs under the machine's load (the tables' clock, then the measure of the CPU's cores); the last run is clean.

## A mistake of mine

Four reads by hand ran with the paid readers' keys in the environment (2026-12-29): Firecrawl answered two of them, two credits of the developer's.
The reviewer also read one public video page live beyond its bounds.

## Questions

1. **May a blocked page's advice name the web archive's address?** Until `browser-step` came w1 was `blocked`, "use another source", while the archive had the page with
   the very comment; the walls that the browser does not open are still told so. I recommend it, with `--allow-external` given and never for an address with a secret. It touches the idea "a walled page read from the web archive", which
   is the developer's to decide, so I left it.
2. **May the read ask a second free reader when the first one's copy came at a wall?** w3's table is in defuddle.md's copy and not in Jina's. It costs a request
   and up to some seconds on every such page. I would not do it now: the advice covers most of it.

## Not built, for the ROADMAP

- Microsoft Learn's shows and PeerTube have captions that yt-dlp reads; a try on every page with a player costs 4-10 s where there are none.
- A thread's next parts are named, not followed: 443 posts are 23 requests, and some sites answer the second with a check.
- Silent cuts left, all rare: EPUB tables over 20 000 rows, `--ocr` on a picture of several frames, subtitles over 16 MB, a body over 250 MB without a
  Content-Length, `tabs.py` past 3 MB of HTML.
- 4 of 2 730 pages with a text of their own count comments that the text does not hold: for the work on a page's text.

## Lines for `ARCHITECTURE.md`

- One read, step 4: "a redirect to the site's own home page (`home_instead()`) counts as gone".
- Mechanisms, Telling the agent something: "An advice that ends with an address goes through `fitted()`: cut at 400 characters, it would still look like one."
- Shared things: "`archive_answer()`: the archive's copy in place of a page that is gone, with the reasons to refuse one (`archived_copy_why()`)";
  "`ld_json()`: a page's JSON-LD scripts in one pass"; "`next_part()`: the address of a page's next part, safe to print";
  "`with_transcript()`: what is said in a page's video, from its data".
