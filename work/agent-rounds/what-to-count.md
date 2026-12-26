# The next rounds of agent tests: what to count and to watch

How a round is run: `docs/agent-tests.md`. The next one is the first under the mended sandbox (`--restricted`, the
skill's command on web addresses alone). The sandbox's self-test comes first, and a refusal that the earlier rounds
did not meet is the sandbox's, not the skill's.

## What agents do with an answer

Counted from the transcripts of agent rounds: calls with `--file page.md` and with `--download`, pictures opened by
where they stand, calls of `--alternate`. It decides:
- whether printing `page.md` goes on downloading its pictures;
- whether the header's "outside the text" line earns its place;
- whether `--alternate` stays in SKILL.md: on 72 pages read `ok` it gained on 4 beyond what is automatic and lost on
  3, and it leaves SKILL.md if no agent in 30 sessions calls it where it helps.

## Many pages handed to a subagent

A line in SKILL.md on handing the reading of many pages to a subagent: an A/B on a small model first, and no growth of
the file.

## Idea: other families of models

A round of research tasks by other families of models, on free models: the stress rounds and the injection rounds so
far ran on one, and what SKILL.md and the MCP server's words keep for weaker models is untested.

## To watch in the first round

The changes of 0.5.4 whose cost has not yet been seen in agents' hands:
- The room kept for the pointer under a text: 77 of 568 long texts got a shorter first answer. If agents start to read
  more blocks, look here first.
- yt-dlp is asked to print a video's info to a file, with a second call for a yt-dlp that does not know the option.
- The tab rule finds what it changed by stretches of 4 KB.

And whether an agent that opens a file of `references/` finds what it came for, now that the files hold less than half
of what they held.
