# State: says-what-lacks

- 2026-12-29: read the briefs, `read()`, `external_read()`, `archived_text()`, `video_text()`, `siteapi.py`. Old code is unpacked in the
  scratch folder `old/`; `rd.sh old|new ID URL [flags]` there makes a read with its own cache (`c-old`, `c-new`, answers in `out/`).
- Old answers today: w1 `blocked` (the wall is shut today), w3 `ok` (own HTTP was let in today), n1 `ok` on "# Instagram" and two
  picture markers (defuddle.md), n2 `ok` with the redirect's advice, v3 `ok`, the page without the transcript.
- Next: the saved readers' copies (the scratch folders of earlier studies), then the rules.
- Seen in the kit's transcripts and live: w1's copy (defuddle.md) is the article alone with no count of comments in it; the archive's
  copy of w1 has all 12 comments. w3's copy from Jina has no table, defuddle.md's copy has the very table (-6.2 %), the archive's is of
  June. n1: Jina's copy is Instagram's sign-in form, defuddle.md's is two pictures; t5: Jina's copy is X's sign-in page, `ok` too.
- Plan: (1) an `ok` reader's copy says so in `advice:`; (2) `reader_text_why()` turns a sign-in page and a copy of pictures alone away,
  so that the next reader is asked, and the status says login_required when nobody had more; (3) a redirect to the home page and a "gone"
  that only the browser's page says ask the archive in the same read; captures that are "gone" themselves or the home page are passed over;
  (4) TED as a video; (5) the places that cut without a word.
- n2's captures: the newest with status 200 is of 2013-08-27 and is the article, so `wayback()`'s filter is enough; of 3 881 saved addresses 16
  ended on a home page (list: scratch `roots.txt`): all gone or moved but youtube.com/about -> about.youtube.
- Video hosts tried by hand: TED (en.vtt over HLS: 10 s one by one, 5 s with `-N 8`), Microsoft Learn's shows and PeerTube have captions;
  Loom, Rumble, bilibili, Panopto gave none, SlidesLive, C-SPAN, Learn's events are broken in yt-dlp 2026.12.12.
- Silent cuts: scratch `cuts.md` (an agent's survey of the code). To mend: a scan past page 3, a ZIP's members past 30, npm's README, the
  browser's load cap, an archived document's note, `--screenshots` on the command line, Discourse's 20 posts, readers' copies.
- Decided by measure: one capture of the archive is enough (29 of 31 saved copies were the page), but a copy that is itself "not found", a wall,
  a sign-in or the home page is not taken; own HTML tells of missing tables or comments in 0-1 of 19 readers' copies: no rule for it; a copy
  that names a count ("541 comments") and holds too few words after it is quoted. The browser's `deadline`/`render_partial`: 3 of 98 texts, said
  in `advice:`. Discourse's Markdown ends in `[Next page](…?page=2)`: the pages are followed within a bound, else the page's number is said;
  an HTML page that declares `rel=next` of its own address (29 of 3 646) says it is one page of several.
