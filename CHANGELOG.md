# Changelog

What each version brought, a few lines each. The story of every change is in the repository's history.

## Unreleased

- **With `READ_PAGE_CACHE` set, the skill keeps everything in a folder of its own, `read-page-cache`, inside the one named.** It used
  the named folder itself, and where that held other things, a read deleted old folders in its `pages` and `tmp`, whoever had made them,
  and everything in it where no folder could be made in `tmp`. All versions from 0.5.0 on do so; the default cache was always the skill's own.
  What they left in a named folder (`pages`, `hosts`, `tmp`, `caps.json`, `stderr.log`) is not touched any more, but for the cookies of
  sites, which go when their hours are over.
- `--setup` no longer takes a folder of the user's for one of its own because a `setup.json` of another program lies in it.
- An answer that has no text, such as `too_large` or an `error` of the disk, showed below it the text that an earlier read of the page had left,
  and did not say so.

## 0.6.1 - 2027-01-01

- This version closes vulnerabilities of 0.6.0 and earlier versions on Linux: please update there.
- On a Linux that keeps the headless browser from its sandbox, as Ubuntu does since 23.10, the browser now gets it from an
  installed Chrome, Chromium, Edge, Brave, Vivaldi, Opera or Yandex. Where there is none, `--setup` and the setup report say
  that pages are read without it, and tell how to allow it.
- A page that ends the browser is not opened once more in another one: it was where no browser library is installed.
- With `--screenshots` a page that leaves for an address which keeps silent keeps its text: it came back `empty`.

## 0.6.0 - 2026-12-31

- This version closes vulnerabilities of 0.5.5 and earlier versions: please update. They are in how the headless browser is
  started.
- More pages behind a site's check are read: the browser goes to every such page, under the usual name of its version of
  Chrome, before a public reader is asked. It hides nothing else and solves no captcha.
- A page that is gone, or that neither this machine nor a public reader can open, is looked for in the web archive in the same
  read, where `--allow-external` allows it. The answer says first that the original did not open and why, and of what day
  the copy is and how old. Not for a page that is paid for or asks for an account; an address that may carry a secret goes
  there with `--force-external` alone, as to the readers.
- An address that is refused or not found is asked once more with a slash more or less at its end: PyPI's projects open so, and
  Wikipedia's articles with a slash too many.
- Discussions come whole, with who said what, when, and to whom: Stack Exchange with every answer and comment, a Hacker News
  item with its whole tree, a post on X with its thread and replies (`--allow-external`). What did not come is said, on
  other sites too where the page counts its comments: a Reddit thread is read where a browser is installed, the post and
  the first comments of it.
- An answer is as large as the program that called the skill passes on whole: 30 000 bytes in Claude Code, 51 200 in
  OpenCode, where it was 7 900 characters for everyone. A program that the skill does not know gets the old size.
- Word, Excel and PowerPoint files need nothing installed, and more of them is read: numbers as the cells show them, headings,
  numbered lists, links, notes, charts' figures, comments, what the file hides. `--setup` installs five packages less.
- A raised figure in a document is told from the number it stands at: 10⁶ reads `10^6`, where it was 106. A PDF's table that
  came one cell a line is a table, where it has a caption and rulings.
- A table that an extractor dropped goes back under its own caption: where the captions of a page share whole sentences, it could
  stand under another table's.
- What was left out is said where it was not: a scan's pages past the third, files of an archive, a page still loading when
  the time ran out, a page that its site gives in parts, comments that a reader's copy lacks.
- Short pages of sites that Cloudflare, AWS or Imperva guard are read: they were `blocked` for a script that stands on every page
  of such a site. A captcha alone is `blocked`, not `ok`; a check for robots with HTTP 401, as Reuters' and WSJ's, is no longer
  told as a page that needs an account.
- A page whose data hold its video's transcript, as a TED talk's do, is read with it.
- A page of thousands of empty lines no longer holds a read for a minute, and without `--setup`, with an extractor of one's own, a
  page no longer comes twice.

## 0.5.5 - 2026-12-28

- This version closes vulnerabilities of 0.5.4 and earlier versions: please update. They are in what a read does with
  files, programs, cookies, keys and certificates.
- A read writes and deletes files only in its own folder of the cache, and over MCP only a page's own files open there.
  `--dir` is gone: the `files:` line names the page's folder, copy it to keep it.
