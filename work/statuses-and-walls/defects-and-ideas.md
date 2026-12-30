# Statuses and walls: the defects, and two ideas

Each is measured first. The pages are rows of `docs/sites.md`. How a status is decided: `docs/statuses.md`.

## Defects

- **Sign-in pages that are missed**: the rules read 92 of 187 saved sign-in pages `login_required`. Two signs were
  left out when they were made: a title, and a sign-in address in other languages. A title is one sign more beside
  another (a password field, a sign-in phrase, the address), never enough alone: that is decided, for an article on
  how to log in has such a title too.
- **The fragment line weighs a page's menus against a whole text**: the Federal Reserve's statement (one menu of more
  than 80 words) and the ECB's reference rates (a page that is one table) read `maybe a fragment` and show `page.md`.
  A links block of any size is a crumb when the extractors agree, or a fragment's answer starts at the text's first
  line. The agent that sorted the old register of test findings proposed to take this one up with the extraction items;
  nobody has decided it. Two more pages (2026-12-28), the text whole in `content.md` on both: the Singapore police's
  statement on Megaspeed (20 % of the page's words) and thestar.com.my's "City-state to charge Megaspeed cloud firm"
  (28 %). An agent found the first by the outline and gave the second up at the menus. Idea: an answer that shows
  `page.md` starts at the article's heading or at the largest block, not at line 1.
- **A notice that the site needs JavaScript reads `ok`**: `https://www.fedlex.admin.ch/eli/cc/2022/491/en` (and `/de`,
  `#art_19`), 205 words in five languages, no advice, no browser tried; an agent lost three calls before `--alternate`
  gave the act whole (99 KB). The mount node is an empty `<app-root>`, which `STATIC_SHELL` does not know (`div` and
  `main` with five ids), and the notice is over the 400 characters under which a text is weak. In 1 628 saved pages an
  empty `<app-root>` stands on fedlex alone. Idea: a text of under 300 words that says "JavaScript", on a page with a
  script, is weak and goes to the browser. Of 2 075 saved reads that HTTP alone answered two are such (a video's notice on
  dw.com, xkcd's joke), so the rule costs next to nothing.
- **A page that is only markers reads `ok`**: `https://ratings.fide.com/top.phtml?list=men`, one heading, twelve
  `[tab · loads on click, not extracted]` and fourteen pictures, "284 words", no advice, no browser tried; under
  `--alternate` the table of 100 players is there. The markers count as the page's text where `read()` decides whether
  the text is weak: weigh it without them, but with the links' addresses (without these 51 of 2 075 good reads fall
  under the 400 characters, Wiktionary's short entries most of all).
- **A longer page that says it is not there reads `ok`**: `https://medium.com/@adbar/trafilatura` answers 200 with "PAGE NOT
  FOUND", "404" on two lines over four stories to read instead, 324 words; a marker counts on a page of under 40 words and a
  phrase under 200. Of 4 523 saved reads 8 addresses are such, 4 of them made up for the purpose; the real ones say it in
  a line that is nothing else ("404 — not found", "404 not found"). Idea: such a line among the first counts at any
  length, unless the address itself speaks of a 404 (an article on the code, as MDN's, is titled so).
- **A check for robots with HTTP 401 that only its words tell** is `login_required`: `immobilienscout24.de/expose/150498632`,
  "Ich bin kein Roboter". Words alone do not count beside a 401, for a real sign-in says "Access denied" (2026-12-30).
- **A walled Google document** whose good text came from a public reader ended `blocked`, "a challenge page". Met on
  2026-12-27 with the wording test's stand-in network; the cause was not looked for.
- **`pypi.org/project/NAME`** without its last slash reads `blocked`, "Client Challenge", while the address with it reads
  whole. PyPI's edge asks for a check there, with HTTP 200, at every project; in the browser it ends at a captcha. A slash
  more or less opens none of 29 other walled addresses (2026-12-30), so it is a case of one site: PyPI's open JSON, as
  npm's is read, or the slash for this site alone. The developer decides.
- **Two pages the sweeps of 2026-10-31 left open** still fail on 0.5.4: unetway.com's posts stay at a script's
  "Redirecting... Loading" in the browser (`empty`), and truevalue.com answers HTTP 406, no browser tried.

- **What is known and left of the rules made on 2026-12-30** (a page that is gone; a reader's copy judged by itself). None
  was met on a saved page:
  - an archived article whose title and `<h1>` are both the home page's is refused (`archived_copy_why()`);
  - an address sent to the site's home page, whose answer is a wall by its words alone with code 200: the archive is asked
    though the browser then opens the page;
  - behind a wall or a 401, a real short copy with the site's sign-in box in it is `login_required`: its words do not tell it
    from a form;
  - a reader's copy that is a cookie banner alone is `ok`, also where the wall had more words;
  - a reader's copy that is a wall in no list's words, and another one than this machine was given, is `ok`;
  - the number of comments that a copy lacks is not said where many short lines follow it (`reader_copy_said()`).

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
- A second count (2026-12-30, 42 walled addresses of an outside set whose text is known, one read each, with every wall
  sent to the browser; read = half and more of the known words): HTTP and the browser 16, with the free readers 28, with
  the archive's copy after them 33. Of the 26 that stay shut to this machine the archive gave 8 and had none, or none within
  20 s, for 13; its copies were from three weeks to five years old.
- Before the next count the tool takes articles alone (the registry's walled rows among them), skips an address that
  is not `http(s)`, says why a read ended in `error`, and tells a copy's text from the archive's own page: six copies
  of six sites read `ok` with the same 203 words. How the tool is run: `docs/tests.md`, Other instruments.

## Idea: a status of its own for a paywalled page

Its signal today, a page's own `isAccessibleForFree: false`, fires on 87 of 285 publishers' pages, 4 of 165 free news
pages (premium articles) and none of 520 Wikipedia pages.
