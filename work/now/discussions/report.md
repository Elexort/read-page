# Report: discussions of X, Hacker News and Stack Exchange whole, with names

## What is done

- **One form of a thread**, `scripts/threads.py`: each message has its number in the page's order and one line over its words,
  `**#12 yreg** · 2026-01-10 20:49 · reply to #11 netruk44`; an answer's is a heading. Numbers and names, not nesting: an answer
  shows a long thread in pieces, and the trial's readers failed mostly where nesting was flattened or a post was missing.
- **Stack Exchange**: one request with the permanent filter: every answer and comment, dates, votes, the accepted answer marked,
  edits, a closed question's reason. New addresses: `/a/ID`, the sites in Russian, Spanish, Portuguese, Japanese, the metas, stackapps.
- **Hacker News**: the site's own page, one request for the whole tree, polls too. The site's API, a request a comment, only when
  the page is refused. Algolia is not asked: one more host, not the page's order, and names from before a rename (226 of 1,269
  comments in two old threads; the page has the names of today).
- **X**: the post first, the thread before it, the replies page after page, videos, a poll, the quoted post whole. When the
  conversation fails, the post alone, and that is said.
- What did not come is said with its number; a cut thread has `partial` on the first line (an existing signal, its meaning
  widened in the schema). An address of one comment or answer puts that message first.
- A thread that has begun to come has 20 s (`SITE_THREAD_SECONDS`), a service that is silent 10 as before.

## Checks

Thirty threads, ten of each, old code and new, live on 2026-12-29 (`local/discussions/` of the base checkout: scripts, texts, keys).

| | Messages: old | new | Against a key |
|---|---|---|---|
| Stack Exchange, 10 (2 in Russian, 1 in Spanish) | 0 to 10 answers, no comment; 4 of the 10 addresses not taken at all | all: 836 of 836 by the site's own counts | another endpoint of the API: author, date, parent and accepted right in all 708 looked up |
| Hacker News, 10 (4 to 713 comments, 2007 to today) | at most 30, no reply | all that the page has: 2,419 (the sites' own counts: 2,415) | Algolia: date and parent right in all 2,391; the author in all but the 226 renamed |
| X, 10 (1 in Russian) | the post | 7 to 322 messages; X itself counts more than anyone is given (38 of 47, 240 of 276) | X's own oEmbed: author, day and words right in 30 drawn replies of 30 |

- Of the old texts nothing is missing in the new but the old lines of author and date, which are written anew.
- t5 and t6 are answered from one read each: the reply of the first and both facts of the second are in the text with their authors.
- Suites after the merge of `dev`: sources 110, contract 309, props 85, security 123, blocks 149, mcp_smoke 44, deadline 22, none failed (sources was run again after the last mends, the others were not). The lint is clean.

## Doubtful or left

- **X costs time**: 2 to 4 s a page of some 30 replies, so a famous post takes 20 s for 250 to 320 of its replies. `SITE_THREAD_SECONDS`
  is the one number to lower if the developer finds it long.
- **On X the replies to replies seldom come**: the service gives those to the post. A message says how many it has and its address.
  Asking for each would be a request a reply; not built.
- **Whom an X reply answers has no key but the service itself.** The oEmbed does not say it.
- The largest Hacker News threads do not come whole: 6,480 of 9,274 comments in 20 s; 2,500 take 10.
- Answers stand by votes; some sites of Stack Exchange may put the accepted one first. Not checked: their pages are walled.
- Not tried live: a post on X that is an article (its text is not in the answer's `text`; it is then read as before).
- Bluesky and Mastodon: one request each to an open API of their own (`getPostThread`; `statuses/ID` and `statuses/ID/context`), some
  40 lines each over `threads.py`. Bluesky's host is known by its address; a Mastodon server is not, any host may be one, so its
  adapter needs a sign in the page or the address's shape (`/@name/NUMBER`). fxtwitter's sister service would do both, but is not theirs.

## Beyond the brief

The metas, stackapps, a closed question's reason, edit dates; an answer's own headings go two levels lower, so that the outline lists the
answers (it listed 13 headings from inside them on a question with 51 answers).

## The review

Opus, `high`. Two rounds, the second over the mends. The first found 19 things, two that had to be mended (a connection that
closes half way passed as a whole page; one ``` in an answer hid every later answer from the outline); the second one more (a tree cut in the
API's walk passed as whole). All mended, with checks, but for these; the last mends, a few lines, were not reviewed again.
Left as they are: an X post inside a thread has an outline of two rows (see the proposed `ROADMAP.md` line); the first bound on X is of each wait
on the socket, so a service that trickles can still cost the post; the API walk for Hacker News (65 lines) as a second reader, for it keeps today's way on when the page is refused.

## Debt met on the way

`answer.headings()` takes a line of ``` inside indented code for a fence, so an odd number of them in one answer's code hides the later headings
from the outline (seen by the reviewer on made data, on none of the saved threads). `docs/adding.md` names the toggle as known.

## Proposed lines

- `ARCHITECTURE.md`, the table of modules: `| threads.py | a discussion as text, for any site: who said what, when, to whom |`; the row of
  `siteapi.py` stands.
- `ARCHITECTURE.md`, Mechanisms: "**A discussion.** `threads.message()` for each message, `threads.write()` for the text; no other way of
  writing who said what. Copy `siteapi.stackexchange()`. A source that comes in parts calls `deadline.begun()` with the first: copy `x_post()`."
- `ARCHITECTURE.md`, Dependencies: `threads` loads `answer` (a name that imitates the answer's lines).
- `CLAUDE.md`, the map, `docs/fetching.md`: add "discussions".
- `ROADMAP.md`: "Bluesky and Mastodon as discussions"; "an outline with two or three headings over a very long text names only those,
  not where each piece starts (`answer._outline()`): an X thread of 300 replies has two rows".
