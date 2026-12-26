# Tabs, sections and selects: what is marked, and how

How `scripts/tabs.py` finds a page's tab sets, collapsed sections and selects and marks them in the text. Read it
before changing what is marked or which tab counts as shown. What an agent reads of the markers is
`references/answer.md`, "Tabs, sections and selects".

`tabs.mark()` runs on the HTML before the extractors, and again with `page=True` for `page.md`. The extractors read
the HTML, so without it a hidden panel came into the text with no word of it, or not at all, and the labels went with
the buttons and lists they stand in (defuddle drops every button, label and select, and whatever is marked hidden).
The words of the states live in `STATE` alone, so they change in one edit. A page over `MAX_HTML` (3 MB, as
`readpage.HUGE_HTML`, above which no extractor runs) is left as it is.

## What is marked

Only the main content's: nothing inside a nav, a header or footer, an aside, a form, a dialog or a template, by tag
(`OUT_TAGS`) or by role (`OUT_ROLES`). A select whose every option is a language by its own `lang` is the site's
language switcher, and goes.

- **A tab set** is `role=tablist` with its `role=tab`s and their panels: by `aria-controls`, by `aria-labelledby`, or
  the tabpanels in order. One panel inside the list that no tab names is the selected tab's, and a list that holds
  panels no tab claims keeps them - its tabs become their markers, never the list itself. A set of links is
  navigation and stays as it is.
- **A section** is a closed `<details>` with a summary, or a button with `aria-expanded` whose `aria-controls` region
  the page holds as text - not a menu of links or a form folded away (a responsive menu, a feedback popover). A button
  that is a heading's is an accordion's, and its region is a section whatever it holds: a list of files there is the
  page's (statistik.at's "Historische Daten"), and its links come under the marker even when the extractor dropped
  them (the block rule's `links`). On 1 602 saved pages the 8 regions of links behind a heading's button were all
  content, and the 49 behind other toggles menus.
- **A table whose header cell holds two to eight buttons and nothing else** has tabs of its own: the shown tab is
  named above the table, the others below it (Groq's plans).
- **A select** names its chosen option and `SELECT_ALSO` (5) others, then how many more.

## Which tab is shown

The first rule that holds:

1. the tab with `aria-selected`;
2. else the one with `data-state=active`;
3. else every open section of an accordion: a panel marked `collapse in` or `collapse show` (`collapse` alone is
   closed), else as its heading's `aria-expanded` says, on the heading or on its toggle;
4. else every panel of a list with `aria-multiselectable="true"`: several may be open;
5. else the one panel not hidden;
6. else the first.

When every heading says closed, none is shown.

## What a panel keeps

A panel keeps its place and its attributes, but those that hide it. A hidden panel's text goes into `content.md`
under its marker unless it is over `PANEL_LIMIT` (4 096 bytes): then it stays in `page.md`, and the marker names its
line there (`TOO_LONG`). The largest hidden panel of the 34 pages measured was 3.4 KB. `page.md` has every panel under
its marker, the browser's copy too. The engines are weighed without the markers and without the text they did not see
before, so no engine is chosen by them.

## What is not marked

Tabs made of radio inputs and CSS alone (MkDocs Material, sphinx-inline-tabs), groups of buttons outside a table's
header (on the 34 pages most were feedback buttons, toolbars and players), and the short panels of a tab box an
extractor drops whole (Docusaurus's examples: their code and prose come back by the block rule, with their markers; a
five-word panel does not). `ROADMAP.md`, dropped-content, has them. A tab that loads on click is named, not fetched:
the skill clicks nothing.

Nor is a page a site serves as Markdown (`server:markdown`, asked for first by `readpage.ACCEPT`): no HTML is read,
and the Markdown holds what the site put in it. In November 2026 Next.js's installation page held its shown variant
alone (pnpm and TypeScript, none of the npm, yarn, bun or JavaScript panels), and pip's held every panel of its
radio tabs, 978 words where 516 show, with no marker.

## Clicking, measured and not done

Every control of the main content that only discloses - a tab not selected, a button with `aria-expanded="false"`
that is no link, menu or form control, a closed `<details>` - was clicked in turn in Chromium, as the browser step
loads a page, and the text that came into view compared with the HTML's: on the 34 pages, on the 54 of the
acceptance bench that loaded, and on 10 of the 34 under an emulated Celeron (November 2026).

- What a click adds: of the phrases it brought into view, 81 % were in the HTML already on the 34 pages and 53 % on
  the bench - text the markers now give with no click (90 to 100 % on Notion's, DigitalOcean's and Slack's prices
  and kubectl's install). 37 of 90 hidden tabs of the 34 pages had no panel in the HTML (shadcn's and Next.js's
  31, Stripe's 5, Groq's 1), and 10 of 28 on the bench and other saved pages. On the bench most
  of what a click added was menus: Steam's review filters, GitHub's "..." menus, discuss.python.org's popovers. So
  clicking would buy the panels some libraries draw only when opened (code for another package manager, a
  dashboard's other tabs) and what a few sites fetch on a click: a few pages, most of them documentation with code
  tabs.
- What it costs: a click on the 34 pages took 213 ms to a quiet DOM at the median, 1.67 s at p90, 2.8 s at most;
  a page took 0.2 to 30 s (Node's 60 summaries of `fs` 13.4 s, DigitalOcean's 33 FAQ items 28.6 s), where the
  browser step has 20 s. The Celeron added 0 to 30 %: the time is the page's, not the CPU's.
- What went wrong, all seen: a click replaced the controls found (shadcn's tabs vanished when one opened), and each
  stale one waited Playwright's 30 s; `aria-expanded` names menus and pickers as well as sections; a covered or
  off-screen control needed the DOM's `click()`, which skips the pointer events some libraries listen to (Radix's
  `mousedown`), on AWS 8 of 11 clicks, MS Learn 10 of 13, Stripe 7 of 9; opening one accordion section closed
  another; a click rewrote the address (MS Learn, Google Cloud), the same document each time.
- What it would take: the browser for every page with a closed control in its main content (it runs today only
  where the HTTP text is weak), one state at a time with a fresh look after each click, a bound per click and per
  page, and a filter for menus and pickers.

The 34 pages: Google Cloud's SDK install, Groq's rate limits, its console's limits and its prices, Android's activity
lifecycle, Terraform's install, MDN's `<details>`, the AWS CLI's install, Docker's Ubuntu install, Stripe's
accept-a-payment, Docusaurus's tabs, FastAPI's request body, Bootstrap 5.3's accordion and navs, GitHub's, Linear's,
Slack's, Notion's and DigitalOcean's Droplet prices, kubectl's Linux install, MS Learn's Blob storage quickstart for
Python, Next.js's installation, Node's `fs`, pip's installation, Go's `net/http`, trafilatura on PyPI, shadcn's tabs,
Vue's reactivity fundamentals, gov.uk's learn to drive a car, PyCharm's prices, the NHS's flu, the W3C's accordion
and automatic tabs examples, and W3Schools' tabs.
