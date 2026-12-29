# The browser's step: report

Branch `browser-step`, `dev` merged in, nothing pushed. All of A, B and C is done.

## What a read does now

- **A wall, however long, goes to the browser** (B1), before a public reader or the archive is asked (C2). Where the browser gets the
  page, no address leaves the machine. A 404, a 410, a dead host or a 5xx that is no wall: as before, the archive and readers at once.
- **The browser goes under the usual name of its version of Chrome** (C1), in the header, to scripts and in the client hints, in
  another site's frames too. Nothing else is changed.
- **A site's next page goes to the browser too** where only the browser got the last one past a wall (A).
- **Chrome by `--dump-dom`** (B2): what it printed is kept when it does not exit in time; without its `</html>` it is told as a part.
- The advice names Playwright (B3). The private point (B4) is mended in the first commit; its note in `local/` can go once it is released.

## The note of A

| Asked by the brief | Answer and reason |
|---|---|
| Where | A field `b` of the cookie's entry in the host's jar: no second way of keeping something about a host |
| Keyed by | The cookie, so it reaches the hosts that the cookie reaches by its `Domain` |
| Four reads at once | Written with the jar, by the jar's own lock and replacement |
| How long | As long as the cookie: 6 hours, or until it is deleted |
| What takes it back | The cookies' end alone; and a read that opened the page only without the old cookies writes new ones, unmarked unless it too was the browser's |
| HTTP first? | Yes: it tells a document, a redirect, a 404. The browser starts beside the extraction |
| What is said | Nothing in the answer; `noted` in the debug log's "browser needed" |

No note after `blocked` or `login_required`, past a certificate, or where HTTP gave the text after the check (EUR-Lex). A noted site stays on
HTTP where there is no Playwright: `--dump-dom` takes no cookies.

## What the checks showed

Old is the branch's base. The machine was at 70 to 90 % load from other work throughout, so seconds are rough. The live runs were made once,
on 2026-12-29 and 30, partly before the later fixes; what changed after each is said.

| Measured | Old | New |
|---|---|---|
| 42 walled addresses: read (half the known words and more) | 9 | 16, none lost |
| ... median of all 42 | 8.5 s | 12.2 s |
| ... slowest | 27.6 s | 31.6 s |
| Worst case, local stand-ins, readers never answer | 41-42 s | 55.0 s, the deadline; a reader still has its 12 s |
| booking.com, second and third hotel with the jar (4 reads) | 1 846-2 068 words, 4-5 s | 2 277-2 664 words, 14-18 s; with an empty jar 2 332-3 230 words, 13-17 s |
| EUR-Lex, second pages | 3-6 s | the same word counts, 3-7 s, by HTTP |
| PMC's PDFs (10 reads) | 0 | 2; the site was shut that day, it shows little |

- The 42 ran on the tree after the first review; the code changed since for a 5xx without a wall, a consent page and frames.
- **Ordinary pages, live**: 43 addresses, one read a side. Six lost under the usual name (question 1), read again after the mend: one of them (RTL) failed once
  with no answer from the program, cause not found, and was read `ok` by hand right after. Of the other 37, 32 had the same words
  (96 % and more) and one failed on both sides; nv.ua, washingtonpost.com and windy.com gave more, a GitHub issue 116 words for 136: the lines of its avatars and one name, which its scripts draw late.
- **Ordinary pages, saved**: 40 from a local server, two rounds, the browser's step alone: the same text in 79 of 80. **The new code is 0.16 s slower at the
  median, over the bound of 0.1 s** (question 2). In parts: the name and the empty page 0.04 s in the headless shell, the sandbox up to 0.09 s.
- **Suites**, none failing. Windows, on the final code: `browser_live` 73, `browser_start` 29, `sources` 128, `fixes` 228, `contract` 309, `formats` 222,
  `office` 94; before the last merge of `dev` and the last small fix: `statuses` 129, `timeouts` 33, `deadline` 22, `security` 123, `channel` 56. WSL, on the
  final code: `browser_live` 73, `browser_start` 29, `sources` 128; before it: `statuses` 128, `fixes` 222, `contract` 300, `timeouts` 33, `deadline` 21,
  `security` 101, `channel` 23, `setup_audit` 40.
- Lint clean. The new checks fail on the old code.

## What still tells that a program reads

`navigator.webdriver` is true; the headless shell has no plugins and no `window.chrome`; Chrome by `--dump-dom` keeps "HeadlessChrome" (its flag for
a name empties the hints); at a consent page the browser says HeadlessChrome on purpose (question 1).

## Beyond the brief

- The page's status is that of its last document: a page that a challenge let in (403, then 200) was `blocked`.
- A challenge is waited for up to 8 s; it was left after a second of quiet.
- A wall's mark in a header of the browser's own page counts.
- A 5xx that is a wall which the browser meets too still gets the archive's copy.
- The consent page: question 1.

## Doubtful, or not checked

- No Mac here. CI's `browser (macos)` will show the live suite there: walls, the note, the names and hints, the sandbox by the processes' command lines.
  It will not show a harness's own sandbox around us (`sandbox-exec`), nor WebKit, which keeps its name.
- After Chrome by `--dump-dom` the readers are asked all the same: it tells no status, so a refusal could pass for the page. `CHANGELOG.md` says so.
- A page of under 40 words past a wall still sends the read on to the readers. `--force-external` asks them at once, as before.
- An API's refusal in JSON or plain text is not sent to the browser.

## Review

By a separate agent on Opus, three rounds: 12, 9 and 2 findings, all mended but those below. The last small fix, how a consent page printed by Chrome itself is
recognised (`same_gate()`), has its checks but was not reviewed again.
Not taken: asking no reader after a `--dump-dom` page (above); the rule of starting and trying again is written twice, for Playwright and for `--dump-dom` (debt; they share too little to join now).

## For the lead

1. **Before `dev` is pushed**: the first commit and its line in `CHANGELOG.md` tell of B4, and released versions have it until the release. Push and
   release close together, or push after deciding that this is acceptable.
2. `ARCHITECTURE.md`, One read, step 4, the last sentence: "When the page is gone or dead, readers or the archive start at once, if step 3 allows; at a
   wall they wait for the browser's turn (`readers_wait()`)." Step 6, before "the browser": "(at a wall first, `wall_opened()`)".
3. `ARCHITECTURE.md`, A page over HTTP, after "One cookie jar a host": "a cookie's `b` says that the browser got the text it let in (`drawn_site()`)."
4. `ARCHITECTURE.md`, A child process or a line of its own: "The browser: its sandbox is on, and it is started without it only where the machine refused it
   before any address was given (`docs/fetching.md`, The browser)."
5. `ROADMAP.md`: `kept-cookies` and the first point of `browser-driver` are done.
6. Possible, not done: a report of the machine's state could say that the browser runs without its sandbox there (Docker, root).

## Questions for the developer

1. **A consent page.** Under the usual name six Dutch sites of one publisher (Volkskrant, AD, Trouw, Parool, NU.nl, RTL), which are read today, send the
   browser to a page that asks for a choice, and the article is lost. To a browser that says it is headless they give it. So there the browser keeps
   its own, true name. It is one rule for every consent page, nothing is accepted for the user, but it goes beyond "the usual name everywhere". Keep it
   (recommended: otherwise pages that open today are lost), or let such a page be `blocked`?
2. **0.16 s more for a page that needs the browser**, measured on a loaded machine. It is the price of B4 and of the name, both ordered; the brief asks before
   anything over 0.1 s. Accept (recommended), or measure again on a quiet machine first?
