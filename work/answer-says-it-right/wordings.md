# The answer's words that are wrong or misread

`references/video.md` and `references/answer.md` word some of these too, and change with the code. The pages are rows
of `docs/sites.md`.

## A person's track that is the recognition

Of 92 YouTube videos whose human and automatic tracks were both fetched, 24 had a human track with the automatic
track's cue times (half of them or more the same): the recognition uploaded as it was, or mended in YouTube's editor -
Russian 11 of 23, Portuguese 4 of 9, English 1 of 16. On another 13 the reverse held: the automatic name served the
person's track and no recognition could be fetched. The answer calls each of the
24 `the video's own, not speech recognition` (`answer.header()`). Compare the two tracks' times where both
exist and say what was found, in the answer and in `references/video.md` and `references/answer.md`, which word it too.

## Words that agents misread

What each is to say; none is adopted yet. Each is measured on agents first, as the engine's line in SKILL.md was.
Compare with today's text before writing: SKILL.md, and the advice in `readpage.py`.

- **The engine's line of SKILL.md** is to say that `server:` is the site's own Markdown or data, fetched by this
  machine, and that `main`, `document` and `video:` run here.
- **SKILL.md** is to say that `--from "words"` searches `page.md` too. Check first when it does:
  `references/answer.md` has it on both files, `page.md` being chosen by `--file page.md`.
- **`ignored:`** is to name what was used in place of a flag or value it left out.
- **A reader's text** is to get advice on what the live page did (no answer, HTTP 403), naming `--refresh` where it
  may pass (lifeder.com, census.gov), and a file a reader read is to say that it was not read here (census.gov's
  workbook).
- **A paywall's or a consent page's advice** on a reader's copy is to say whose text it is (parool.nl).
- **After the browser's 403** a public reader's copy is said to "may" hold what scripts draw; today's advice promises
  that it does (nba.com's standings).
- **No cookie step** is to be advised where the site says that the page is private (a private YouTube video, whose
  advice today joins "Private video" to a stale-cookie step).

## Advices where nothing is left to choose

Proposed to the maintainer on 2026-12-27, not decided: an advice is for a step that the agent or the user has to decide
on; where one step alone is left, the read takes it itself if it has the time. Tried on pages of a loopback server:

- **A wall met with cookies of an earlier read.** The advice names `--clear-cookies`. A page that refuses an old session
  opened without it in 0.3 s. The mend: ask once more at once without them, go on without them, delete them if the page
  opened and put them back if not. The flag and the advice then go. In 7 agents' sessions of 2026-11-19 the advice helped
  in none: the cookie was the wall's own, which `drop_wall_cookies()` has kept out of the jar since.
- **A text cut by the time.** The advice says "`--refresh` tries again", for the same call without it gets the same cut
  copy from the cache for 15 minutes. The mend: `cached()` does not serve a copy that the read itself called cut, but to
  `--from`. The same for a video whose subtitles did not come in time (`_VIDEO`, the kinds timeout, upcoming, limit, cut).
- **An empty page with no script.** The advice names `--alternate`, though the read has just found that a browser cannot
  change such a page (`chain.skipped`: "no script on the page"). The mend: say that the page has no text.

## Open with the maintainer

They put the talk off to 0.5.5. Both stand as an earlier lead chose them, and the lead would leave both.

1. A dubbed video is read in its speaker's own track, not in the dub's: the speaker's track is the original.
2. SKILL.md does not name the `[page · N]` marker of a PDF's pages: the marker reads without a gloss.
