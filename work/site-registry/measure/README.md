# read-page beside other tools: a trial of 2026-12-28

Made in an hour to see whether the skill's aim is met: does the aggregate read better than the single tools, many of which
it holds. A trial, not yet an instrument: one run, the scripts here are to be rewritten in `tools/` if the item is taken up.
The skill: 0.5.5 (a5389c0). The machine: Windows 11, a home network.

## 1. The text chosen from saved HTML: WCXB, its held-out half

[WCXB](https://github.com/Murrough-Foley/web-content-extraction-benchmark) (CC BY 4.0; arXiv 2605.21097): 2008 pages of seven
kinds with the main text marked, 511 of them held out; 505 of those have a text. No heuristic of ours was tuned on it. 139 of the
511 stand byte for byte in the practice half too: a rule tuned on that half is judged on the other 366 alone.
Nothing is fetched: a page is a local file (no browser, no reader). Marks of Markdown and link targets are dropped alike for
all. "Shown" is the file the answer shows: `page.md` on 17 pages, else `content.md`. In brackets: 95 % of a bootstrap.

| Tool | loses over 20 % of the words | more extra than text | recall | F1 |
|---|---|---|---|---|
| read-page | 3.2 % (1.6-4.6) | 16.6 % (13.3-20.0) | 97.1 % | 83.2 |
| Firecrawl Local 0.1.1 | 1.4 % (0.4-2.4) | 14.7 % (11.7-17.8) | 98.5 % | 83.5 |
| defuddle | 13.1 % | 7.7 % | 90.7 % | 86.4 |
| trafilatura 2.2.0 | 19.2 % | 7.1 % | 88.3 % | 86.2 |
| readability-lxml 0.9 | 29.9 % | 11.5 % | 75.9 % | 76.8 |

- **Counted anew on 2026-12-29**: the first count left out the alt texts of our pictures and took those of Firecrawl Local and defuddle
  for extra text (81.7 and 85.3). By the mended count Firecrawl Local and the skill are level (-0.3 for us, 95 % from -1.3 to +0.8); with
  both texts read by a Markdown parser Firecrawl Local is ahead, 83.7 to 81.5 (-2.2, from -3.4 to -1.0). It keeps more of the text,
  beyond chance under each way of counting.
- The benchmark's own table for this half: rs-trafilatura 0.903 (Apache-2.0, by the benchmark's author), trafilatura 0.841,
  Resiliparse and dom-smoothie 0.817, Readability 0.736.
- By kind, pages that lose over 20 % (ours / defuddle / trafilatura): article 0 / 3 / 4 %, product 0 / 33 / 26 %, forum
  4 / 14 / 43 %, service 5 / 30 / 37 %, documentation 5 / 2 / 17 %, listing 18 / 36 / 26 %, collection 15 / 30 / 64 %
  (counted on `content.md`).
- **Where our extra text comes from**: when the engine is `main` (33 pages) F1 is 0.57 where trafilatura alone has 0.81:
  the whole block with the site's menus is taken. The best of our own three candidates by hindsight would give 0.915.
- Text under tabs and sections: 28 of the 511 pages, 96 pieces. defuddle holds 86 % of them, trafilatura 75 %; neither says
  that a piece was hidden, nor whose it is.
- Time for the 511 pages: ours 99 s with eight at once, Firecrawl Local 3 s.

## 2. Live pages

120 addresses drawn at random (seed 20261228) from
[scrape-content-dataset-v1](https://huggingface.co/datasets/firecrawl/scrape-content-dataset-v1) (MIT, October 2025). A bad
ruler: its snippets are 14 months old, hold menus, some were machine-translated; so only the 66 pages count where at least
one tool had half of the snippet.

| Tool | nothing obtained | share of the snippet |
|---|---|---|
| read-page `--allow-external` | 3.0 % | 75.8 % |
| read-page | 16.7 % | 64.3 % |
| Firecrawl Local, its cloud off / auto, no key | 18.2 / 19.7 % | 67.6 / 66.2 % |
| Jina Reader, no key | 22.7 % | 62.7 % |
| crawl4ai 0.9.4, whole / pruned | 24.2 % | 66.0 / 61.5 % |
| trafilatura / defuddle, each with its own fetch | 42 / 44 % | 43 / 41 % |
| the official fetch MCP server | 53 % | 34 % |

- Statuses of the 120: at home ok 89, blocked 16, not_found 7, error 7, empty 1; with `--allow-external` ok 106, blocked 10,
  not_found 2, error 1, empty 1.
- The median time of a page is the same: 2.4-3.4 s ours, 3.0-3.8 s Firecrawl Local.
- To look at: `mtkxjs.com.cn` loses the authors (links to `javascript:void(0)`) from `content.md` and says nothing of it, they
  are in `page.md`; `raspberrypi.com` is a Cloudflare check for us and open to crawl4ai.

## 3. The acceptance bench's pages with a fact (63, of them 34 held out)

Ours 61 (held out 32; the two others are walls, and it says so), Firecrawl Local 48 (29), trafilatura 34 (20). Firecrawl Local
has no captions of YouTube, nothing of npm, Medium and X, no archive for a dead site, an arXiv PDF came out empty, and it
says nothing when a page is a "not found" one. Half of this list is what we tuned on.

## 4. The agents' reading test

[agentreadingtest.com](https://agentreadingtest.com/), 20 points, Haiku 5.5, one run each: with Claude's own web tool 13, with
read-page 19 (all 16 marks; neither noticed the unclosed code fence). The text of Firecrawl Local holds the 16 marks too, but the
tabs' names stand apart from their texts.

## Traps

- Score what the answer shows, not always `content.md`.
- `timeout` in Git Bash kills the child first: a read cut so looks like one that printed nothing.
- Firecrawl Local has no ready program: Rust of 2025 or later and a C compiler, twenty minutes on this line.
- Paid services (Firecrawl's cloud with a key, Exa, Tavily) were not asked: the credits are the developer's.
