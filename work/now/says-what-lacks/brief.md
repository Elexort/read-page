# The skill says what a text lacks, and goes for a vanished page by itself

You are in charge of the piece: you decide how it is built within the bounds below, start your own reviewer, report once.

## What it is for

The main cause of the skill's lost questions among 52 of real research: `ok` for a text that lacks a part the page has, and no word
of it. An agent that is told goes on or says so; one that is not told answers wrongly. And README promises that every answer says
when the text may be only a part. The evidence, question by question: `local/firecrawl-research/kit/report.md`, sections 1.1 to 1.3
(the base checkout). The developer approved the work on 2026-12-29.

## What a read must give

1. **A copy made by a public reader** (jina, defuddle.md and the like) says what such a copy often lacks: comments, tables, folded
   parts; better, what this very page lacks, where the skill can see it (the page's own HTML, though refused in part; a count of
   comments in the copy). Questions w1, w3.
2. **A sign-in page in a reader's copy** is known as one, as in the page's own HTML: today it is `ok` (n1).
3. **A page that is gone behind a redirect to the site's home page** is treated as gone: the archive is asked in the same read, for a
   copy from before the redirect, where the call allows it (n2: the newest capture is a 404 page, those of 2007 to 2014 are whole).
   The same for any page that is gone: no advice where the skill can take the step itself (`CLAUDE.md`, Rules).
4. **A TED talk is read as a video**: yt-dlp knows its captions (v3). See whether the rule can be wider than one site: which
   video hosts that yt-dlp knows have a page of talk or lecture with captions, at what cost for a page that is none.
5. **A cut that nobody is told of**: go through the places where the code itself keeps only the first N of something (adapters,
   readers' copies, pages of a list, `Discourse`'s Markdown that stops at 20 posts, the bytes of a body), and let each say what it left
   out, with its number, or take the whole. Hacker News, Stack Exchange and X are another worker's (`work/now/discussions/`).

Not yours: the address of a video that stands in a page, the author and date above the text, comments under an article: they come
with the rework of the page's text. The browser's step and which page goes to it: `work/kept-cookies/browser-step/`.

## Ask before doing it

A new status, flag, row or signal of the answer; a service not asked today; a change of a promise in README. A sentence more in a
row that exists needs no asking, but see `docs/answer.md`: an agent does at once what `advice:` names.

## Where it is easy to go wrong

- A false alarm costs as much as silence: a line that stands on every answer is read by nobody. Say it where the skill has a reason,
  and count on the saved pages how often each new line comes.
- A redirect to the home page is not always a page that is gone (a language's start page, a consent page, an address that is
  the home page by another name): `docs/sites.md`, Statuses, has such cases.
- The archive only under `--allow-external`, never for a private address or one with a secret; its time inside the 55 s.
- The one place that decides the status, and `advice` cut at 400 characters: `ARCHITECTURE.md`, Telling the agent something.

## How it is judged

- Each of the questions named above, old code and new: what the first answer says. The keys lie beside the questions.
- `tests/statuses.py` and the saved pages (`docs/tests.md`, old code against new): no page read right today gets a worse status; the
  number of answers with each new line.
- Small agents (Haiku) given the new lines and the old, on the questions: do they stop answering wrongly, do they go on more than
  needed. The way: `docs/agent-tests.md`; short, some ten questions a side.
- Checks for each rule and each false alarm; the suites touched; the lint. A review by a separate agent on your model
  (`general-purpose`, Opus, high), given this file and the change.

## The frame

As in `work/now/discussions/brief.md`, The frame; the worktree and the branch are named `says-what-lacks`, the folder is this one.
