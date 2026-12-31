# Changelog

What each version brought, a few lines each. The story of every change is in the repository's history.

## Unreleased

- This version closes a weakness of 0.5.5 and earlier versions in how the headless browser is started: please update.
- More pages behind a site's check are read. The headless browser goes to every such page, not only to short ones, under the
  usual name of its version of Chrome, and waits until the check is over; it hides nothing else and solves no captcha.
  Where the site sends a visitor to its consent page, the browser keeps its own name: some of them give it the article.
- A Reddit thread is read where a browser is installed: the post and the comments its page shows at first, some 25. The answer
  was the form of its captcha.
- At a wall this machine's browser is tried before a public reader is asked. Where it gets the page, no address leaves the
  machine (it takes Playwright, which `--setup` brings: a Chrome started without it cannot tell a page from a refusal).
- Where only the browser got a page past a site's check, the site's next pages are read by it too: they came without what
  their scripts draw (the reviewers and the places nearby on a hotel's page).
- Without Playwright, a page that Chrome had printed was lost when Chrome did not exit in time.
- The advice to install a browser's library names Playwright.
- Discussions come whole, with who said what, when, and to whom: a Stack Exchange question with every answer and comment
  (it was 10 answers, no comment, no date), a Hacker News item with its whole tree (it was 30 comments, no reply), a post on X
  with the thread around it and the replies (`--allow-external`, as before). What did not come is said: "120 of 340
  comments". Stack Overflow in Russian, Spanish, Portuguese and Japanese, the metas and the address of one answer
  (`/a/ID`) are read so too; an address of one comment or answer puts it first.
- An answer is as large as the program that called the skill passes on whole: 30 000 bytes in Claude Code, 51 200 in
  OpenCode, where it was 7 900 characters for everyone. More pages come whole in one answer, and a long one is read in
  fewer. A program that the skill does not know gets the old size.
- A long line of code or of data (JSON, CSV) that is cut to fit says so where it goes on, `[line · goes on] `: the cut looked like
  the file's own line break. A text of tens of megabytes is answered in half the time, one in very long lines in a fifth.
- `--chars C` bounds the bytes too: `--chars 30000` no longer goes to a file in Claude Code. A small C gives a small
  answer, down to the header and a line of the text.
- On Linux with a system encoding other than UTF-8, pages over https open also when `REQUESTS_CA_BUNDLE`,
  `CURL_CA_BUNDLE` or `SSL_CERT_FILE` names a list of certificates in a folder whose name is outside ASCII.
- An old Office file (`.doc`, `.xls`, `.ppt`) is named for what it is, with what to save it as: the answer said there was
  no text to read. These formats are still not read.
- Hidden sheets, rows, columns and slides are told where they stand; a Word file's reviewer comments and tracked changes
  are counted in the answer. A slide's title stands on its `## Slide N` line, in the outline too.
- A raised figure in a document is told from the number it stands at: `10^6`, `2^n` and `England^1`, where 10⁶ read as 106. In Word,
  Excel, PowerPoint, OpenDocument, RTF, EPUB and PDF, a PDF's page set on its side too; `km2` and `1st` stay as they are.
- A PDF's table that stands right over a chart, or that the layout model did not see, is a table where it has a caption and
  rulings; it came one cell a line. Two tables taken for one are two.
- A PDF's text holds no NUL characters, for which grep called the file binary.
- `--setup` installs five Python packages less (`python-docx`, `openpyxl`, `python-pptx` and what they brought): the skill reads
  Office files by itself. An environment made before goes on working, and the next `--setup` makes it anew.
- Word, Excel and PowerPoint files need nothing installed, and more of them is read: numbers as the cells show them (`3.3%`,
  not `0.0333`), headings, lists with the numbers the document shows, links' addresses, notes tied to their places, charts'
  figures, SmartArt, comments on cells. A file inside the file is named.
- A table's row too long for a line of the answer is cut between two cells, and says from which column it goes on.
- An empty column of a form's table in an ODT or an RTF stands, and a cell's list items are told apart.
- Signs of the Symbol font in an RTF (×, →, Greek letters) are read.
- Without `--setup`, with an extractor of one's own (npm's `defuddle`, `pip install trafilatura`) and no html2text, a page came
  twice: its whole text, menus included, stood before the article.
- A page that is gone is looked for in the web archive in the same read, where `--allow-external` allows it, also when its
  address now goes to the site's home page, or only its words say that it is gone: the home page was the answer.
- A page behind a site's wall is looked for in the web archive in the same read, where `--allow-external` allows it and neither the
  browser nor a public reader got it: 5 more of 42 walled pages. The answer says first that the original did not open and why, and
  that the text is a copy of such a day. Not for a page that is paid for or asks for an account; an address that may carry a secret
  goes there with `--force-external` alone, as to the readers.
- For an address of the web archive no advice names `web.archive.org/web/https://web.archive.org/...`, and the archive is not asked
  for a copy of its copy.
- A whole copy of a PDF, the archive's or a reader's, no longer has beside it the note that the live file is cut or damaged.
- A table or a paragraph that the extractor dropped goes back under its own picture and caption: where captions share whole
  sentences, one table of a medical article stood under the other's.
- An archive's copy says its age beside its date: `archive copy of 2021-09-28 (5 years old)`.
- A refused address is asked once more with a slash at its end, and one that is not found without the slash it has: PyPI's projects
  open without `--allow-external`, and Wikipedia's articles with a slash too many. `url:` names the address that the text is from.
- A thread's page that holds a part of the comments it counts says so: "the page counts 364 comments and the text holds about 21 of
  them". On Reddit, and on forums whose pages mark their comments and count them.
- A page with tens of thousands of empty lines in its HTML is read in a second: one of Git's book took a minute, longer than an
  MCP client waits.
- A public reader's copy says what such a copy often lacks (comments, tables, folded parts) and where the rest may be.
- A public reader's copy of a site's sign-in page is `login_required`: it was `ok`.
- Short pages of sites that Cloudflare, AWS or Imperva guard are read: the script that a guard puts on every page was taken
  for its wall. A model's short card on Hugging Face and a short page of Medium were `blocked`, and so was a "not found"
  page of such a site. A refusal that nothing can lift is left in a second, not eight.
- A check for robots that comes with HTTP 401, as Reuters' and WSJ's does, is `blocked`, and the advice names the way on: it
  was `login_required`, "this page needs an account".
- A public reader's short copy of a walled page is read by its own words: one of under 300 words was `blocked`, for the wall's
  page was looked at beside it, and the page's title was the wall's; one of fewer words than the wall was not taken.
- A page whose own data hold the transcript of its video, as a TED talk's do, is read with it.
- What was left out is said where it was not: a scan's pages past the third, an archive's files that were not opened,
  a page still loading when the browser's time ran out, a page that its site gives in parts, the screens that
  `--screenshots` did not take, the end of a very long npm README.
- A page that is a captcha alone is `blocked`, in whatever language its words are: Reddit's "Prove your humanity" was `ok`.
- A page whose metadata name the author or the date as a list, or as anything but plain text, is read: the read ended
  with an error on it.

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