- A read starts the machine's own programs alone, those of the absolute entries of `PATH`, and yt-dlp takes no settings
  from the folder the agent works in.
- A cookie and a reader's key go only to the host they belong to, over a redirect too. An address with a token in its
  `#fragment` goes to no public reader by `--allow-external` alone, as one with a token in its query.
- A page whose certificate is not accepted is still read, but with no cookie, and a `certificate:` line of the answer
  says so. A connection that broke is asked again with the certificate checked. On Windows the machine's own list of
  authorities counts too, a company's proxy among them.
- For an address that may carry a secret the advice says when it may be sent out, and the agent decides by itself.
- Over MCP a switch sent as a word is taken for what it says: `"false"` is a no.
- A wall met with a site's old cookies is asked again without them, in the same read. `--clear-cookies` is gone.
- A server that only trickles is cut after 10 s below 1 KB/s again: with curl_cffi 0.17.1 it held a read for 42 s.
- A header of many columns in an Excel, Word or PowerPoint table stays on one line above its figures.
- The reference files are less than half as long: they keep what a user of the skill acts on.

## 0.5.4 - 2026-12-01

- One rule for who is asked: a service that is not the page's own site is asked only with `--allow-external`, and
  an address that may carry a secret only on the user's word.
- A page's headline, its open accordions and its table cells with links are in the text; a phone's copy of a block
  is not shown twice.
- A dubbed video is read in its speaker's own words.
- An answer's block ends where a paragraph ends.
- A page can no longer slow a read down with tags it never closes.

## 0.5.3 - 2026-12-01

- A read ends cleanly: no crash after a complete answer, no hang on an old curl_cffi.
- An agent that has the MCP server alone is told everything SKILL.md tells.
- A secret address goes nowhere unasked.
- More of a PDF's tables are laid out on a CPU with fast and slow cores, and a PDF behind a browser check is read
  on the first read.

## 0.5.2 - 2026-11-30

- More of a PDF is read: scanned pages inside a text PDF, a text layer that is no text, a mark at every page.
- A text starts with the page's own words: menus and banners before an article are left out, while tabs and
  collapsed sections stay in.
- Statuses an agent can trust: a bot check in new words is `blocked`, a work its author removed is `not_found`, a
  redirect is said.
- A page cannot speak for the skill: a line that imitates the answer's frame is blanked.

## 0.5.1 - 2026-11-29

- Pages that 0.5.0 read wrong are read right: an article kept in a script, a table whose cells span rows or
  columns, a collapsed list of files.
- A safer `--setup`: it takes only a folder of its own, and its log keeps no password or token.
- Clearer words for an agent, in the answer and in SKILL.md.

## 0.5.0 - 2026-11-28

- One command sets up every engine: `readpage.py --setup`, about 400-445 MB, no admin rights. Without it the
  standard-library core still reads.
- A long text is read on with the command printed under `next:`, the same in bash, PowerShell and cmd.
- A PDF's tables come out as tables. EPUB, ODT, ODS, ODP and RTF have readers of our own, and a damaged archive
  gives the parts that arrived whole.
- Chinese, Japanese, Korean and Russian pages, files and addresses are read right; a scan is read with the OCR pack
  of its own script.
- Statuses say what the page is: sign-in, subscription and not-found words in twenty languages.
- Every read ends by 55 s, and MCP runs four calls at once.

## 0.4.6 - 2026-11-02

- `--screenshot N`: a page as pictures for a model that looks, when there is no text to read.

## 0.4.5 - 2026-11-02

- An EPUB keeps the order of its pictures.

## 0.4.4 - 2026-11-02

- With no address the command reports what this machine can do and what is missing.
- One session for every engine: the cookies reach the browser too.

## 0.4.3 - 2026-11-01

- A video's transcript keeps its timestamps.

## 0.4.2 - 2026-11-01

- Cookies are kept by the site that set them, with their scope and their expiry.

## 0.4.1 - 2026-10-31

- Cookies live for six hours, in one folder a site.

## 0.4.0 - 2026-10-31

- One folder a page in the cache; asking for pictures later reuses the text.

## 0.3.0 - 2026-10-30

- The manifest says what to do: a status and one sentence of advice.
- Pictures are part of the result, and Google Docs, Sheets and Slides are read through their export.

## 0.2.0 - 2026-10-29

- The page's title, author and date are in the manifest.

## 0.1.0 - 2026-10-29

- The first working cut: one command, a manifest and the page's text.
