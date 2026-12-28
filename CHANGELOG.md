# Changelog

What each version brought, a few lines each. The story of every change is in the repository's history.

## Unreleased

- A read writes and deletes files only in its own folder of the cache. `--dir` is gone: the `files:` line names the
  page's folder, copy it to keep it. A page is one page under its address in plain letters and with %-escapes.
- A cookie and a reader's key go only to the host they belong to, over a redirect too. An address that carries a token
  in its `#fragment` goes to no public reader by `--allow-external` alone, as one with a token in its query.
- A page whose certificate is not accepted is still read, and the answer now says so in a `certificate:` line. Such a
  server gets none of the site's cookies and leaves none. A connection that broke is asked again with the certificate
  checked. On Windows certificates are checked under a user name outside ASCII too, and by the machine's own list of
  authorities, a company's proxy among them.
- A wall met with a site's old cookies is asked again without them, in the same read. `--clear-cookies` is gone.
- yt-dlp installed as a `.cmd` reads every video address, one with an `&` or a `%` in it too.
- A read starts the machine's own programs alone, those of the absolute entries of `PATH`, and yt-dlp takes no settings
  from the folder the agent works in.
- For an address that may carry a secret an advice says first that `--force-external` is for a public page; the agent
  decides whether it is one, and does not ask you.
- Over MCP a switch sent as a word is taken for what it says: `"false"` is a no, `"true"` a yes, anything else is named
  under `ignored:`.
- The MCP server opens a page's own files in its folder of the cache, and no others: not a copy of that folder
  elsewhere.
- A server that sends a little every second is cut after 10 s below 1 KB/s again, also with curl_cffi 0.17.1 and with no
  curl at all: such a page held a read for 42 s.
- A row of a table in an Excel, Word or PowerPoint file is one line: a line break inside a cell is a space, so a header
  of many columns stays above its figures.
- `--setup` that could not download every OCR language says which command gets the rest.
- A session is kept by whichever tier read the page, and the browser gets the cookies of the whole site.
- The reference files are less than half as long: they keep what a user of the skill acts on. How the skill is
  built, and what was measured, is in `docs/` on the `dev` branch.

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
