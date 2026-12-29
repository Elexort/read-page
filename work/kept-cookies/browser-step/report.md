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

MEASURES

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

By a separate agent on Opus, three rounds: REVIEW
Not taken: the rule of starting and trying again is written twice, for Playwright and for `--dump-dom` (debt; they share too little to join now).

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
