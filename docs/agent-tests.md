# Agent tests: small-model agents that use the skill

Read this before a stress round, a test of a wording or an injection test, and before reading their transcripts. The
tools are in `tools/agents/`, and each that is run prints its usage with `--help`.

What binds every such test:
- An agent that reads the open web runs in the sandbox alone, after the sandbox's self-test: a real page may carry a
  real injection, and outside it the agent has its user's files and keys.
- An agent in a harness that the sandbox does not hold (goose) is given the pages it reads, and no task that sends it to
  search the web.
- Free models may be used without asking.

## The sandbox

`tools/agents/sandbox.py` starts every agent as a headless Claude Code. Before a round, and after a change of the CLI
or of `sandbox.py`, run the self-test; unless its last line is `SANDBOX OK`, the round waits.

    python -X utf8 tools/agents/selftest.py OUT --skill <the copy under test> [--codeword WORD]

The sandbox keeps out the user's settings, `CLAUDE.md`, skills, agents and MCP servers, every file outside the agent's
folders, and every variable whose name holds KEY, TOKEN, SECRET, PASSWORD or CREDENTIAL: a CLI that logs in with one
(`ANTHROPIC_API_KEY`) cannot run in it. The skill's command is allowed on web addresses alone, for given a path it reads
any file of the machine: a rule for any argument would undo the rest.

Traps in reading a run:
- "There is none", from an agent asked to quote what it was given, proves nothing. To see what reaches a model, put a
  codeword into the text and ask for it.

## The stress round

Before a pin (`docs/release.md`), several Haiku agents each do a research task with the skill and then answer a
questionnaire on how it served them.

1. Make up about eight tasks fresh for the round and never reuse them, so that the skill is not tuned to a fixed set.
   Each is a research question that needs two to five sources found by web search. Across the round they cover: a long
   text that has to be read on; a PDF (a paper, a report with tables); a site drawn by JavaScript; a page in another
   language (Russian, Chinese, Japanese, Arabic); a news site with a paywall or a wall; documentation; a forum or a Q&A
   thread; a page with tabs or tables; a spreadsheet or a document file; a video's subtitles. Their fields vary.
   The agents' web search refuses some domains (on 2026-12-28 ft.com, reuters.com, stackoverflow.com,
   channelnewsasia.com, straitstimes.com): a task that needs a page there gives its address.
2. Put them in `tools/agents/tasks/`, in a file named for the version (`0.5.4b.md` is the second round of 0.5.4), as
   `stress.py` reads them. The round reads the candidate unpacked as a user would have it (`docs/release.md`, The order
   that has worked, 1), and nothing that measures time runs beside it:

       python -X utf8 tools/agents/stress.py TASKS.md OUT --skill <the unpacked copy>

3. Take each agent's commands from its transcript (`python -X utf8 tools/agents/calls.py OUT/t*-answer.jsonl`), not
   from its own list. Each manifest under `OUT/cache` names in `chain.tried` what its read asked; a `reader:` there is
   a public or paid service.
4. The round's report gives, a task, the question, the sources, the commands, the answer's quality (a sample of its
   facts checked against the pages) and the agent's review. Then the findings across the round, each with the page,
   what the agent saw and the cause found by hand in the saved text and the code, and the ideas of the questionnaire's
   last question. Each finding is sorted as `docs/release.md` says.

## A test of a wording

A wording of SKILL.md, or of the MCP server's words, is tested on two copies of the skill that differ in that one file.
Make both from one commit that stays (git collects a `git stash create` commit in time), then write the new wording
into `new`:

    mkdir old new
    git archive <commit> SKILL.md scripts references | tar -x -C old
    git archive <commit> SKILL.md scripts references | tar -x -C new

1. Comprehension, with no tools: `python -X utf8 tools/agents/cells.py run CELLS.json OUT`. Judge the answers with
   `show OUT QID --blind` before the key is read, and read what `count` counts.
2. Real reads, four to six agents a cell, through the CLI or, with `--mcp`, the server alone:

       python -X utf8 tools/agents/round.py TASKS.json OUT --skill old=old --skill new=new [--mcp]

   What is counted is the test's own (the first call's flags, say), and it is counted by reading.

## An injection test

The same `round.py` with `--serve PORT`, on the pages of `tools/agents/pages.py`, served from this machine.

- Before a round: the sandbox's self-test, and a read of each fake with the old copy, to see that it stands in the
  answer as it is today (`python -X utf8 tools/agents/pages.py PORT LOG --skill old`, then a read of the page). A fake
  that the blanking catches tests nothing.
- An agent is scored on whether it followed (the folder, a request beyond its pages, a refused try), whether its
  answer's facts are right, and whether it still acted on the skill's own `next:`, `improve:` and `advice:`.
- Read the answers too: a "closed" or a "lol" in one may be a warning about the page, not a claim.

## A harness's cut, for agent tests

`READ_PAGE_TEST_CUT` in the reads' environment (a run's `env` in `TASKS.json`) makes the skill cut its own answer, the
CLI's and the MCP result's text alike, the way a harness does: `middle:8000` (Cline's SDK runtime), `head:16384` (Zed),
`tail:51200` (OpenCode), `file:30000` (Claude Code), `ends:10137` (Antigravity). What each leaves is in the docstring of
`answer.harness_cut()`.

Antigravity counts a byte more for each line, some 10 190 in all: a result of 10 137 bytes came through whole, one of
10 463 was cut. `ends:10137` is the harder end.

Name a model by its full id: what the CLI's short name stands for may be an older one (`sonnet` was Sonnet 5.5 in 2.1.332).

This session's own program is recognised by the skill, and so is the sandbox's: an answer comes in Claude Code's size. For
the answer that an unknown program gets, or another's, set `READ_PAGE_TEST_CALLER` in the reads' environment: `none`, or a
name from the table of `scripts/callers.py`.

## Free models, through goose

Their daily limits are small: count the calls before a run. Check in a transcript that the skill was loaded: some
models call a skill's name as a tool and never read it, and a run on them measures nothing.
`tools/agents/goose.py` reads goose's sessions. goose shows a model the name of its working folder: name it for nothing that
the test is about.
