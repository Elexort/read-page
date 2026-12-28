# The checks before 0.5.5: the acceptance bench and the stress round (2026-12-28, on 7d4467b)

"0.5.4" is the installed copy, asked for the same pages on the same day. What the checks found is in 0.5.4 too: no
regression. Raw output: the git-ignored `local/release-0.5.5/`.

## Counts

- **The bench**: 71 of 71 right (0.5.4: 71 of 71). 96 answers, at most 9 939 bytes and 278 lines, no CR, exit code 0;
  67 of 71 repeated calls from the cache, the other four walls and errors, which are not kept. Half of the cases took
  2.9 s or less, the longest 26.9 s (gnu.org did not answer; a public reader gave the page).
- **Every text against 0.5.4's**: 67 pages of the bench and 42 of the round word for word the same; the rest differ by
  what the sites changed between the reads, by the reader that stood in for gnu.org, or in the folder's name alone.
- **The sandbox's self-test**: the CLI half right at once; the MCP half on the second run, after one connection reset on
  the loopback at step m1.
- **The round** (`tools/agents/tasks/0.5.5.md`, Haiku): 8 of 8 answered, none failed, no call refused, 54 calls of the
  skill. A sample of the facts held in seven answers; in the eighth the figures for nuclear were wrong, from the
  workbook's split head. The agents' grades: 4, 4, 3, 4, 3, 3, 4, 4.

## What this version changed

- `--dir`, `--clear-cookies`: no agent asked for them.
- An address that may carry a secret: two were given, neither went out, and no agent asked its user about it.
- `without-old-cookies`: no read of the round needed it. On GitHub's sign-in it cost 0.5 s for nothing; on a Bloomberg
  article read again it gets the open part from the site itself, where 0.5.4 sends the address to Jina and answers with
  menus first.
- Cut as `slow`: nothing, anywhere.
- defuddle.md through `siteapi.OwnHost`: works (HTTP 200, a text as long as 0.5.4's).

## Not checked

- Another model than Haiku; MCP with a real task.
- Whether an agent sends out a public address that only `--force-external` opens: the one that had such an address cut
  the `sid=` off and read the plain one.
- A slow server cut by the new floor in a live read: its suites alone show it.
- The Financial Times, Reuters and Stack Overflow in agents' hands: their web search refuses those domains.
- A line break inside a cell in Word and PowerPoint files.

## Where the findings went

The workbook's split head is being mended before the pin. The others are in `work/statuses-and-walls/`,
`work/answer-and-continuation/`, `work/main-text-choice/`, `work/words-and-code-form/`, `work/test-rig-debts/` and
in `ROADMAP.md` (slow-and-repeat-reads, pdf-and-sheet-layout); the pages are rows of `docs/sites.md`.
