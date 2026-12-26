# Extraction: the rules that shape the text

Read this before changing an extractor's call, the choice among extractors, or a rule that runs after them: what
goes back from `page.md`, code blocks, the site's chrome, a `<noscript>` note, entities, headings, the headline put on
top, an article a script holds. What an agent is told of the extractors is in `references/engines.md`; how the
answer is cut into blocks is in `docs/answer.md`; every step's time bound is in `docs/deadline.md`. The rules below
run in the order they are listed, after the extractors and before `content.md` is written.

## The extractors

- **defuddle** (Node): the main content and metadata; the best coverage on framework docs. One worker a read
  (`scripts/ddworker.js`), loaded while the HTTP request is in flight. Before it sees the page:
  - inline elements lose their ids (a footnote's stays): its clutter list ("next-" among about 590 words) removed
    term links inside sentences, the WHATWG specs' among them;
  - an inline SVG it would pass through as markup becomes `[diagram: its labels]`;
  - a class that hides an element under a condition a desktop (1 280 px) does not meet (`max-lg:hidden`,
    `2xl:hidden`, `print:hidden`, a state's `group-hover:hidden`, not a pseudo-element's `md:before:hidden`) is
    taken off the element first; one it meets (`sm:`, `md:`, `lg:`, `xl:hidden`) stays on a block, so a block a page
    writes for a phone and for a desktop comes once, and a leaf of two words at most (a name's short form) is shown.
    The widths are Tailwind's default screens (`tabs._SCREENS`): a site that names its own is judged by them all the
    same (Spiegel's `sm` is a phone's, and its `sm:hidden` desktop blocks stay hidden);
  - a span that holds words beside a picture goes to it as a `<font>`: defuddle dropped the one as hidden and put the
    picture alone in the other's place (formula1.com's results named no driver).

  These rewrites, and trafilatura's cells below, read the page in one pass.
- **trafilatura** (Python): main content, metadata, robust charset detection. `trafilatura_text()` asks it for
  Markdown with its tables and without links (`include_links=False`), so its text has none and `page.md` has the
  page's links; and with its pictures (`include_images=True`), so a picture stands where the page has it
  (trafilatura 2.2.0 writes an inline picture and a figure's alike as `![alt](address)`). A table cell's own `<div>`
  of words with a link among them goes to it unwrapped: it took such a div for a menu and left the cell empty (Baidu
  Baike's laws).
- **readability**: the article's main block; html2text writes it as Markdown.
- **html2text**: the whole page as Markdown, the `page.md` artifact. Never wrapped: a wrapped line split a picture's
  address.

Which run: defuddle's own call and text first; `page.md`, the main block and the visible length in Python beside it;
readability and trafilatura side by side in processes of their own, only when defuddle is weak or missing.

What was weighed and is kept as it is:

- **The page is not cleaned before defuddle.** Its site extractors read inline scripts (the New York Times one reads
  `window.__preloadedData`), and the cleaned New York Times page lost 26 % of its text, for a small gain: p50 9 % fewer
  bytes. The extractors read the page as it came, but for the rewrites above.
- **The defuddle worker.** A warm worker, its modules loaded once, parses a heavy page in 0.8-1.9 s instead of the
  CLI's 1.6-3.4 s, and a normal page in 0.03-0.25 s instead of about 0.9 s. Its warm-up (the JIT warmed on a built-in
  page while the HTTP request is in flight) stays: dropping it was measured and not taken. The record has 66 ms on
  one side and 50 ms on the other and does not say which is which: a difference no read would feel either way. A V8
  snapshot of the worker is not possible: the snapshot builder cannot require user modules.
- **trafilatura's `fast` mode stays off** (`TRAFILATURA_FAST` in `scripts/engines.py`). It skips trafilatura's own
  readability and justext fallback: 25-40 % faster, and the same text on 13 of 14 pages, but on aozora (a Japanese
  novel) it kept 16 %. On 38 pages where defuddle was weak (of 202) it changed which text won on 4 and saved tens of
  milliseconds, since the process's import dominates. readability alone won one of them (danluu) and costs nothing,
  run beside trafilatura. Both stay, with no fast mode.
- **html2text is not the cost of extraction**: 3.9 % of its time (p50 0.02 s, p99 0.26, max 0.39 on the development
  machine; defuddle 92 %), so replacing it gains nothing outside huge pages. The Rust `html-to-markdown` 3.20 is 2-5
  times faster (the 16 MB HTML spec in 2.1 s against 5.1) and keeps tables and code fences, but drops some pictures
  and links on small pages (joelonsoftware: 1 picture of 7): not taken, for want of a quality check and a decision on
  the dependency.
- **turndown**, defuddle's own Markdown, costs 2-5 % of defuddle's time (apnews 809 ms with Markdown against 782
  without; Wikipedia's Moscow 1 391 against 1 344), and html2text of defuddle's HTML differs from its text (Jaccard
  0.62-1.0). It is kept.

**A page over 3 MB of HTML** (`HUGE_HTML`, counted once more without its scripts and styles: `is_huge`) gets no
article extractor: `page.md` is the text, from html2text and
`crude_text` side by side in processes of their own (`signals.huge`; `--alternate` still runs them all). An article
extractor took 155 s and 1.2 GB on the HTML spec (16 MB) and 55 s on ECMAScript (7.8 MB); `page.md` alone takes 10.5
and 5.8 s on a fast machine, and `content.md` had come out at 95-100 % of `page.md` anyway.

## Never one extractor's word alone

`main/visible` below about 0.35 means the text is a fragment; `page.md` already holds the rest, so no second network
call is needed. The status and the answer's `maybe a fragment` line follow from it (`SKILL.md`, Status and advice).

## The extractor only suggests: the block rule (`scripts/blockrule.py`)

A block of `page.md` that is not in the text - fewer than half of its 5-word runs are there - goes back after its kept
neighbour when it is prose (25 words or more, under 30 % links, not a banner), code, a table (not a layout table of
links) or a captioned figure; a heading goes back with its section. Menus, link lists, fragments and cookie banners
stay out, and the header says `outside the text: N KB`. The rule accepts some page furniture and repeated paragraphs
as its price: without it whole sections were lost.

- **Measured**: on the 60 extracted pages of a measured corpus 23 change: 22 of 59 ordinary ones gain 95 KB in all
  (+2.1 %), and RFC 9110, where trafilatura kept 5.5 KB of a 470 KB page, goes from 5.5 to 374 KB. At worst 0.3 s a
  page.
- **Spanning tables.** defuddle keeps a table with a `colspan` or `rowspan` as its HTML, which the rule cannot compare:
  `scripts/mdtable.py` writes it in defuddle's own table form first (a spanning cell's text in the first column of
  its span, the rest of the span empty, so the words are `page.md`'s in their order), and no copy of it comes back. On
  290 pages with such tables, 149 of 170 became Markdown, the rest code examples; 134 copies stayed out.
- **A paywalled page.** A page says so in its own data (`paywall_signal`), never by the name of a class: `paywall`,
  `meteredContent` or `piano` fired on 49 pages with no marker, three of them free news. Nor is a sign-in read from a
  title alone. On a page that says it is paywalled nothing past the text's last block comes back: there `page.md` is
  the site's (the paywall's prompt, other articles' teasers, the imprint), while the open part's own standfirst or
  caption before or inside the text still does. On 91 paywalled pages a rule of no blocks at all would have lost the
  open part's own paragraphs on 12 (standfirsts, first paragraphs, embedded posts; two of them Il Fatto Quotidiano's
  whole articles, which trafilatura left for the site's news feed) and captions or pictures on 6 more.
- **Price cards.** A heading the text keeps with nothing under it takes back its section's short lines that hold a
  figure (Shockbyte's `## Dirt`: `1GB RAM`, `60% Off For Life`, `$3.99$1.59/Monthly`), on a page with two such
  headings or more - one alone is a teaser's or a widget's - and each card keeps its own copy of a line they share. On
  1 611 saved pages (the corpora and 20 pricing pages read live) it changes 3: Shockbyte's plans, HashiCorp's
  downloads and a W3C example form; no decision of the read changes. Cards an extractor drops whole, their headings
  too, stay in `page.md` (Apex's and Hetzner's plans; trafilatura 2.0 drops a grid of cards so): `ROADMAP.md`,
  dropped-content.

## Code is the page's `<pre>`, spaces and tabs (`blockrule.code_lines`)

After the block rule. trafilatura 2.0 - the newest a Python 3.9 installs - writes every code line flush left and folds
the spaces inside it, and makes a `<pre>` with no `<code>` one line of prose (2.2 does the last on runoob's pages);
defuddle writes a tab as four spaces and trims a block's first line, dedenting the rest (git's ASCII diagrams).

- A fenced block whose lines are a `<pre>`'s of the HTML, whitespace aside, takes the `<pre>`'s lines (its tags out, a
  `<br>` a line's end), and a paragraph that is a `<pre>` of two lines or more word for word becomes it, fenced. Two
  `<pre>` that differ in their spaces alone leave the block as it was (PEP 8 closes a list two ways).
- `page.md`'s copy is not the source: html2text puts a `<pre>` inside a list more than 4 spaces in (27 of 1 002 blocks
  came out too deep).
- trafilatura 2.2 writes the next paragraph on the line after a closing fence, which made the code and the paragraph
  one block: a blank line goes after such a fence first (`blockrule.fences_apart`).
- A fence opens and closes by CommonMark's rule (`blockrule.fence_after`): a line of its own character, as many or
  more and nothing else, closes it, so a four-backtick block that shows a ```` ``` ```` fence is one block of code.

Measured: under Python 3.9 with no `--setup` trafilatura's text is the answer on 1 413 of 1 591 saved pages and kept
none of the 492 indents its code needed; the rule changes 1 214 blocks on 73 pages, each then the page's `<pre>` as
lxml reads it, and with `--setup`'s engines 182 of defuddle's on 17 and 20 of trafilatura 2.2's on 2.

## The site's chrome before the text goes (`scripts/sitechrome.py`)

After the block rule. An extractor keeps a template's `{{ message }}` (trafilatura, GitHub's), and the block rule puts
back a block the text lacks, a site search's hint among them (statistik.at, the Bank of Russia).

- **What goes**: a block the page's HTML holds only in its chrome - a nav, an aside, a form, a search, banner or
  contentinfo region outside the article or main; a header or footer that no sectioning element holds and that does
  not hold the h1; a dialog, a template - and not in the rest of the page leaves the text when it stands before the
  text's first block of the page's own.
- **Limits**: a region that holds a third of the text is around it, not beside it (a form around the whole page); a
  tab's marker stops it; it never takes more than it leaves. `page.md` keeps those blocks, `outside the text` counts
  them, and their words still count for the fragment line.
- **Nothing is chrome for being hidden**: a collapsed section, an inactive tab, a select, an element with the `hidden`
  attribute are the page's. The trim took hidden elements at first, and would have taken a hidden FAQ answer that
  stood first; the price is that GitHub's hidden notice "You signed in with another tab or window" stays first. This
  is the trim's rule alone: an extractor may still drop what a page hides, of a block's two copies for two widths the
  one a desktop hides stays hidden (shown, it came twice), and a browser read's `page.md` has only what shows, with
  the tabs, the `<details>` and the collapsed regions of the main content (`docs/fetching.md`, Which browser). What a
  read does with hidden text is to be thought over anew: `ROADMAP.md`, hidden-text.
- **A site's notice is no chrome**: nature.com's banner, GOG's "you're using an outdated browser",
  NIH's notice on PMC, a region labelled Alert stay in the text. A kind of chrome for them took GOG's banner alone on 1
  599 saved texts and a story's own lede in three rounds of review, and one or two sites' chrome is not trimmed.
- A region's tags are read in one scan (`tabs.strip_tags`).
- **Measured**: on 1 580 saved pages 86 texts lost 125 blocks (24 KB), each looked at; no first paragraph went, no
  status or fragment line changed; 0.01 s a page, 0.25 s at most (a 1.8 MB page).
- **Not taken**: keeping the chrome's blocks out of the block rule everywhere. It kept out 872 blocks on 517 pages,
  but 129 short articles fell under the fragment line's 35 % (the menus they lost had been counted among their words)
  and two pages became login pages.

## A `<noscript>` note is no text (`noscript_notes`)

After the chrome's trim. NVIDIA's "This site requires Javascript in order to view all its content", Disqus' "Please
enable JavaScript to view the comments": a browser with scripts never shows a `<noscript>`, and the extractors kept
the sentence in whole texts.

- A note names JavaScript in 60 words or fewer and says little else. It is not a lazy picture's fallback, not a
  page's own fallback (a table, a list, code, a form, figures: a chart's "requires JavaScript. The figures:" and its
  table; bsky.app's profile beside "Enable JavaScript"), and not a wall's words (Cloudflare's "Enable JavaScript and
  cookies to continue", which the status reads).
- A block of the text or of `page.md` that is a note's words and not the rest of the page's goes. The `<noscript>`
  tags are paired in one pass, as a browser that runs scripts reads them, and so are a note's `<style>` and `<script>`
  with their closings, before its words are read.
- The extractors read the page as it came: taken out of the HTML before them, a Yahoo News page's note tipped the
  extractor's pick from a text of 198 words to one of 36.

## A character written as an entity is the character (`engines.refs_as_characters`)

Before html2text. html2text takes a reference for a piece of text of its own and writes a space before the piece that
follows text inside emphasis: `<b>caf&eacute;</b>` came out `**caf é**`, `<b>don&rsquo;t</b>` `**don ’t**`. A
reference for one character beyond ASCII is written out first, as on a page that writes the character itself;
`&lt;`, `&amp;`, `&quot;`, a space of any kind, the bidi marks and an ASCII character by its number stay html2text's.
On 2 122 saved pages 98 `page.md` files change, 157 lines.

## A heading's words are its line (`engines.headings_unwrapped`)

For `page.md` and readability's text. html2text ends a heading's line at a block element inside it: Wanderlog's
`<h1><div>question</div></h1>` came as a lone `#` and the question as a paragraph. The block elements inside each
`<h1>`-`<h6>` are unwrapped first; an empty heading (an icon, a logo, an anchor) stays as html2text writes it, the
paragraph after it a paragraph. On 1 591 saved pages 95 `page.md` files change, each changed line a heading's own
words.

## The page's headline on top (`page_title_on_top`)

The last step before `content.md` is written, after every signal; the pictures' lines are counted again after it.

- **When**: an extractor's text whose first 30 lines say neither the page's h1 nor its title - defuddle leaves out an
  h1 outside the page's main part, trafilatura a dictionary page's word - gets the h1 as `# ...` on its first line.
- **Which line**: the title, when the page has no h1, or the h1 is the site's - the address's own words (a logo),
  og:site_name's, in the site's `<header>` (no `<article>` or `<main>` around it, as the parser has them: not one a
  script's string or a comment opens), a tagline sharing no word with the title's first part - unless it is the
  title's first part itself, or shares no word with the title (a widget's heading).
- **When nothing goes on top**: the text says the title's first part as a line or in a row (Node's "## File
  system"). A name is said by four fifths of its words, by its letters in a row, or by a line that is the name with a
  site's name around it (the same test decides whether a reader's text gets its title on top) - its links' addresses
  and its pictures aside. A title that is the site's name alone is no title (Medium's).
- **Which h1**: the page's first that is a tag of the page. One in a script's string, a comment, a template, a
  `<noscript>` or a `<textarea>` is none (opec.org's search script builds one in strings).
- **What it does not change**: the line is the page's headline and no word of what the status weighs. The status, the
  login state and the loading stub read the text as the extractor gave it (a stub of three words stays `empty`).
- **Measured**: 187 of 1 013 saved texts take such a line. How loose the test for "the text says it already" is:
  `ROADMAP.md`, headline-and-date.

## An article a script holds is drawn first (`scripts/lake.py`)

Aliyun's developer articles keep the article as a Lake document (the format of Yuque's editor) in a JavaScript
string, `GLOBAL_CONFIG.larkContent = '<!doctype lake>...'`, beside the empty `<div id="lark-content">` the site's
viewer draws it into. The server's HTML, and a headless browser whose viewer did not run, had the menus and the footer
alone, where a user's browser showed the article.

The read puts the document - its escapes undone, its cards (code, pictures, tables, rules) made the tags they stand
for - into that empty element of the HTML and of the browser's DOM, before any extractor or `page.md` sees the page
(`signals.script_document`). A viewer that drew it already leaves nothing to draw. Yuque's own pages fetch their
documents with a request of their own: there is nothing in their HTML to draw.

Measured: 16 articles of developer.aliyun.com (16 of the 23 that answered held one; the others are server-made
Markdown) went from 29-30 words of footer, a fragment shown as `page.md`, to their articles, whole and shown as
`content.md`: 98-100 % of the document's words, defuddle's text on 15 and readability's on 1.
