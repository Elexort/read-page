# What the marketer starts from

Candidates that the lead noted on 2026-11-28; none is checked, and nothing here is a claim until it is measured. What
the maintainer accepted is in `ROADMAP.md` (`marketer`, `toward-release`).

## Audiences

Developers who work in agent harnesses (Claude Code, Cline, Codex, goose, Zed, OpenCode and others); people who build
their own agents; people who run weak or local models; teams that need documents (PDF tables, scans, office files) read
by agents.

## Where read-page lags

They shape what is claimed, and those that hold go to the lead.

- The full install with `--setup` takes 0.85 to 1.0 GB of disk (`references/engines.md`) and a minute or two; the core
  works without it.
- It does not click or fill in pages for an agent. A tab that loads only on a click is named, not read.
- It runs on the user's machine: there is no hosted API.
- A heavy page through the browser takes seconds, and a long PDF's tables take more on a weak laptop.

## Whom to compare with

For each: what it is, its positioning and claims, its pricing, what it does better and worse than read-page, the version
and the date.

- **The harnesses' built-in readers**: Claude Code's WebFetch, Cline's web fetch and browser, Codex's web tools, goose's
  extensions, Zed's fetch, OpenCode's webfetch, Cursor's and Windsurf's web context.
- **MCP servers**: the reference fetch server, Playwright MCP, browser-use, Puppeteer servers.
- **Services**: Firecrawl, Jina Reader, Exa, Tavily, Diffbot. read-page can use some of them with the user's own key,
  but none by default.
- **Libraries and tools**: trafilatura, readability, defuddle, markitdown, crawl4ai, pandoc. read-page itself uses some
  of them inside, and the comparison has to say which.
- **Other agent skills** that read the web or documents, in the skill registries and marketplaces.

## The comparison, to be planned with the lead

- One set of hard pages for every tool, on the same day, with the versions noted: tabs, walls, soft 404s, script-built
  pages, PDFs with tables, scans, other languages, long pages under a harness's cut.
- To measure: the share read right (the facts found), honest statuses against silent failures, characters and calls per
  answer, time, and what the tool needs installed.
- The method is published, so that anyone can run it again, and the places where read-page loses are named.

## What could be counted

Stars, installs, issues, mentions, the bench's numbers: the marketer proposes what to track and how, the maintainer
decides.
