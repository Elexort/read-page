# The answer, its files and its rules

What `SKILL.md` says in a line, in full: the answer and the files it points at, every status and flag, the first
line's engine, privacy and the network, the cache, the limits, cookies, pictures and tabs. Video has its own file,
[video.md](video.md); so do documents, [documents.md](documents.md), and the MCP server, [mcp.md](mcp.md).

## The answer

`readpage.py URL` prints a header, then the text: whole when it fits, otherwise an outline with line numbers, the
first block and the command that goes on.

```
read-page · ok · defuddle · content.md 24.7 KB, 389 lines · 1.9 s
files: /tmp/read-page-1000/pages/example.com-9c1f… (content.md, page.md, manifest.json)
outline (line, heading):
      1 ## Installation
     27 ## Configuration
      …
── content.md: from line 1 of 389 ──
(the text)
── next: line 127 of 389 ──
python3 -X utf8 "/home/me/.agents/skills/read-page/scripts/readpage.py" "https://example.com/a" --allow-external --from 127 --file content.md
```

### The header

The first line says, in this order: the status, the engine that made the text (see
[What made the text](#what-made-the-text)), then where they apply who made a video and when, `maybe a fragment` or
`paywalled`, a video's subtitle track, `archive copy of DATE`, a guessed charset, the file and its size,
`from cache`, `partial`, and the seconds taken.

Then a row each, when there is something to say:

| Row | What it says |
|---|---|
| `url:` | where the read ended when a redirect led elsewhere ([Redirects](#redirects-and-whose-copy-the-text-is)) |
| `reason:` | the rule behind any status but `ok` |
| `certificate:` | the server's certificate was not accepted and the page was read all the same (below) |
| `files:` | the page's folder and what is in it |
| `outside the text:` | what only `page.md` has ([What made the text](#what-made-the-text)) |
| `ignored:` | a flag or a value that was left out, and why ([Exit code](#exit-code-and-flags-that-are-not-read-pages)) |
| `environment:` | the skill's own environment failed to start, so this read ran in the machine's Python |
| `document:` | what a document's reader left out or could not read (below) |
| `screenshots:` | why `--screenshots` took no picture or stopped early (below) |
| `ocr:` | `--ocr N`: the picture, the engine and the pass, or why there is no text ([Pictures](#a-pictures-text---ocr-n)) |
| `advice:` | the next step, on any status |
| `missing:` | a tool this machine lacks for this read, and what installs it |
| `improve:` | what would make this read better: a tool, or a paid reader's key |
| `note:` | a continuation had to read the page again, so its lines may have moved ([Going on](#going-on---from)) |

- `certificate: not verified: it has expired (host); the text may have been changed on the way` (`signals.tls`): a
  public page is read past a certificate that this machine does not accept - expired, another host's, or of an issuer it
  does not trust, as a national authority's or that of a proxy that opens TLS and whose root is not installed - but who
  answered is then not known. Such a request carries none of the site's stored cookies, and none that it sets is kept.
  Where the text came from the browser, a reader or the archive in the end, which get the page by themselves, the row
  says so. A failure of the connection is never taken for the certificate's.
- `document:` is what a document's reader says of what it left out or could not read: parts that do not unpack, a
  table cut at its caps, pictures past its limit or in a format no browser shows, its time run out, its own error
  (`signals.document_note`). `missing:` is what this machine lacks, never that.
- `screenshots:` stands only when `--screenshots` took no picture (`none taken`) or stopped early (`stopped early`,
  beside the screens that came) because a step of the page failed: it names the step and what it said
  (`signals.screenshots_failed`).
- `missing:` and `improve:` are two lines at most, `missing:` first, on every answer, a cached one too.
- `improve:` names a paid reader's key only where the server refused this read and its text came out missing or
  weak - `blocked`, `empty`, an `error`, a fragment, or under 400 characters -, never beside a whole text the browser
  or a free reader got.

### The lines around the text

Above the text stands `── content.md: from line 1 of 389 ──`, every block alike, a text that fits too
(`from line 1 of 12`). It names where the text starts, never where it ends: the end is named only by `next:` and by
`EOF`.

Below it, while text remains, `── next: line 127 of 389 ──`, and on a line of its own the command that reads on,
literal, so that it can be copied whole: the interpreter, `-X utf8`, the script by its absolute path, the address in
double quotes, the flags that matter if the page must be read again (`--allow-external`, `--alternate`,
`--deny-images`, `--download`), then `--from N --file F`. `--chars C` stands before `--file` where the size is
asked for or the calling program is not known ([How much](#how-much-one-answer-holds)).
It runs as printed in bash, PowerShell 5.1 and 7 and cmd; its paths are in the locale's letters, as the `files:` line
names them.

- An address or a script path that a shell would misread inside double quotes - one holding `"` or the
  three quotes PowerShell takes for it (“ ” „), `$`, a backtick, `%` or a backslash, a control character, or what a
  shell of the locale could not write back to its bytes (U+FFFD, a lone surrogate) - gets words instead of the
  command:
  `the same command with --from 127 --file content.md`: run the read's first command again with those
  flags added, and without `--refresh`, `--screenshots`, `--ocr`, `--json` and `--force-external`
  where it had them - no continuation takes those.
- An address whose percent-escapes alone stand in the way (cmd reads `%` there) - what a browser copies of a page
  named in Russian or Chinese, a query with a space - is named as the address that asks for the same thing in plain
  letters, `"https://ru.wikipedia.org/wiki/Москва"` for `…/wiki/%D0%9C%D0%BE…`: both are one page with one saved
  copy. One whose escapes cannot be said so (`%2F`, `%25`, `%22`) gets the words.

When the text ends in an answer, a short page's too, its last line says so:
`── EOF content.md: lines 352-389 of 389 ──`. A stray `──` on the command line (a decoration copied with the command)
is left out and named on the `ignored:` line.

### A page's line that imitates the frame

A page's own line that imitates one of these lines - a fake `EOF`, a fake `next:` with a command under it, the
header's rows beside them - is blanked: in `content.md` and `page.md` as they are written, and in an answer of any
other file. An empty line stands in its place, so that no line number moves. Otherwise the page's text would seem to
end early and go on as the user or as this skill.

Not covered: the frame's meaning in other words, and a look-alike letter that Unicode's confusables do not list. What
gets past is still the page's words, as SKILL.md's Rules say: the command under `next:` is always this skill's own
read of the page being read, with nothing after it.

### The outline

The outline takes at most 2.5 KB: every heading when they fit, else as many levels, from the top, as fit. When
those give fewer than 12 rows and there are finer headings (a book's title over its chapters), the next level down
is listed, thinned evenly, the coarser rows kept, and a last row says how many are left out between them. Either way
the outline reaches the end of the text.

- `outline (line, heading):` - each row is a heading and the line it stands on.
- `outline (line, first words):` - a text with fewer than two headings gets a row per block, thinned the same way:
  where a block starts and its first words, a sheet's row or a paragraph's start, not a heading.
- `434 [page · 10] Key messages` - in a PDF's text each row names its page, and its first words past the page's
  markers and its running lines (a line three pages or more start or end with, such as the report's title over every
  page).
- `211 [rows · the last 10 of 217 start here] | Feb.26 | ...` - a table of more than 60 lines (a sheet's, a PDF's laid
  out) has its last 10 rows named at their line, among the rows in line order, in a third of the outline at most: a
  time series' newest rows are its last.

### How much one answer holds

As much as the program that ran the command passes on to its model whole, in the unit that program counts, the header
and the lines around the text included. The skill knows the common agent programs and their limits (the table at the top
of `scripts/callers.py`, with the day and the way each was checked) and tells the program by its process and its
variables, over MCP by the client's name.

- A page that fits comes whole in the first answer. A longer one begins with the outline and a piece of at most 7 900
  characters and 9 980 bytes; each `--from` then gives the largest piece the program passes on, 50 000 characters at the
  most.
- For a program that is not in the table, whose limit depends on the model, or whose signs contradict each other, an
  answer holds at most 7 900 characters, 9 980 bytes and 495 lines, which the known programs pass on whole (Antigravity's
  shell but for a text of very short lines). English text meets the characters first, Cyrillic and CJK text the bytes.
  The command under `next:` then names `--chars 7900`: whoever knows that more comes through raises it there.

`--chars C` sets the size by hand: at most C characters (UTF-16 units) and as many bytes (9 980 at the least), whole
lines, C x 495 / 7 900 of them, up to 150 000; never more than a known program passes on. It works on a first read,
`--from N` and `--from "text"` alike, and the command under `next:` carries it on. It is the way back when an answer came
cut all the same - a setting of the program's lowered, say -, as SKILL.md says. Under 7 000 it is a glance: the header, a
line or more of the text, and a `next:` in the usual size. A value that is no number, or past what was used, is named on
the `ignored:` line.

A block ends where a paragraph does - at a blank line, or where a hard-wrapped paragraph ends (a PDF's text has a
blank line only between pages) - so the next block starts it whole; a paragraph longer than a whole block is cut where
the block's lines run out. A heading goes with what it heads: a block ends before it rather than on it. So a block
is often somewhat shorter than the limit.

`--to` is no flag: `--to 120` is left out and named, `--to 120 (gone: --chars sets the size)`, and the read goes on.

### Going on: --from

`--from N` prints the block that starts at line N - the next one, or a heading from the outline - from the saved
copy, with no new request for the page (its block's pictures come, see [Pictures](#pictures)). Without `--file` it
goes on in the file read last; `--file` switches it. The files stay in the page's own folder of the cache, under the
system temp folder, which the `files:` line names; to keep them, copy that folder.

- If the saved copy is gone (its folder cleared), the page is read again from line 1, and a `note:` line says the
  lines may have moved. A continuation never sends the address to a public reader: `--force-external` is ignored
  there.
- A view the read has not (`--file page.md` of a PDF's read) goes on in its own text, said in `advice:`.

`--from "text"` starts at the first line that holds a piece of text, whitespace folded and then without case; when
several do, the first at or after where the last answer of that file started, so a quote of the last line seen goes
on from that place. It works on `content.md` and `page.md` alike.

- A quote cut in the middle of a line matches; one of several lines is looked for by its first.
- A marker is found by its type and name - a picture by its number - whatever its state and properties say:
  `--from "[tab · Developer Plan Limits]"`, `--from "[img #3]"`.
- The line is matched as it stands too, whitespace folded, so a quote that ends inside a marker is found - the case
  when a harness cut the answer in the middle of a picture's or a tab's line:
  `--from "#3 · 100x80 3K · picture 3] im"`, `--from "[tab · hidden, but extr"`.
- When no line holds it, the answer says so and shows the outline (its line numbers are what `--from N` takes), and
  no text.
- A quote of digits alone is a line number (`--from 2023` goes to line 2023): add a word to look for a number
  (`--from "2023 report"`).

The text's own lines carry no numbers, as an editor would show them; the line above the text, the pointers and the
outline (an answer from line 1 has it) keep theirs.

### The files

| File | What it is |
|---|---|
| `content.md` | the main content, what the answer prints; picture markers `[img #3 · 100x80 3K · alt] img/03-alt.png` point at `img/`. For `media_only` it is one line naming the saved file |
| `page.md` | the whole page as text: menus, links and ads too, every link a whole address as in `content.md`. The answer prints it instead when `content.md` is a fragment |
| `raw.*` | what the server, an export endpoint or the browser returned. A downloaded file keeps the server's own name when it sends `Content-Disposition`, otherwise `raw.<ext>` |
| `manifest.json` | everything the run established: engine, tiers tried, signals, privacy, files; `--json` prints it instead of the answer |
| `img/` | the pictures of the lines printed so far, as `NN-words.ext`, NN the marker's number |
| `shots/` | `--screenshots`: the screens, two glued into one 1280x1568 picture |

- Paragraphs, code and tables the extractor dropped are already back in `content.md`.
- Where there is no page to show - a document, a site's API, a reader, or a page with under half the text's words (a
  script shell the browser filled) - `page.md` is the text itself.

No line of `content.md` or `page.md` is longer than 1 998 characters: a longer one is cut after its last sentence end
that fits, else at a space, else exactly at the limit, and every piece is kept - so a file tool that stops at 2 000
still sees every word. A table's row (cells joined by ` | `) is cut between two cells, and its next line begins with the
number of the cell it goes on from: `[row · goes on from column 41] `; `in column 41`, where one cell alone is longer than a line.
In code and in data (JSON, CSV, a source file) a line break is not a space: there each piece after the first begins with
`[line · goes on] `, and with it and the line break before it taken out the line is what the file holds, letter by letter.

## Statuses

| Status | Meaning | What to do |
|---|---|---|
| `ok` | the text is there, and the tier that gave it got a successful answer | answer from the text |
| `blocked` | an anti-bot wall, or a consent page the address was sent to | follow `advice`: `--allow-external` for a public URL; once the readers were stopped too and the archive had no copy, no flag opens it - another source, or the user |
| `login_required` | an account is needed | not this skill: the user's own browser, or their paste |
| `not_found` | the page is not there | report it |
| `empty` | no usable text | follow `advice` |
| `media_only` | the URL *is* a file (image, audio, video), saved whole, not converted | the text names the file: open it |
| `too_large` | over the cap, or still arriving when its time ran out | `reason:` names the cap or how much arrived; `--download` lifts policy limits and the time limit |
| `error` | the network, the server's own error, or a cut or damaged file | retry later; see below |

What each status covers:

- `blocked`: a challenge header or markup; a wall's words (20 languages; on a 5xx answer only a strong phrase -
  "Something went wrong" there is the server's error); HTTP 403/419/429/451; a text of under 40 words from a 200
  answer whose browser and public reader were both refused (403/419/429/451, named in `reason:`); or the site's
  consent page that the address redirected to, its query naming the page asked for (such as DPG Media's
  `myprivacy.dpgmedia.nl/consent`: the page comes after a choice made there, which this skill does not make).
  `--alternate` does not open a wall: it opened none of 8 measured.
  With `--allow-external` the archive is asked in the same read, beside the readers: where none of them got the page, its
  copy is the answer, `ok`, and `advice:` starts with why the live page did not open. Not for a paywalled page or one that
  asks for an account, whatever the flag; an address that may carry a secret is sent there with `--force-external` alone.
  A copy that is a wall, a sign-in, a
  paywalled page, a scrap of under 40 words, the site's home page, or one shorter than a text that came with the refusal's code is not taken: `advice:` says what the archive had.
- `login_required`: a password form with its sign-in label on a short page, a sentence of a wall ("sign in to
  continue", "for subscribers only") in 20 languages, a redirect to /login, or HTTP 401/407 (a check for robots that
  comes with a 401, as Reuters', is `blocked`). A public reader's copy
  of the sign-in page counts too, known by its heading and by links that lead back to the page asked for: `reason:`
  says that the reader was sent there.
- `not_found`: a 404, or a soft 404 - a 200 page that says it is not there, in 20 languages, in its title or
  heading, or with few words. The browser's page counts, and so do a site's Markdown answer and a reader's text, by
  their front matter's title and first heading. A reader's copy that says the same is no rescue. With
  `--allow-external` the archive was asked in the same read, and `advice:` says what it had: with a copy the answer is
  that copy, `ok`.
- `empty`: an app shell, an error stub or a binary body; an old Office file (`.doc`, `.xls`, `.ppt`), which may hold text
  that this skill does not read: `advice` says what a copy of it has to be saved as; a document with no word of its own; a file named as an
  archive that is none (a `.doc` saved as `.docx`: `advice` says what it is); a page whose text is a loading message
  where its content goes and little else (`Loading organization limits...` beside under 150 words: the content its
  scripts fetch never came - `signals.loading`, quoted in `reason:`). `advice` names `--alternate` when the browser
  has not rendered the page and `--screenshots` when it has; for a file that is no archive, what reads it; for a
  loading message - most often a page behind a sign-in - SKILL.md's "When nothing works".
- `too_large`: the file or page is over the cap ([Limits](#limits)), or a document or a media file was still arriving
  when its time ran out (`the PDF was still arriving when the time for it ran out (41 s): 160K of 1.9M`).
- `error`: the network, DNS or a timeout; a transfer the server stopped (a stub, or a document or a media file stuck
  halfway: `the server stopped sending the PDF after 12K of 195K`); the server's own HTTP 4xx/5xx page, kept as the
  text; an archive cut or damaged (a DOCX, an EPUB, a ZIP) whose whole members - and the one it was cut in, as far as
  it arrived, where a reader can take one in part - hold under 40 words of their own (`signals.broken_archive`); or a
  PDF cut short or damaged whose pages that opened hold under 40 (`signals.broken_pdf`). For a public page
  `--allow-external` also tries a reader and the archive; for a cut or damaged archive or PDF `advice` names a whole
  copy of a file on this machine, or `--refresh` for a server's.

Status words describe the *text*, not its length: a five-line status page is `ok`, a page that quotes "access
denied" in prose is `ok`. Any status but `ok` comes with a `reason:` line naming the rule that fired (`a challenge
page: Just a moment...`), so a status can be checked instead of trusted. Content is never hidden, whatever the
status.

## What made the text

The first line's engine says what made the text. `reader:NAME` and `archive copy` are a public service's copy of the
page; any other engine ran on this machine.

- `reader:NAME`: `advice:` says why the page's own text did not come and what such a copy often lacks - comments, tables,
  folded parts - and names the archive's address, whose copy is the page's whole HTML of an older day. Comments that
  the copy counts and does not hold are named with their number. That a copy lacks a thing does not show that the page
  does.
- `defuddle`, `trafilatura` and the other extractors: this machine's reading of the page the server sent.
- `(browser)` after the engine: the text is this machine's headless browser's rendering of the page (`--alternate`,
  or a page its scripts build).
- `(server; browser's text no better)`: the browser ran and its text was no fuller, so the server's stands
  (`content.source`).
- `(server; the browser was refused: HTTP 403)`: the site refused the browser, so nothing its scripts draw is in the
  text (`content.browser_refused`). The advice names `--force-external`, which sends the address to a public reader
  that loads the page on its own side; for an address that may carry a secret it names no reader's flag, and says
  why.
- `document (pymupdf)`: a PDF's text and what made it - PyMuPDF's text layer, `pymupdf4llm`'s Markdown with
  `--alternate`, `pdftotext`, `+ OCR` where some pages are OCR's reading (`content.converter`). Each page's start is
  marked in the text, `[page · 12]` ([documents.md](documents.md)).
- `server:markdown` (or `server:plain`, `server:json`, `server:xml`): the site answered in that type, as the skill
  asks it to first (`Accept: text/markdown`), and its text is taken as it came, with no extractor. Where the site's
  Markdown is its whole page converted, menus first, the text starts at the heading that says its front matter's
  title, and `page.md` keeps the rest (`chain.tried`: `menus:-N`).
- `api:NAME`: a site's own API (Stack Exchange, npm, Hacker News, NCBI for PubMed): the site itself, no flag.
- `reader:firecrawl` (or `jina`, `exa`, `tavily`, `defuddle.md`): the public address went to that remote service,
  as `--allow-external` allows when the local engines' text was weak or none; `chain.tried` lists what ran before
  it.
- `reader:fxtwitter`: fxtwitter is a public service that reads X's posts, not X's own, so it is asked as every reader
  is - with `--allow-external`, never for an internal host, and for an address that may carry a secret only with
  `--force-external` - and it learns the post's number. Without the flag the post is read as its site serves it, and the advice names the flag.
- `archive copy of 2021-09-28 (5 years old)` after the engine: the text is the web archive's copy of that day. `url:` says
  that it is the copy of the address asked, `advice:` why the live page did not open, was gone or did not answer. A newer
  copy may be a day old, an older one ten years: what the page says today may differ.
- `+ 3 blocks of page.md` after the engine: the extractor dropped those paragraphs, code blocks or tables (or a price
  card's lines under its heading), and they were put back where they stood.
- `video:yt-dlp · by "PyCon US", 2026-07-02`: a video read by its subtitles, who made it and when
  ([Video](#video)).

`chain.tried` in `manifest.json` names every public service that was asked, one entry a service in the order asked,
whoever made the text: `reader:jina` is a reader whose text the read weighed - at a wall the browser is tried first, and
a reader is asked only where it did not get the page -, `reader:jina:failed` one that gave none (an error, a
wall, too little, no answer in its time), `reader:jina:unused` and `archive:wayback:unused` a service whose answer the
read did not wait for or weigh (the archive a down host starts beside the readers). Nobody is asked once the manifest
is written.

`outside the text: 6.2 KB … - page.md` is what only `page.md` has: menus, link lists, fragments, and the site's
chrome - a menu, a banner region, a site search, a dialog - taken from before the text's first block (`chain.tried`
says `chrome:-N`). A site's notice is the page's text - a notice about the visitor's browser, a region labelled
Alert - and this takes nothing for being hidden: a tab's, a collapsed section's or a closed details' text is the page's,
under its marker. A video's `outside the text:` row is the uploader's description, below the transcript in `page.md`
from the line it names.

## A discussion

A question on Stack Exchange, an item of Hacker News and a post on X come with every message that the service gives, each
under a line of its own:

```
**#12 yreg** · 2026-01-10 20:49 · reply to #11 netruk44
## #15 · Answer by Mysticial · 2012-06-27 13:56 · 35299 votes · accepted · edited 2024-03-04
```

The number is the message's place on the page (on X, by likes), the time is UTC, votes and likes stand where the site shows
them. `reply to #11 netruk44` names whom it answers; `reply to the question` (`the story`, `the post`) is a message to the
thread's own post. Where the site counts more than came, both numbers are in the text: `120 of 340 comments`; a thread cut
by the read's time is `partial` on the first line too. A reply on X with replies of its own that are not here says how
many and names its address. When the address names one answer or comment, that one stands first.

## A fragment, a paywall

`maybe a fragment: the text is 12% of the page's words` after the engine is not a status: `content.cover`, the
text's words over the words the page shows (menus, footers and links counted), is under 0.35 with a text over 200
characters, so the text may be part of what the page holds, and the answer shows `page.md`, the whole page
(`signals.fragment`). It is no fragment when every block of `page.md` the text lacks is a crumb - under 25 words, a
banner, a heading, a marker, a picture, a menu of links under 80 words: a short page among menus, a search box and a
footer is whole (a bank's two-sentence decision, a dictionary's short entry, a press release beside its site's
menu). Nor is a text that holds an article the page's script held for a viewer to draw (`signals.script_document`),
however much of the page is the site's.

A whole text holds more but seldom all of the page's words (menus and links fill the rest), so the share is named
only where the text may be a fragment; `content.cover` keeps it for every read.

`partial` on the first line means the transfer was cut (a timeout, a broken connection): the text may stop early,
and the advice says how much arrived - of how much, where the server said (`the server stopped sending after 12K of
195K`) - and how to get the rest. A discussion so cut says in its text how many messages came, of how many. What arrived is left as it came: a cut JSON is not closed with brackets.

The rest may also be elsewhere, and the advice says it: "still loading when the browser's time ran out" - the page's
scripts were not done, `--refresh` tries again; "the site gives this page in parts" - a thread, a list of releases -
with the address of the next part, which is a page of its own to read; "the page counts 364 comments and the text holds
about 21 of them: the rest did not come" - a thread whose page brings its first comments alone (`signals.comments`: the
page's own count, and an estimate by the comments marked in it). A page that marks no comment says nothing of it.

`signals.paywall` (and an advice saying so) is a page that says it is paywalled - schema.org's
`isAccessibleForFree: false` in its JSON-LD or microdata, with the `cssSelector` of the hidden part when it names
one - while the status stays `ok`. The text is what the server sent: the whole article a script hides, or only the
part open to everyone, and the page cannot tell which. A container named `paywall` is no such word: free pages carry
them. On such a page the text keeps the open part's own standfirst, captions and embeds, and `page.md` past the
text's last block is the site's: the paywall's prompt, other articles' teasers, the imprint.

- A paywalled page whose text is also under a third of its words is the part open to everyone and no more; the rest
  of `page.md` is the site's menus and links. Its first line says
  `paywalled: the rest of the article is not in the page` in place of `maybe a fragment`, and the answer shows
  `content.md`, with no `next:` line leading on through the menus.
- A reader's text after a blocked server has no HTML to say it is paywalled: the paywall's own prompt in it
  ("already a subscriber", "unlimited access", "réservé aux abonnés", in six languages) is `signals.paywall`, quoted,
  with an advice.

## Redirects, and whose copy the text is

- A redirect to another page - another path, or another site - is said on the `url:` line:
  `url: https://neon.com/docs/introduction/plans (redirected from /docs/introduction/free-tier)`.
- The same page is no redirect worth a line: https, `www.`, a closing slash, the path's case, a query the redirect
  only adds to (`?lp=1`), or a tracking parameter (`utm_source`). Another value in the query (`?title=A` to
  `?title=B`) is another page.
- A meta refresh's hop is said so too (`signals.meta_refresh`). The refresh followed is one a browser follows: none
  inside a comment, a `<noscript>`, a `<template>` or a script.
- The site refused the address, or did not find it, and gave the page with a slash more or less at the address's end
  (`pypi.org/project/flask`, Wikipedia's articles with a slash too many): `url:` is the address that gave the text, and
  `signals.other_form` holds it. Asked once, of the site itself, so it needs no flag.
- A deep address whose redirects end on the site's own home page (`groq.com/pricing` went to `groq.com/`) is taken for a
  page gone: with `--allow-external` the archive is asked in the same read, and its copy of the page is the text.
  Without the flag, with no copy there, or on another site's home page - the page may have moved -, it is `ok` with that
  home page's text, `signals.redirect_root`, and an advice that says so and, for another site, names the archive's address.
  The home page by another name (`/index.html`, `/home`, `/en/`) is no such case, nor is a page that has a host of its
  own now (`youtube.com/about` goes to `about.youtube`).
- A reader's or the archive's copy of the address asked may be anyone's, so the `url:` line says whose copy it is,
  `(redirected from /x; the text is the reader's copy of the address asked)` (`signals.copy_of_asked`).
- A read of the address a redirect ended at finds the same saved copy, a continuation too, when the text is the
  server's own answer there to this skill's request. A reader's, the archive's or the browser's text is saved under
  the address asked alone.

`charset gb18030 (guessed)` on the first line means the page named no encoding and its text was read by what its
characters are. `guessed, doubtful`: little text, two readings alike, or a reading that fits no language well made
it a close call - some characters, or the whole alphabet, may be wrong, and no option changes it
(`signals.charset_guess`).

## A PDF's tables

A PDF's tables come as Markdown tables where the layout model is installed (`--setup`). `signals.tables` names the
pages laid out, and in `left` those that look like a table and were not: the read's time for tables ran out
(`more`), a page was too heavy for that time (`heavy`), or the model stopped (`error` says why). Then `advice:` names
the pages and why, and `--download`, which gives the model the time, with an estimate of its seconds. Without the
model, `improve:` says how many pages look like a table. Every field, and how the time is shared:
[documents.md](documents.md).

## Exit code, and flags that are not read-page's

Exit code 0 whenever an answer is printed, whatever its status; 1 an internal error (the answer says so); 2 a wrong
call - no URL, or one that is neither http(s) nor a file here, a bare file's name among them - with the reason on
stderr. `README.md` with no such file in this folder is `no such file`, never asked of the web as a host: a site so
named takes its `https://`.

A flag that is not read-page's, or a value it cannot use (`--to 407`, `--from abc`, `--file notes.md`), does not stop
the read: it is left out, and an `ignored:` line names it. A flag given twice uses its last value, and the line names
the earlier one (`--from 50 (given again: --from 60 is the one used)`). A misspelled flag is the flag meant, silently
(`--screenshot`, `--allow-extrnal`, `--form`): one edit for a short name, two for a longer one, and only when one flag
is that near.

## Flags

| Flag | Meaning |
|---|---|
| `--from N` | print the block that starts at line N of the saved copy, the page not fetched again; `--from "text"`: from the first line that holds it ([Going on](#going-on---from)) |
| `--chars C` | how much one answer holds: at most C characters and as many bytes, whole lines; by default as much as the calling program passes on whole, 7 900 where it is not known ([How much](#how-much-one-answer-holds)) |
| `--file page.md` | answer with the whole page (default: `content.md`, or `page.md` for a fragment) |
| `--json` | print the manifest instead of the answer |
| `--ocr N` | answer with the text drawn in picture N, the number on its marker, instead of the page's text: for a model that cannot see pictures ([Pictures](#a-pictures-text---ocr-n)) |
| `--allow-external` | the URL is public: the public readers (Firecrawl, Jina, Exa, Tavily, defuddle.md, in that order; one without its key is skipped) and the archive may be used if the local engines fail: the readers first, then the archive, for a wall, a host or a server that is down; for a page that is gone the archive first |
| `--force-external` | use a reader even when the local text looks complete, and even for a URL that may carry a secret - for such a URL only if the page is for everyone, since it sends the address to public readers and the archive. Implies `--allow-external`; never for an internal host |
| `--alternate` | re-read locally by other means: the browser plus every extractor, the fullest text kept; a PDF through pymupdf4llm (below); the page itself where a site's API would answer. For a text that looks thinner than the page - not for a wall |
| `--download` | **no size limit and no deadline** ([what still ends](#limits)): the response is streamed to disk as it arrives, so a 5 GB file is a file, not a memory error; every picture of the page; a PDF's tables are laid out on every page that looks like one, however long it takes |
| `--deny-images` | download no pictures (by default the printed lines' go to `img/` and the markers carry the path); the markers say `not downloaded` and keep the address |
| `--refresh` | ignore the 15-minute cache ([The cache](#the-cache)) |
| `--screenshots [N]` | also capture the page as images: the first N screens of a 1280x784 window (default 2, 0 = none), two glued into one 1280x1568 picture, never scaled; needs a browser; works for PDFs too |
| `--caps` | print what this machine has (libraries, programs, browsers, keys, OCR languages, the environment in use; the browser's sandbox where the system refuses it) and exit |
| `--setup` | install every engine into the skill's own environment (below) |
| `--ocr-langs eng+hin` | with `--setup`: the OCR language packs to fetch besides the fourteen it fetches for everyone and the user's own; kept for the next `--setup`, and chosen from for each scanned page by its script ([documents.md](documents.md)). The `ocr:` line and `improve:` name this command for a pack a scan needs |
| `--version` | print the skill version, schema and cache build |

`--alternate` costs time: measured on 72 pages read both ways, it took 6.8 s where a plain read took 2.5, and gave
half as much text again or more on 7 script-built portals (the thinnest such pages go to the browser without it),
less text on 3, and the same on the rest. On a PDF its Markdown keeps the headings; the pages it did not reach in the
read's time stay PyMuPDF's text, named in `signals.tables.left` and the advice.

**No URL is a command too**: `readpage.py` with nothing else prints the *setup report* - the environment (where,
when it was set up), what this machine already has, what is missing (what it buys, and `readpage.py --setup` or, for
what `--setup` cannot install here, the exact command), and the readers' keys - and exits 0. It is the first thing
to run on a new machine; it installs nothing, it names.

`--setup` installs every engine into the skill's own environment, a folder of the user's that every agent sees, with
no admin rights, or brings it up to date and checks it; deleting the folder removes it all. It first says how much it
will download and keep. It asks nothing once started, so run it only on the user's yes (SKILL.md). Its work runs
detached: the command shows it for up to 100 s (to its end in a terminal), then says it goes on in the background -
run `--setup` again to follow a run that is still at work. Where the shell ends what a command started when the
command ends (a Windows job that kills on close), it is followed to its end instead. Where the environment lives, what
it holds and its sizes: [engines.md](engines.md).

## The cache

One URL keeps one folder; a download lands there too, as `.part` until it is complete. The folder is kept for a day,
its pictures with it.

- A cached answer is served for 15 minutes, and only when the flags that change the text match. A failure (`error`,
  `blocked`, `empty`) is never served.
- An answer a reader or the archive gave because the live page did not answer or answered 5xx
  (`signals.rescued_after`) is served for one minute only: then the live page is asked again. The advice says what
  the live page did - "is gone" only for a 404/410 - and names `--refresh`.
- `--alternate`, `--allow-external` and `--download` re-read in the same folder and replace `content.md` and
  `page.md`, leaving files already downloaded alone.
- A later run without `--deny-images` reuses the cached text and only adds the pictures.
- `--refresh` sends `If-None-Match`/`If-Modified-Since` first, for the page and for every picture separately: an
  unchanged page and unchanged pictures come back as `304`, the header says `from cache, revalidated`, and nothing is
  downloaded again.

## Privacy and the network

Default is sensitive: the URL goes to no public reader and no archive. Two rules decide when it may.

- **An internal host** - loopback, RFC 1918, link-local, IPv6 private, cloud metadata, `*.local`, or a name that
  resolves to one of those - never goes to a public reader, whatever the flags: the reader could not open it anyway,
  and `--force-external` is refused with the reason in `privacy.conflict`.
- **A URL that may carry a secret** - credentials, a `token=`/`key=`/`sig=`-like parameter, a sharing or reset link, an
  opaque token of 32+ characters, in the `#fragment` too (`#access_token=…`, `#/reset?token=…`) - stays local with
  `--allow-external`, which is only a hint ("public if it looks public"). `--force-external` is the explicit "this page
  is public, send it", and the manifest records the conflict. A slug with digits (`python3-tips`, `oauth2-server`) is
  not a secret. A long content hash in a static file's name (`application-5c33….css`) looks like a token too, and the
  rule errs toward keeping the URL local: such a file is read here all the same, and only its advice warns of a secret
  that may not be there.

`privacy.why` says which rule held, in the advice's words: for a URL that may carry a secret, that no public reader
is asked, and that if the page is for everyone `--force-external` sends it to public readers and the archive. Whether
it is, the agent decides: a link with a token that the user was given is not, nor is a document shared by its link with
a team; an address that only looks like one may be. For such a URL every status without a text names the condition,
then the flag - "the URL may carry a secret (...): judge it yourself, do not ask - if the page is for everyone (news, a
manual, a shop), not one shared with a person or a team, rerun with `--force-external` ...": an empty page (its browser
refused, no text as rendered or no browser here, not rendered yet), a wall, a page gone, a host that did not answer, a
server's error, and a redirect into the local network whose text was not used. Where a text exists - a fragment, an `ok` text
whose browser was refused - the advice names no flag for it: it says that no public reader is asked, and why.
Cookies never go to a reader.

What `--allow-external` governs is whom the skill asks to read a page. A site's own services need no flag:

- A public Google Doc, Sheet or deck is read through its export endpoint (docx, xlsx, pptx), because the page itself
  is a JavaScript shell.
- A question on Stack Overflow or another Stack Exchange site, an npm package, a Hacker News item and a PubMed record
  are read from the site's own service (engine `api:NAME`). If it fails, the page is read as usual.
- A post on X goes through fxtwitter, a public reader of it, only with `--allow-external` (engine
  `reader:fxtwitter`), and fxtwitter gets only the post's number.
- The pictures an answer downloads come from their own hosts, which get the site's origin as `Referer`, not the
  page's address.
  A page the browser draws loads what it loads in any visit, its own third-party scripts too.

Whatever a page does, the skill takes only http(s) - on every redirect, picture, meta refresh and browser request -
and a public page never reaches into the local network: the browser's connections are checked on the very addresses
they go to, and an internal one is refused (`signals.browser_blocked`). On a machine whose browser uses a proxy of its
own the skill checks the page's requests instead; if a redirect still reached inside, the browser's text is not
used, and the advice says so and names `--allow-external` (`signals.browser_inside`). The cache is the user's own
(`read-page-<uid>`, 0700, files 0600, on a shared /tmp).

`robots.txt` and `X-Robots-Tag: noai` are not consulted: one read a user asked for behaves like a browser. A crawl of
a whole site is not this skill's job.

## The manifest (`--json`, trimmed)

```json
{"status": "ok", "url": {"requested": "https://example.com/a", "http_status": 200},
 "content": {"engine": "defuddle", "chars": 4123, "words": 612, "cover": 0.31},
 "signals": {"fragment": true, "status_reason": "612 words, engine defuddle"},
 "files": {"content": ".../content.md", "page": ".../page.md", "raw": ".../raw.html"},
 "privacy": {"mode": "sensitive", "refused": ["external"]},
 "advice": "content.md holds 31% of the page's words, so the answer shows page.md, the whole page (the extracted text may have missed part of it)"}
```

The full schema is [manifest-schema.json](manifest-schema.json).

## Limits

One policy for the CLI and MCP.

- `MAX_DOWNLOAD` 250 MB and `MEDIA_LIMIT` 100 MB per file *before* `--download`; `MAX_PAGE_BYTES` 64 MB of HTML or
  text parsed in memory (a bigger file is still downloaded whole, it just cannot become one string).
- A page over 3 MB of HTML, its scripts and styles not counted, is its own `page.md`: no article extractor runs on
  it.
- **Every read ends by 55 s**, the CLI and MCP alike, with what it has: MCP clients cancel a call at about 60 s, and a
  cancelled call returns nothing. What arrived by then is kept: the HTTP body (`partial`), the browser's page, a slow
  reader's text, the OCR pages that finished. `--download` has no deadline, but a transfer through the `curl` program
  (no `curl_cffi`, an internal host, every fingerprint refused) still ends at 120 s, one through Python's own urllib
  at 10 s of silence, and yt-dlp, OCR, the browser, the readers and the archive keep their own bounds.
- Each step keeps its own bound inside the 55 s: HTTP until 14 s before the deadline (a server below 1 KB/s for 10 s
  in a row is cut, `partial`, whichever client asks; not on `--download`); a site's API 10 s, a
  long discussion that has begun to come 20 s; the browser 25 s, its
  page's load 20 s of it, one browser; the readers 20 s, 12 s each; the archive 20 s; converters 10 s; OCR 30 s for 3
  pages at once; the pictures 6 s, the text's first. The last 6 s are always kept for the pictures and the answer.

## Cookies

Cookies set by a site are kept for that host for 6 hours by default (2-24 h via `READ_PAGE_COOKIE_HOURS`), shared by
all pages of the host.

- They obey `Domain` (a cookie set for `example.com` also goes to `app.example.com`; one that names no `Domain`, to its
  own host alone) and their own expiry; other sites' cookies that a page brings along are not kept;
  `--refresh` keeps them.
- An old session can keep a page shut: a wall or a sign-in met with cookies of an earlier read is asked once more
  without them (`http:without-old-cookies` or `browser:without-old-cookies` in `chain.tried`). The page opened - those
  cookies are deleted; it did not - they stay. `signals.cookies` counts what was sent and what is stored.
- Where only the browser got a page past a site's check, the site's next pages go to it too, with the cookies the check
  left, for as long as they are kept: by them alone the server would send a page without what its scripts draw.
- A server whose certificate was not accepted (the `certificate:` line) gets none of them, and those it sets are not
  kept.
- A wall's own cookies are no session: a read that ends `blocked` or `login_required` does not keep the ones it got
  there.
- Every local engine shares that one jar - the HTTP tiers, the pictures, the headless browser (so a JavaScript login
  works) and `yt-dlp` for members-only videos; a cookie the browser set in JavaScript is stored for the next run.
  Remote readers never get it: a session stays on this machine.

## Pictures

### Markers

Every picture the text shows is a numbered marker where the page has it:
`[img #3 · 100x80 3K · Diagram of the flow] img/03-diagram-of-the-flow.png` - the number is the file's, the alt is
inside the brackets, the path comes last.

- Whatever produced the text, the pictures are there: an extractor, a block put back from `page.md` (a picture the
  extractor took out of a paragraph comes back after it), a reader, a site's API. A DOCX, PPTX, EPUB, ODT or RTF
  picture stands where the document has it, and pictures a document does not place are listed after the text, in
  document order.
- A marker's alt is cut at 60 characters, at a word, with `…`. The whole alt is in `manifest.json`, in the
  picture's entry of `images` (its `n` the marker's number): read it there when the cut one may hold more, such as a
  chart's figures.
- In one answer a repeat prints as `[img #3]` (a tiny picture with a short alt as the alt, `✓`); `content.md` keeps
  every marker in its long form.
- A picture that was not downloaded says why and keeps its address: `[img #5 · not downloaded: 404 · chart] https://…`
  - its state before its alt, as every marker has it (the type, the state, what more there is to say, the name last;
  see [Tabs](#tabs-sections-and-selects)).
- Tracking pixels and spacers are shown nowhere, nor is a picture whose address answers with nothing (a counter's
  beacon); a lazy picture is its real address, not its placeholder.
- `--from "[img #5]"` goes to a picture's line, whatever its marker says.

### What is downloaded

What is downloaded follows what is printed. Every picture of `content.md` and `page.md` is numbered and listed in the
manifest from the first call, with its line, and an answer downloads the pictures of the lines it prints that have no
file yet (6 s): the first block's, a `--from` block's, `page.md`'s when `page.md` is printed. So the `files:` line's
count of pictures grows as a text is read on, and the text's size a little with it, as markers gain their sizes and
files; the lines do not move.

- A picture not printed yet says `not downloaded: not printed yet`.
- One the 6 s cut is fetched again the next time its lines are printed; one the network failed (a dead host, a server
  error) once more, by an answer printed 30 s or more later - not by every answer from the cache.
- With `--download`, every picture of the page - those of its `<img>` and `<picture>` -, the text unchanged. A
  drawing inline in the HTML (`<svg>`) and a CSS background are not taken: they are the site's dress, not the text's
  pictures. An inline drawing's labels are in the text as `[diagram: ...]`, and `raw.html` keeps its markup.
- `--deny-images` downloads none, and the markers say so; a later read without it fetches them for the cached text.
- `signals.images_outside` counts the page's other pictures (menus, footers), which `page.md` has.
- Pages of one site share pictures: a folder starts with its host (`pages/<host>-<key>`), and a picture another page
  already has is a hard link to that page's file (`signals.images_reused`), not a download. Deleting one folder never
  breaks another.
- A picture on a private host named by a public page is not fetched (`signals.images_private_skipped`).
- Over MCP, `inline_images=true` turns a marker into a real image block, and a URL serving a single image comes back
  as that image in one hop ([mcp.md](mcp.md)).

### A picture's text: --ocr N

A model that cannot see pictures asks for their text: `--ocr N` answers with what is drawn in picture N. The page's
other files stay as they are, and a picture still only an address is downloaded first.

- An SVG drawing gives its own `<text>`.
- Any other picture goes through tesseract twice, as it is in grey and as dark ink on light, and the reading with more
  confident words wins.
- The languages are chosen from the page's text and the user's languages, as for a scanned page
  ([documents.md](documents.md)); a pack the text needs and the machine lacks is named on the `ocr:` line.
- The `ocr:` line names the picture, the engine and the pass - or why there is no text: no such picture, not on disk,
  no OCR engine.

## Tabs, sections and selects

A page shows one tab of a set and folds its other panels and sections away; the text says where each one is and what
state it is in, with markers of one grammar - the type, the state, what more there is to say, the name last. The
pictures' markers have it too, and so do a cut workbook's (`[rows · lost in the cut · 54-78954 · Third]`,
`[sheet · lost in the cut · Fourth]`), what the author of a workbook or a deck hid (`[sheet · hidden in the file · Draft]`,
`[columns · hidden in the file · C, F-H · Data]`, `[slide · hidden in the file · 3]`), a chart and a file inside an Office
document (`[chart · its stored figures · its title]`, `[file · not read · …]`) and a PDF's pages' (`[page · 12]`,
`[page · recognized by OCR, may be misread · 22]`; [documents.md](documents.md)).

```
[tab · shown · Free Plan Limits]
[tab · hidden, but extracted · Developer Plan Limits]        its text follows, as the page has it
[tab · loads on click, not extracted · Batch Limits]         not in the page: only a click would fetch it
[tab · hidden, but extracted · 6.0 KB, too long for here: page.md from line 410 · Go]
[section · hidden, but extracted · Specifications]           a closed <details>, a collapsed accordion
[select · chosen: EU · also US, APAC · Region]
```

- A hidden panel's text is in `content.md` under its marker - a FAQ's answers are folded by default, a plan's table is
  what was asked - unless it is over 4 KB: then it stays in `page.md`, and the marker names its line there.
- `page.md` has every panel under its marker, the browser's copy too.
- A tab that loads on click is named, not extracted: this skill clicks nothing.
- `signals.tabs` counts them all.
- What is marked is the main content's: nothing inside a nav, a header or footer, an aside, a form or a dialog. A
  select whose every option is a language is the site's language switcher, and goes. A set of links is navigation
  and stays as it is.
- The tab named `shown` is the one the page marks selected or open; where it marks none, the one panel not hidden,
  else the first. An accordion may have several open sections, or none.
- A table whose header cell holds two to eight buttons and nothing else has tabs of its own: the shown tab is named
  above the table, the others below it.
- A select names its chosen option and five others.

Not marked: tabs made of radio inputs and CSS alone (MkDocs Material, sphinx-inline-tabs), groups of buttons outside
a table's header, and the short panels of a tab box that an extractor drops whole (Docusaurus's examples: their code
and prose come back with their markers, a five-word panel does not). Their text stands as the extractor left it, and
`page.md` has it.

## Video

A video is read through its subtitles only: 30-second blocks, each with a timestamp (`[0:18] …`, citable), the cues
kept as `transcript.vtt`. The first line names the track and whose words they are - `subtitles fr, automatic: numbers
and names may be misheard` is speech recognition's, `subtitles en: the video's own, not speech recognition` a
person's (`content.track` keeps the track's name alone). Which track is taken, every form of that line, and what a
video with no transcript answers: [video.md](video.md).

- No captions: the page is read as a page (description, comments), and `signals.no_transcript` says why.
- A video that has not premiered, a site that refused the request, and any other error yt-dlp stopped with are said
  in its words, with an `advice:` (`--refresh` once the video has started or the refusal has passed).
- A video URL that is itself a file (`.mp4`) is `media_only`; one cut in transit is `error` or `too_large`, with how
  much arrived, never a file that looks whole.
- Only a video's own address takes this path: `vimeo.com/about` is a page.
- No speech recognition and no frame analysis.

## MCP

Over MCP, `read_url` answers with the text the CLI prints, and under its `next:` line stands the call that goes on,
`read(dir=..., file="content.md", from=127)`. The answer's own rows name the tools' arguments where the
CLI's name its flags (`refresh=true` for `--refresh`). The tools, their arguments, pictures as image blocks and the
server's limits: [mcp.md](mcp.md).

## A page's words in the skill's own lines

Where the skill's own lines name a page's, a document's or a site's words, they stand in double quotes, in the CLI and
MCP alike, and no rewording touches them: a sheet's name in `document:` (`the time ran out in sheet "Data" at its row
5000`), a book's or an archive's parts there, a wall's title in `reason:`, an error a page's script threw in
`screenshots:`, yt-dlp's words in `advice:`, a channel's name after the engine (`video:yt-dlp · by "PyCon US"`), and a
file's name the server chose in `files:`.
