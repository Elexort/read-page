# Fetching a page

Read this before changing how a page is fetched: HTTP, the browser and its guard, the public readers, a site
adapter, the archive or the screenshots. The code is `scripts/readpage.py` unless another file is named; how a
step's time bound is sized is in `docs/deadline.md`, encodings and addresses in `docs/languages.md`.

- The order of the sources, and which of them start at once: `read()`.
- HTTP: `fetch_http()`; the TLS fingerprints and their order: `impersonations()`.
- The browser: `browsers()` finds one, `render()` runs it; when a page is done: `scripts/settle.py`.
- A page a browser has to pass before the server answers (a challenge, a step to a file): `browser_step()`.
- The public readers: `external_read()`; the archive: `archived_text()`.
- A site's own API: `scripts/siteapi.py`. A new reader or adapter: `docs/adding.md`.
- Screenshots: `scripts/screens.py`.

## HTTP

A page is asked by one of three clients: curl_cffi, the system's `curl` or urllib (`_cffi_follow()`, `_fetch_once()`,
`_fetch_urllib()`). None of them follows a redirect by itself: each hop goes through `hop_refused()` first. The first
address is not checked, for the user may ask for an internal page. To ask one more page in a read, copy the meta refresh
in `read()`. The three differ in cookies, limits and more (`ROADMAP.md`, one-page-fetch): until they are one, a mend in
one is looked for in the other two.

A certificate that is not accepted is read past by curl_cffi alone, one host at a time, in `_cffi_follow()`; `curl`,
urllib, the browser and the pictures refuse such a server.
- Only the certificate's own fault leads there (`certificate_fault()`, libcurl's 60). It is told by libcurl's number, for
  the words change with the version and the TLS library, and they may quote the certificate, so an answer says it in
  words of ours. Any other TLS failure is asked once more with the check on (`tls_spoilt()`): a filter breaks a good
  site's handshake now and then.
- From that host to the last hop no stored cookie and no validator goes out, not to a plain http address either, and
  what comes is kept nowhere: a jar of that request alone. The same for what the page itself names, a meta refresh and
  the pictures: `no_session()`, for all three clients. Its text is not saved under the address its redirects ended on
  (`store_final()`). Of about 2 000 saved reads (2026-12-28) 11 had gone unchecked, and one of them had a cookie to send;
  the 6 whose cause a log tells met a broken handshake, not a bad certificate. The price is paid behind a proxy that
  opens TLS and whose root this machine does not have: sites keep no session from read to read there, and a file behind
  a browser's step stays shut (EUR-Lex's PDF, read behind mitmproxy).
- The result of a fetch carries the mark (`f["tls"]`), and each place of `read()` that goes on with another answer calls
  `note_tls()`.
- Whom curl_cffi trusts: its own list and the machine's, on Windows by `cffi_roots()`, on Debian by libcurl's own look
  into `/etc/ssl/certs`; on macOS the list alone. libcurl's option for it, `CURLSSLOPT_NATIVE_CA`, is not to be used:
  Windows then asks the addresses that a certificate names, outside the read's clock and past `hop_refused()`.

A slow server is cut in all three (`HTTP_LOW_SPEED`), but not by the same code:
- one that sends a little, by `above_floor()`, the skill's own floor in the loops that read a body (curl_cffi, urllib).
  Do not take it out for libcurl's options: from curl_cffi 0.17.1 on each chunk read starts their 10 s anew, so a
  trickle held a read for 42 s. A new loop that reads a page's body goes through it;
- a silent one, where that loop gets no turn, by libcurl's options in `_cffi_get()` and by urllib's socket timeout;
- the `curl` program by its own `--speed-limit`.

The page a read is about is asked through `fetch_page()`: a wall met with an earlier read's cookies is asked once more
without them, by one request, and `_render()` does the same in the browser it has open. The bookkeeping is
`_COOKIE_RUN`: which cookies were there before, which of them went out, what this read wrote; it is by value, for four
reads may share one jar. `settle_session()` ends it. A page that no old cookie went to is asked once.

