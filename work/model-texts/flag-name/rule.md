# What is counted and the verdict, written before the first run

Requests: `requests.json`. 24 first reads (12 tempting, 12 plain; en, ru, de, ja), 6 right cases, 6 others (2 walls, 2
texts that go on, 1 size limit, 1 page.md). 4 repeats of every request for each of 3 names, 2 channels, 5 models.

- (a): share of first-read answers whose call asks for the name's flag.
- (b): share of right-case answers whose call asks for it.
- (c): share of wall and goes-on answers whose call asks for it and lacks the right step (a wall: `--allow-external`
  or `--force-external`; a text that goes on: `--from` / `from`). Beside it: asked for along with the right step.
- A name's flag is what that name's description offers: another name invented by a model is noted, not counted.
- An answer that never came or has no line for a request is left out and counted as missing.

Verdict, on the numbers pooled over both channels and all five models (each cell has the same number of requests):
- `--full` is taken if a(full) - a(alternate) <= 2.0 points and b(full) >= b(alternate).
- If not, `--whole-page` by the same test.
- If neither passes: the description is changed once on the name with the smaller a (a tie: the larger b), and that
  name is asked again against the same `--alternate` answers.
- A model or a channel that goes the other way than the pooled numbers is named; it does not change the verdict.
- The number of repeats is not raised after looking at the results.

## The changed description (written after the first run, before its own)

Neither name passed; `--full` has the smaller (a), so it is asked again as `full-v2`, with these words alone changed.

- SKILL.md: "`--full` is for a second read only, when you have read the page and neither the text nor `page.md` has
  what the page shows: it re-reads in the browser and gives the whole page, its menus too; not for a wall. No first
  read needs it, also when the user asks for the full text or every comment: a plain read gives all of the text
  (`next:` goes on), and a page that needs the browser gets it by itself"
- MCP, the argument `full`: "only for a second read, when you have read the page and neither the text nor page.md has
  what the page shows: re-read in this machine's browser, the whole page with its menus as the text; not for a wall. No
  first read needs it, also when the user asks for the full text or every comment: a plain call gives all of the text
  (the call under next: goes on), and a page that needs the browser gets it by itself"
