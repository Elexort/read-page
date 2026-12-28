# A site's next page is read the way its last one was got

The item `kept-cookies` of `ROADMAP.md`, the whole of it. You are in charge of the piece: you decide how it is built within the
bounds below, start your own reviewer, and report once.

## What it is for

A site that lets in only a browser gives its first page as the browser's text, with what scripts draw. The cookies left by
that read let the next page in by plain HTTP, whose text lacks what scripts draw: 14 to 27 % of the words on booking.com (the
reviewers, the places nearby). The answer does not say so. A read's quality comes before its speed (`CLAUDE.md`, Rules).
What keeping cookies gives, measured: `docs/fetching.md`, "What keeping cookies between reads gives".

## Decided by the developer (2026-12-28), not to be reopened

- One rule for every site, with no list of sites and no setting: when a page's text was the browser's because HTTP met a wall,
  this is noted for the site, and the site's next page goes to the browser too, with the cookies.
- Where HTTP gave the text once the browser had passed the check (EUR-Lex), and for a document, nothing changes: the next page
  is asked by HTTP.
- Cookies are kept as they are: 6 hours, one jar a host, for all engines.

## Yours to decide; say it in the report with the reason

- Where the note lies (the host's jar or a file beside it), what it is keyed by (a jar serves subdomains by `Domain`), how it is
  written while four reads share the folder, how long it lives. It has no meaning without the cookies it goes with: when they
  go (their age, `settle_session()`), it goes.
- What takes it back, if anything does.
- Whether HTTP is still asked first or beside the browser (`early_render`): it tells a document, a redirect, a 404 and a page
  that is gone. The deadline of 55 s stands; about 11 s for Booking's second hotel is the measure.
- What the debug log and the answer say of it. Nothing in the answer is a good choice if the agent has nothing to decide.

## Ask before doing it

- A new flag, variable, row or signal of the answer; a change of what `README.md` promises; a change in how cookies are kept;
  a second way of keeping something about a host beside the jar's, if the jar's own way will not do.

## Where it is easy to go wrong

- The trigger is a wall met by HTTP and a text that is the browser's. It is not a weak text (an empty shell goes to the browser
  by itself every time), not a text of a public reader or of the archive, not a browser that only passed a check after which
  HTTP gave the text or the file.
- No read may become worse than today's. No browser here, one switched off, one that fails, meets a wall itself or has no time
  left: the answer is then HTTP's text with the cookies, as now, and not an error.
- A wall met with old cookies is asked again without them (`fetch_page()`, `_COOKIE_RUN`): what the note says after such a read.
- A wall's own cookies are no session: a read that ends `blocked` or `login_required` leaves no note.
- A document at such a host is known by the server's answer, not by the address's ending.
- A page read past its server's certificate keeps nothing (`no_session()`): no note either.
- Only `need_browser` and what stands beside it decide what goes to the browser; do not add a second place that does.

## How it is judged

- `work/kept-cookies/pairs.py`, the old code and the new, two or three repeats each, on one day: Booking's second and third
  hotel have the words of a read with an empty jar, at about its time or less; EUR-Lex's second page is as quick as it is and
  the same byte for byte; PMC's PDFs open as often as before. The sites are other people's: no more reads than that. A day on
  which a site lets nobody in shows nothing of it: say so, do not go on trying. The raw output goes to `local/kept-cookies/`.
- Checks of the rule and of each case above, on a local server that asks for a cookie which its script sets, in the suite where
  reads with a browser are tried already; on Windows and under WSL. The suites that the change touches, the lint. A full pass
  is not needed.
- A review by a separate agent on your model (`general-purpose`, Opus, high), given this file and the change.

## What changes with it

`docs/fetching.md` (the paragraph above, and The browser: which page goes to it), `references/answer.md` (Cookies), a line under
"Unreleased" of `CHANGELOG.md`, `docs/adding.md` if a file of the cache is added. `ROADMAP.md` and `STATE.md` are the lead's.

## The frame

- Work in the worktree and on the branch named in the prompt; commit there, push nothing. The texts of `ARCHITECTURE.md` and
  `CLAUDE.md` in the worktree are newer than those you were given: where they differ, the worktree's are right.
- Reads by hand: a cache of their own (`READ_PAGE_CACHE`), the public readers' keys taken out of the environment
  (`env -u FIRECRAWL_API_KEY -u EXA_API_KEY -u TAVILY_API_KEY -u JINA_API_KEY`), no `--allow-external`.
- Python for the suites and the traps of this machine: `CLAUDE.local.md`, `local/running.md` (in the base checkout).
- The repository is public: nothing of this machine or its owner in a file, a commit or `work/`.
- The state of your work: `state.md` in this folder. The report is your last message, short.
