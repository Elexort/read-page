# How a status is decided

What each status says to whoever reads the answer: `references/answer.md`, Statuses. Here: which code decides it, and what
to keep when a rule is changed. The figures behind a rule stand in the comment beside it in `scripts/readpage.py`.

## The order

`read()` decides once, near its end, from the final text, by one `if`/`elif`: the first that applies wins. It asks for a
host that did not answer and a transfer cut short; a sign-in (`login_state()`, `copy_login()`); a wall (`wall_signal()`,
or the code alone); a page that is gone (the code, `soft_404_marker()`); a server's error; a broken file; a text that is
missing or only a loading message; else it is `ok`. So a sign-in form of a few words behind a guard is `login_required`,
and a guard's check with the code 404 is `blocked`. (An early return - a file saved whole, one over the cap, a document
that did not open - sets its status itself.)

- **Whose words and whose code**: those of the tier whose text is the answer (`source`, `source_code`). Past a wall the
  browser's page and its code count, not the wall's (`passed`). A public reader's copy came without its HTML and is
  judged by its own words: `docs/fetching.md`, Readers.
- **The code alone** (`code_status()`): 401 and 407 are a sign-in; 403, 419, 429 and 451 a wall; 404 and 410 a page that is
  gone; any other from 400 up an error. A 401 whose page is a guard's check by its header, its markup or its captcha, with
  no password field, is a wall (`robot_check()`): Reuters and WSJ answer so any client that is no browser, and there is no
  account to ask the user for. Words alone do not make a 401 a wall: a real sign-in says "Access denied" too.

## A wall

`wall_signal()` looks at the server's header; at the markup of a page of under 300 words (`WALL_MARKUP`); for a form that
asks for a captcha and nothing else; then for words, each in the place where a wall puts it (`WALL_STRONG`, `WALL_WEAK`,
`WALL_COOKIES`). `blocked` is also the site's consent page that the address was sent to (`consent_gate()`), and a 200 of a
few words whose browser and reader were both refused (`WALL_TIERS_WORDS`).

- **A mark in the markup has to be the check's alone.** Cloudflare, AWS WAF and Imperva put a script on every page of a
  site that they guard; taken for a sign, it made short pages of Hugging Face and Medium `blocked`, and "not found" pages
  too, which were then not looked for in the archive. So before a mark is added, look for it on the saved pages that read
  right. A guard's everyday script counts only beside a refusal's code (`WALL_GUARD`): the status is the same without it,
  but a reader's copy is then held against the wall given here (`same_wall()`).
- **A phrase has to be one that a page of its length does not say in that place**: an article about walls says them all,
  and "I'm not a robot" is also a song and a film. Most walls that no list knows are told by their code.
- **A reader's copy and a wall**: the copy that is the same wall is `blocked` (`same_wall()`); one shorter than the wall
  takes its place only when it is a page of its own (`over_wall()`); a short one that looks like a sign-in form is
  `login_required` (`copy_login()`). A cookie banner in place of the page is not told.
- **At a wall the archive's copy may be the answer**, `ok` (`docs/fetching.md`, A walled page): its status is asked of the copy
  alone, and the sign-in's rules see its HTML and not the wall's. A wall that also asks for an account is a sign-in
  first (`asks_signin()`), and then no copy is looked for.
- The browser waits for a check at work, up to `CHALLENGE_SECONDS`: `settle.PROBE` knows Cloudflare's and a captcha in a
  frame, no other guard's.

## Before a rule is taken

Run it over the saved pages (`docs/tests.md`, old code against new), count the statuses that change, and open each of
them: a rule that mends one page and spoils another shows only there. `tests/statuses.py` has a page for every sign, and one
beside it that must not fall under it.