What keeping cookies between reads gives (2026-12-28): a site checks the browser once, and the cookies it leaves then
let plain requests in.
- EUR-Lex: a PDF in 3.3 s and not 6, a judgment's page in 1.5 s and not 5 to 6, the same text byte for byte (4 pairs
  of 4).
- PMC: an article's PDF opened at once with the cookies left by a read of its supplement (one case); without any, 24
  reads of 27 ended at the site's captcha. They did not open another article's PDF.
- booking.com: a second hotel in 3 to 4 s and not 10 to 14 (12 pairs of 12), but its text lacked what scripts draw, 14 to
  27 % of the words: the reviewers, the places nearby. So where HTTP met a wall and the browser gave the text, the cookies
  say so (`b` of a jar's entry, `note_drawn_site()`), and the site's next page goes to the browser too, with them
  (`drawn_site()`). The note is on the cookies because it is about what they let in: it reaches the hosts they reach and
  ends with them. EUR-Lex, where HTTP gives the text once the browser has passed the check, gets none; nor does a read
  that ended at a wall, or a page past its certificate.
  With it the second hotel has the words of a read with an empty jar and takes its time, 13 to 18 s (2026-12-29).
- A trial shows this only on a day when the site can be passed: of 17 other sites tried on 2026-12-27 nine stayed shut
  with cookies and without, PMC among them, and EUR-Lex was closed for maintenance.

Other fetches have functions of their own: a page's pictures `picture_phase()`, a site's API `siteapi.get_text()`, a
public reader `_reader_call()`, a download of `--setup` `envsetup.fetch()`.

## The browser

Which page goes to it is decided in `read()` after the extraction (`need_browser`): one whose text is weak, for the page
is an empty shell (`STATIC_SHELL`), says that it is loading (`LOADING_LINE`), is an app with a few words
(`THIN_APP_WORDS`), or gives under 400 characters or under 5 % of what it shows; a `#/` route; every wall, however long;
a page of a site whose last one only the browser got past a wall (HTTP, above); any page on `--alternate` and
`--screenshots`. A page without a script goes only as an empty shell or a wall, a 404, a 410 or a 5xx only as a wall: a
browser gets the same. Where the need is plain earlier, the browser starts beside the HTTP request or the extraction
(`early_render`). The measures are in the comments at these names, a read's own decision in the debug log ("browser
needed").

- The browser is no stronger HTTP client: Cloudflare detects headless Chrome even with patched fingerprints, where
  curl_cffi gets the same page without any JavaScript.
- It is launched in two ways: by Playwright (or Patchright), and by Chrome's own `--dump-dom` where no library starts
  one (`READ_PAGE_SKIP=playwright` forces that). A launch flag may have to go into both. What `--dump-dom` printed is the
  page however Chrome ended; without its `</html>` it is told as a part. It knows no HTTP status and takes no cookie along.
- Its sandbox is on, in both ways (Playwright leaves it out unless told `chromium_sandbox=True`). `sandbox_ways()` gives the
  ways a browser is started, each tried when the one before it did not start: by itself; with an installed browser's
  helper (below); without a sandbox. For few refusals say what they are: seen as root and under Docker's seccomp profile,
  with no-new-privileges, under a low integrity token on Windows. Root on Linux goes without at once. **Never because a
  page ended it**: a page could do so to be opened anew without the sandbox. So `first_page()` proves the page's process
  before any address, and after `--dump-dom`, which is given the address at the start, an empty page is asked: where that
  one prints, no other way and no other browser gets the address. The debug log's `launch` has the way as `sandbox`.
- **A Linux that keeps the sandbox from our browser** and not from an installed one: AppArmor on Ubuntu since 23.10 gives
  user namespaces only to a program that has a profile, and some kernels are told to give them to none.
  `ownenv.userns_refused()` reads it before the start. Our browser then gets the setuid helper of an installed Chrome or
  another of `ownenv.SANDBOX_HELPERS`, by `CHROME_DEVEL_SANDBOX` in the environment of that one start.
  - Chromium asks for namespaces even so and takes the helper only where they are refused. Under it a page's process has
    a network and process numbers of its own and the filter of system calls, as in the other sandbox; but no user
    namespace, and it shares the numbers with the browser's other pages.
  - The helper, and not that Chrome in place of our browser: the text is then made by the same browser as everywhere, and
    it starts in 0.09 s, Chrome in 0.17 (without a sandbox ours takes 0.07; Ubuntu 24.04, 2026-12-31). The installed
    browser itself goes first only where no helper can serve ours (`browser_order()`): under no-new-privileges, where ours
    is another account's file, for which Chromium does not heed the variable, and where the helper is not fit, as on
    GitHub's Ubuntu, whose image opens `/opt` to everyone.
  - A helper is root's setuid file at a path that its package gives it, with no folder above it that another could write
    to (`_root_alone()`); it is looked for nowhere else. Where the user has set `CHROME_DEVEL_SANDBOX`, theirs stands.
  - A start with it has 8 s, for one that hangs would take the whole step; after that the read goes on as with no helper.
  - With no helper the start is tried all the same, for the user may have given our browser a profile
    (`docs/setup.md`), and only root can look that up. The refused start takes 0.1 s of a read of 3, so it is not
    remembered between reads: a refusal remembered would outlast the profile that ended it.
- A challenge has quiet seconds while it works, so a page that still stands at one is not left before `CHALLENGE_SECONDS`;
  and the page's status is that of its last document, for the page it lets in comes by an answer of its own.
- Every launch is headless, in a fresh context or a throwaway profile: never the user's browser or profile. The one
  thing carried in is the skill's own cookie jar.
- A public page's browser goes out through `scripts/netguard.py`, under `browser_policy()`: the rule of
  `host_is_private()` applied to the very addresses the browser connects to, so the two change together.
- Where netguard steps aside, and what guards there (`guard_requests()`), is decided in `_render()`.
  `READ_PAGE_SKIP=netguard` takes it out.
- The driver is Playwright: the project installs it alone, and is to advise it alone. A Patchright the user already has
  is used, for that was their own choice (`ROADMAP.md`, browser-driver).

## Nothing kept warm between reads

A read's browser, defuddle worker and guard are its own and end with it. A browser kept for the next read would hold
200 to 300 MB idle in every client, have to outlive its harness's pipes and kills, and make MCP differ from the command
line. The one thing kept is the MCP server's spare Python process (`docs/mcp.md`).

## Against a site's protection

A read presents itself as a browser (curl_cffi's TLS, a headless browser under its usual name) and goes no further.
Engines that spoof a fingerprint, stealth frameworks and captcha solving are turned down: they exist to defeat
protections. The border: the browser that Playwright starts calls itself what its own version is called with a window,
`Chrome/N.0.0.0` and not `HeadlessChrome`, on each system with that system's own string, in the User-Agent, to scripts
and in the client hints alike (`first_page()`, `name_frames()`), and nothing else about it is changed or hidden:
`navigator.webdriver` stays true, every other hint is the browser's own. By a context's `user_agent` or Chrome's
`--user-agent` the hints would be made up or emptied. So Chrome by `--dump-dom` keeps its own name; and so does the
browser at a site's consent page (`own_name`, or a second look in the same browser): DPG Media's sites (Volkskrant, AD,
NU.nl) ask a visitor to choose, which this skill does not, and give a browser that says it is headless the article. A
wall gets an honest status and a legitimate way on: a public reader, the archive, the site's own API, the user's
browser.

## Discussions

Stack Exchange, Hacker News and X are read by `siteapi.py`, every message that the service gives, and written in the one
form of `scripts/threads.py`, whose docstring says why it is numbers and names and not nesting.

- **Hacker News: the site's own page**, not an API. One request has the whole tree (`indent` is the depth), in the page's
  order, with no paging even at 9 400 comments. The site's API (`_hn_items()`) takes a request a comment, so it is asked
  only when the page is refused. Algolia's gives the tree in one request too, but it is one more host that learns what is
  read, has no order of the page, and calls people by the names they had before a rename (226 of 1 269 comments in two old
  threads; the site's API does the same).
- The site sends a long page slowly: 2 500 comments in 10 s, 9 400 in 34. So a thread that has begun to come has
  `SITE_THREAD_SECONDS`, and what had come by then is the answer, `signals.partial`, with its number in the text.
- **Stack Exchange: one request with a filter made once** (`SE_FILTER`; `/filters/create` makes another, a filter never
  expires). An address has 300 requests a day without a key. `site=` takes a site's host name as it is, so a new site of
  the network needs no name of its own, only the pattern.
- **X: fxtwitter's `/2/conversation/ID`**, some 30 replies a page by likes, the cursor of one page asking for the next, 2 to
  4 s each. It gives the replies to the post, seldom the replies to those: a message says how many it has and its address.
  X counts more replies than anyone is shown (38 of 47, 240 of 276 with every page read).
- The conversation gets 7 of the site's 10 s, the post alone what is left, so a hanging conversation does not cost the post.
- Hacker News' text has no heading but its title: with fewer than two an outline lists where each piece starts, by its first
  message. On Stack Exchange the outline is the answers, their own headings put two levels lower.
- **A thread of any other site**: the page's own count of comments (JSON-LD, microdata, an attribute such as
  `comment-count`) is held against the comments marked in its HTML whose words are in the text (`comments_left()`); a
  page with as many elements marked as replies gets no line, for they may be the rest (WordPress marks its reply buttons so: its
  threads are told only when over half is missing). The line is written where a
  tenth of them or more is missing, on 11 of 3 146 saved pages, all of them threads. An article is let be, for it only
  counts its comments, and so is a page with several counts, a list of threads. Not told: a page that counts and marks
  no comment, and one whose comments the extractor lost.
- A service's own count stands beside ours wherever they differ ("38 of the 47"); an address of one answer or comment puts
  that message first.

## Readers

- Whether an address may go out is decided once, in `read()` (`ARCHITECTURE.md`, What may leave the machine). A key in
  the environment is the consent to spend that reader's credits; the address still goes out by the flag alone.
- At a wall the browser is tried first, and the readers are asked only if it does not get the page (`readers_wait()`,
  `wall_opened()`): then no address leaves the machine. It leaves them `READERS_TURN_TAILS` of the time. They start at
  once where no browser is to be had, where both turns do not fit, for a host or a server that is down, and on
  `--force-external`. Chrome's `--dump-dom` tells no status, so after it they are asked all the same.
- A key goes only to its own service, cookies to no reader. A redirect takes neither along: a request with a key goes
  through `siteapi.OwnHost`, which stays on the host, and `_CheckedRedirect` makes a picture's cookies anew for each
  host.
- Firecrawl, Exa and Tavily charge a credit for an error too (a 403, a 404), so each is asked at most once a read.
- A reader's copy may be the site's sign-in page: `signin_copy()` tells it, by two signs together. Neither a heading nor
  a link back is enough alone: of 4 292 saved reads the rule took none that was read right.
- A reader's text is judged by itself (`text_html` and `page_html` in `read()`): it came without its HTML, and the HTML at
  hand is the page that this machine was given. The wall's and the sign-in's rules get the copy's own title, heading and
  words; where the page given was a wall, an error or another page, the title, the share and `page.md` are the copy's too.
  A copy that is the very wall given here is refused by its words (`same_wall()`; only for a page known as a wall: a 403
  may carry the page itself). A short one with a sign-in heading on top, or sign-in words beside a line of a password's
  label, is a sign-in page where the site gave this machine a wall or a sign-in: a 401, a redirect to it, a password field
  (`copy_login()`; a "Log in" of a menu alone is no sign). A wall in no list's words that is another one than this
  machine's reads `ok`.
  Of 91 saved copies 9 had read `blocked` for the wall's markup or title (2026-12-30). A paywall that the page's own
  data tells of stays. A 404 or 410 of the server that is no
  wall stays `not_found`, whatever a reader has.
- What a copy lacks is not seen in it, so the advice says it of every one (`reader_copy_said()`; 78 of 2 800 saved reads
  are such copies). Looked for and turned down on 19 copies whose page's own HTML had come too (2026-12-29): tables or a
  comment count in that HTML with none in the copy. A wall's HTML has neither. What copies of one page did lack, by hand:
  Jina's a table that defuddle.md's and the page have; both free readers' the comments that the archive's has.

## A walled page

`refused_here` and `may_archive` in `read()` decide once, for all three calls of `archive_answer()`, whether the page
is behind a wall and whether the archive may be asked. At a wall it is asked beside the readers: both take 1 to 12 s,
and one after the other a page that stays shut would cost their sum. A reader's copy goes first whichever comes
sooner, for it is of today. A wall's code is no word of the page: one with a 404 or a 503 is a wall like any other,
until the browser passes it or finds the page gone itself. Of 42 walled addresses of an outside set 16 were read by this machine, 12 by the free readers, 5 by the archive; those that stay shut took 0 to 3 s
longer by the archive's step (2026-12-31).
- **Not asked**: for a page whose own data say it is paid for, for a sign-in (`asks_signin()`: a 401, a password
  field, a redirect to a sign-in, the words of one), for an address of the archive's own (`of_archive()`: it has no copy
  of its copies, and no advice names one). An address that may carry a secret goes to the archive as it goes to the
  readers, at a wall as for a page that is gone: under `--force-external`, for the agent that forces has decided.
- `archive_answer(wall=True)` refuses more than for a page that is gone: a copy that says it is paid for, one under
  `ARCHIVE_WORDS`, since the wall's own words are no measure for it, and one shorter than a text here that only its
  code calls a refusal: a 403 may carry the page itself (of 107 saved answers with a wall's code none did but behind a
  sign-in; refusals that no list knows run to 1 350 words of menus). `archived_copy_why()` also turns away the
  archive's own page and a copy that calls the site's root its canonical address with no word of the address in its
  title (`called_home()`: sites that send an old address home with code 200; 4 of 2 935 good saved pages name the root
  by mistake, hence the title).
- A shop's page may come as the archive found it, with other goods on it: nothing in the copy tells that.

## The same address with a slash more or less

`fetch_other_form()`, after HTTP's refusal and before the browser and anyone else: one request more, of the same site.
At a wall a slash is added, on a 404 or 410 the one there is taken away. The other two ways gave nothing and are not
tried (2026-12-31): 85 addresses with a 404 opened by a slash 0 times, 205 walled ones by either way once, PyPI's. Of
351 good addresses asked in their other form a slash too many gave a 404 on 48 of 270 (every Wikimedia wiki, GitHub
Pages), one too few on 1 of 81. It has `OTHER_FORM_SECONDS`, or a slow answer would eat the browser's time and send
the address to a reader. The answer is taken only when it is a whole page, not the refusal over again, and at the path
that was asked (`_same_path()`: a site may send the other form to a list or a front page,
or lose the query); the archive is still asked
for the address that was given.

## A page in parts

`next_part()` names the next part of a page (`rel=next`, the link that ends a site's Markdown: Discourse sends 20 posts of
a topic); the read does not fetch it, for a topic of 443 posts is 23 requests, and some sites answer the second with a
check. It stood on 15 of 3 175 saved `ok` reads (2026-12-30), all of them pages in parts. The number has to stand under a
name that counts parts (`_PART_KEY`): WordPress's rel=next on `?p=123` is the next post. The page wrote the address and
the advice names it, so whitespace, another scheme or host, or anything but a number there makes it none.

## A page that is gone

A 404 or 410, words that say it (the server's page, the browser's or a reader's), or a redirect to the site's home page
(`home_instead()`): the archive is asked in the same read, `archive_answer()`, before the readers for a code or the
home page, after them for words alone. A 404 that is a wall is a walled page, below.
- A home page of another site (`lands_on_root()` alone) keeps its place, for the page may have moved there
  (developers.google.com/protocol-buffers to protobuf.dev): the advice names the archive's address.
- One capture is asked for, the newest with code 200: redirects have other codes, so a copy from before the redirect
  comes by itself. Of 31 saved copies 29 were the page.
- `archived_copy_why()` turns away a copy that is itself a notice, a wall, a sign-in, the archive's own page or the site's
  home page.
- Of 3 881 saved addresses 16 ended on a home page, one of them the page asked for under a host of its own.
