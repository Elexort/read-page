# Statuses and walls: the defects, and two ideas

Each is measured first. The pages are rows of `docs/sites.md`. A status is decided by `wall_signal()`,
`login_state()`, `paywall_signal()` and a chain near the end of `read()`; the reasons are in comments of `readpage.py`
alone.

## Defects

- **Sign-in pages that are missed**: the rules read 92 of 187 saved sign-in pages `login_required`. Two signs were
  left out when they were made: a title, and a sign-in address in other languages. A title is one sign more beside
  another (a password field, a sign-in phrase, the address), never enough alone: that is decided, for an article on
  how to log in has such a title too.
- **The fragment line weighs a page's menus against a whole text**: the Federal Reserve's statement (one menu of more
  than 80 words) and the ECB's reference rates (a page that is one table) read `maybe a fragment` and show `page.md`.
  A links block of any size is a crumb when the extractors agree, or a fragment's answer starts at the text's first
  line. The agent that sorted the old register of test findings proposed to take this one up with the extraction items;
  nobody has decided it.
- **A walled Google document** whose good text came from a public reader ended `blocked`, "a challenge page". Met on
  2026-12-27 with the wording test's stand-in network; the cause was not looked for.
- **pypi.org/project/requests** without its slash reads `blocked`, "Client Challenge", while the address with it reads
  whole: the cause by hand.
- **A page that does not exist, behind a wall that the browser passes, reads `ok`**: booking.com's
  `/hotel/de/adlon-kempinski.html` answers HTTP 202 with a check, the browser passes it and gets the site's 404 page,
  and the answer is `ok` with 118 words of the site's own (2 reads of 2, 2026-12-28). With an earlier read's cookies
  the same address answers 404 and reads `not_found`. The manifest keeps the first answer's 202, so the code of the
  page the browser ended on seems not to be weighed; the cause was not looked for.
- **Two pages the sweeps of 2026-10-31 left open** still fail on 0.5.4: unetway.com's posts stay at a script's
  "Redirecting... Loading" in the browser (`empty`), and truevalue.com answers HTTP 406, no browser tried.

## Idea: a walled page read from the web archive

Or the archive named in its advice.

- For it: two of three models found the right answer in the archive by themselves. Against it: a copy is old, reads
  like the live page, and adds about 20 s.
- A first count (2026-12-06: `tools/wall_archive.py` over the 51 saved pages whose read was `blocked`, each one's
  latest copy read through the skill) settles little. Only 15 of the 51 are articles, the pages a copy could stand in
  for: 16 are addresses made up to see a site's 404 page, 17 are sign-in and account pages, 2 are local files and one
  is a front page. Of the 15 the copy read as a text on 4 (the Telegraph's three live pages, 5 300 to 7 400 words
  each, and one of Libération's three); on 6 it was a wall itself or under 50 words; one had no copy; and 4 reads
  ended in `error`, which the tool does not explain.
- Before the next count the tool takes articles alone (the registry's walled rows among them), skips an address that
  is not `http(s)`, says why a read ended in `error`, and tells a copy's text from the archive's own page: six copies
  of six sites read `ok` with the same 203 words. How the tool is run: `docs/tests.md`, Other instruments.

## Idea: a status of its own for a paywalled page

Its signal today, a page's own `isAccessibleForFree: false`, fires on 87 of 285 publishers' pages, 4 of 165 free news
pages (premium articles) and none of 520 Wikipedia pages.
