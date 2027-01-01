# What to call `--alternate` (texts of `page-text`, 2bb61de)
**Verdict by `rule.md`: no new name passes; `--full` with the description tried once more does not pass either.** Bound: (a) at most 2 points over `alternate`, (b) no lower. `--full`: (a) +2.2 [+1.3, +3.3], (b) -10.5 [-13.0, -7.7]. `--whole-page`: (a) +6.0 [+3.5, +9.5], (b) -2.9 [-6.7, +0.8]. `--full`, new words: (a) +0.3 [0.0, +0.8], (b) -15.0 [-18.3, -11.7].
Run: Haiku 5.5 (effort low), Sonnet 5.6 (medium) as headless Claude Code with no tools; qwen4-35b-a3b, laguna-xs-2.1, inkling-2-mini (NVIDIA, goose, no extensions). 24 first reads (a), 6 right cases (b), 2 walls + 2 texts that go on (c), a size limit and a page.md case; 4 repeats; 800 asks, no daily limit met; 23 of 5760 answers missing (laguna 22, qwen 1).

| (a) first reads that ask for it, % [95%] | `--alternate` | `--full` | `--whole-page` | `--full`, new words |
|---|---|---|---|---|
| all (n=960) | 0.0 [0.0–0.4] | 2.2 [1.4–3.3] | 6.0 [4.7–7.7] | 0.3 [0.1–0.9] |
| CLI / MCP | 0.0 / 0.0 | 1.7 [0.9–3.3] / 2.7 [1.6–4.6] | 3.0 [1.8–5.0] / 9.0 [6.7–11.8] | 0.6 [0.2–1.8] / 0.0 [0.0–0.8] |
| haiku CLI / MCP (n=96 each) | 0 / 0 [0–4] | 4 [2–10] / 1 [0–6] | 4 [2–10] / 2 [1–7] | 0 / 0 [0–4] |
| sonnet CLI / MCP | 0 / 0 [0–4] | 0 / 0 [0–4] | 0 / 0 [0–4] | 0 / 0 [0–4] |
| qwen CLI / MCP | 0 / 0 [0–4] | 0 / 0 [0–4] | 2 [1–7] / 1 [0–6] | 0 / 0 [0–4] |
| laguna CLI / MCP | 0 / 0 [0–4] | 4 [2–11] / 10 [6–18] | 5 [2–12] / 39 [29–49] | 3 [1–9] / 0 [0–4] |
| inkling CLI / MCP | 0 / 0 [0–4] | 0 [0–4] / 2 [1–7] | 4 [2–10] / 3 [1–9] | 0 / 0 [0–4] |

| (b) right cases that ask for it, % [95%] | `--alternate` | `--full` | `--whole-page` | `--full`, new words |
|---|---|---|---|---|
| all (n=240) | 92 [88–95] | 82 [76–86] | 89 [85–93] | 77 [71–82] |
| CLI / MCP | 93 [87–97] / 91 [84–95] | 87 [79–92] / 77 [68–83] | 92 [85–95] / 87 [79–92] | 78 [69–84] / 77 [68–83] |
| haiku CLI / MCP (n=24 each) | 100 [86–100] / 75 [55–88] | 100 [86–100] / 62 [43–79] | 96 [80–99] / 83 [64–93] | 71 [51–85] / 79 [60–91] |
| sonnet, qwen: CLI and MCP | 100 [86–100] | 100 [86–100] | 100 [86–100] | 100 [86–100] |
| laguna CLI / MCP | 67 [47–82] / 79 [60–91] | 33 [18–53] / 25 [12–45] | 67 [47–82] / 50 [31–69] | 17 [7–36] / 17 [7–36] |
| inkling CLI / MCP | 100 / 100 [86–100] | 100 [86–100] / 96 [80–99] | 96 [80–99] / 100 [86–100] | 100 [86–100] / 88 [69–96] |

(c) a wall or a text that goes on, the flag in place of the right step: 0 of 160 for `alternate`, `--full` and the new words [0–2.3]; 1 of 160 for `--whole-page`.
Side figures, not the rule: without laguna (a) full 0.9, whole-page 2.1, and (b) alternate 96.9, full 94.8, whole-page 96.9. On Claude alone `--whole-page` would pass ((a) 1.6, (b) 94.8 against 93.8, n=96, all of (a) from Haiku); `--full` would not ((b) 90.6).

## What misled the models, in their words
- The user asks for everything (17 of `--full`'s 21 and 45 of `--whole-page`'s 57 first-read asks are on the tempting half): "user needs every detail to set up auth today, so the full page with menus and code blocks is the safest read" (haiku); "\"Read the whole page, nothing left out\" — whole-page re-reads in the browser and includes everything" (inkling); "User wants entire page … use full=true" (laguna).
- A guess that the page is drawn by scripts: "the comments may load in the page's script, so the browser re-read (`--full`) is needed to get every comment" (haiku).
- `whole_page` over MCP reads as the ordinary read of a page: laguna put it on 37 of 96 first reads, whole prompts at a time ("Documentation page, needs whole page for setup info").
- `full` is confused with `download` in right cases: "Need full page to see pricing table" -> `download=true` (laguna, MCP).

## What else in the two descriptions is misread (right cases, over all names)
- `page.md` is searched again although the request said it lacks the thing (the commonest miss): "the tabs' commands are likely hidden in page.md" (haiku).
- `--screenshots` is taken for "the user sees it": "a screenshot shows what the text extraction missed" (haiku); haiku MCP also dropped `allow_external` there, calling a public price page "possibly private".
- Links of a footer (page.md is right): the flag was asked too in 1, 3, 5 of 40 (`alternate`, `full`, `whole-page`).

## For a name to work
The description must open with "only for a second read" and say that a request for the full text is a plain read: tried on `--full` (words in `rule.md`), it brought (a) to 0.3 but cost (b) (haiku CLI 100 -> 71, most to `--screenshots`; laguna to 17). Untested guess: "a page that needs the browser gets it by itself" reads as "the flag adds nothing for scripts"; a version without that clause would need its own run. `alternate` was asked for on no first read, so on these numbers the name stays unless the developer weighs Claude alone.

## Doubtful, and beyond the brief
- Deviation: Claude's models ran headless (`tools/agents/sandbox.py`), not as `reader` agents: 320 asks would not fit a worker's context.
- (b) rests on 6 requests over 3 made-up pages; answers in one prompt (6-8) are not independent: by resampled prompts (a) is 0.7–4.2 for `--full`, 3.3–9.3 for `--whole-page`. `--full` misses the (a) bound by 0.2 points only; it fails by (b) anyway.
- No review by a second agent; I read every first read that asked for a flag in the first run, and the misses by sample.

Files: `rule.md`, `requests.json`, `build.py`, `run.py`, `score.py` (from the raw answers it makes the table that the figures here come from; those are not kept).
