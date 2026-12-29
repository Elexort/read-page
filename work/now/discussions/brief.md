# Discussions of X, Hacker News and Stack Exchange whole, with names

You are in charge of the piece: you decide how it is built within the bounds below, start your own reviewer, report once.

## What it is for

Whoever reads a thread wants to know who said what, and to whom. Today a Hacker News thread gives 30 first-level comments and no
reply (`siteapi.py`, `HN_COMMENTS`), a Stack Exchange question 10 answers with no comment and no date (`pagesize=10`), a post in X
itself alone, though 47 people answered it, and the first two under a plain `ok`. Of 52 research questions two were lost by it and
one was dear. The developer approved on 2026-12-29: whole, with names.

## What a read must give

- Every message that the source gives, in the page's own order: its author, its date, its score where the site shows one, and
  whom it answers (nesting). On Stack Exchange the accepted answer is marked, and the comments stand under their question or answer.
- What did not come (the service's limit, the time) is said with its number: "120 of 340 comments". A thread is long at times:
  the files hold it whole, the answer shows its piece as for any text.
- Nothing that today's text has is lost: a question's body, tags, links, code, the quoted post, pictures, a poll.
- One form of a thread for the three, made in one place: the coming rework of the page's text will write threads of any site so.
  See how the trial wrote them and what judges said of it: `local/firecrawl-research/structure/report.md` (threads) and
  `better/kept/pagetext_final.py` beside it, in the base checkout.

## Found already, tried live on 2026-12-29

- Stack Exchange in one request: a filter made once has the permanent name `!.JVKLOvYtON4yuITFA4P6jj1e9231`:
  `api.stackexchange.com/2.3/questions/ID?site=SITE&filter=…` gave 25 answers of 25 and 125 comments with authors and dates in
  0.4 s; `ru.stackoverflow` works too (also ja., es., pt.). Without a key an address has 300 requests a day; today a read takes two.
- Hacker News: `hn.algolia.com/api/v1/items/ID` gives the whole tree in one request; the page's own HTML has all of it too, with
  the depth in `indent`. Choose with a reason (what each lacks: order, dead comments, freshness, one more host asked).
- X: the service asked today (`api.fxtwitter.com`) has `/2/conversation/ID`: the thread and 34 replies with names in one request
  of 2.8 s. It is an outside service: only under `--allow-external`, as now.

## Ask before doing it

A service not asked today; a flag, a row or a signal of the answer; an adapter for another site (Bluesky and Mastodon have open
APIs: say in the report what they would take, do not build them).

## Where it is easy to go wrong

- `--allow-external` and keys: `ARCHITECTURE.md`, What may leave the machine. A site's own API needs no flag, another's does.
- An address of one comment or one answer (`#comment`, `/a/ID`, `item?id=` of a comment): what was asked for comes first or is named.
- A deleted author or message, a comment's Markdown and HTML entities, code inside a comment, a quote (`>`) in one, names that look
  like the skill's own markers, a thread of 2 000 comments (time, one message a line or not, no line's number moving).
- A service that is down or refuses: today's way on (the page itself, a reader) stands.

## How it is judged

- Ten threads of each of the three (long and short, old and new, one in Russian at least), old code and new: the number of
  messages against the source's own count; author, date and parent right in every one of a drawn sample; today's text not poorer.
  A tenth of the reads are other people's servers: no more than needed.
- The questions t5 and t6 of `local/firecrawl-research/kit/questions.json` (their keys beside them) can be answered from one read.
- Checks with the services' saved answers in the suite where the adapters are tried; the suites touched; the lint.
- A review by a separate agent on your model (`general-purpose`, Opus, high), given this file and the change.

## The frame

- A worktree and a branch of your own, both named `discussions`; commit there, push nothing; merge `dev` before the report and run the
  touched suites after it. Other workers change the browser's step, the statuses and the documents at the same time: leave those.
- Reads by hand: a cache of their own (`READ_PAGE_CACHE`), the readers' keys out of the environment
  (`env -u FIRECRAWL_API_KEY -u EXA_API_KEY -u TAVILY_API_KEY -u JINA_API_KEY`).
- The repository is public: no address of the developer's, nothing of this machine in a file or a commit. Questions and addresses
  from `local/` are named by their numbers.
- `docs/fetching.md`, `references/`, `CHANGELOG.md`, `docs/sites.md` go with the code. `ROADMAP.md`, `STATE.md`, `ARCHITECTURE.md`,
  `CLAUDE.md` are the lead's: propose lines.
- State: `state.md` in this folder; the report: `report.md` here, the last message short.
