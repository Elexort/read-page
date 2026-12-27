# What else bears on the wording of a cut answer

Beside `wording-plan.md`, which has the plan and the first counts. The evidence of the blind test (its report, the
session's transcript and the pages) is in the maintainer's `local/blind-test-2026-12-03.zip`: read the harness's cut
and the steps of the session that show it before starting. The same archive holds the evidence of `arxiv-html-pass`
and of the cut alt in `lost-links-and-figures`; it may be deleted after the last of the three.

## The blind test

An agent in Antigravity did a research task with the skill and did not know that the skill was under test.

- It asked `--chars 20000` on 57 of 58 reads: it took SKILL.md's "to your tool's output limit if you know it, else to
  about 20 000" for the size of every first read. 40 answers lost their middle, 39 % of the printed bytes. It never
  ran the command under `next:`; it read `content.md` with its own file tool. Of 8 claims of its report that were
  checked 7 hold, and the one that fails rests on lines it did not see.
- The harness shows the first and the last 4 947 bytes and counts its own header of about 123 bytes; an answer of the
  default size passed whole, 34 bytes under (`docs/agent-tests.md`, A harness's cut, for agent tests).

## The method

A model (which: below) under that harness's cut (`READ_PAGE_TEST_CUT=ends:10137`) and under Cline's (`middle:8000`),
the same task before and after; count what reaches the model and the calls it takes. SKILL.md must not grow for it.

## Measurements to weigh

- On "else to about 20 000": the calls a question took on a bench of 34 pages, a question each (the answer's size then
  9.5 KB): 1.38 with the header, the text and the outline at 9.5 KB, 2.94 without the outline; at 24 KB, 1.35 and 1.94;
  2.29 when the answer was the manifest alone. A block of "about half" after a cut at 8 000: a small model took 11 to
  20 calls, the last-size-that-came-whole rule 10 or 11 (the rule: `docs/answer.md`, The size of an answer).
  On 2026-11-27, Haiku told to read on at 20 000 and to try 28 000 once under a cut at 24 000 characters: 6 runs
  of 6 read a page of 1 786 lines whole, 5 of them going on at 20 000 after the cut and the sixth after filling the gap
  at 7 900.
- On the reading of `content.md`: asked for a fact near a long text's end, 9 of 10 agents of a small model opened the
  file with their own tool at the outline's line, and none ran the command under `next:`.

## What the maintainer said

- Confirmed on 2026-12-05: no new rule is wanted. By the rule as it stands the agent could raise the size once and, on
  seeing the cut, had to go back to the default: SKILL.md explains this badly, and its wording is to be mended,
  measured on agents. An agent that reads `content.md` with its own tool makes its own choice, and that is no defect.
- Decided on 2026-12-05: the answer calls a middle gap with `EOF` under it a cut. How the line above the text is
  written, so that a middle that was cut out is seen, is settled by the measurement: the lead brings the wording to
  the maintainer with its results.
- Answered on 2026-12-26: on which model a wording is measured is decided case by case, with no rule. The lead's
  proposal for this one, not the maintainer's word: the fault does not show on Haiku, which keeps the default under
  the old wording too; it shows on Sonnet, so the main measurement is on Sonnet, and Haiku is asked only that nothing
  gets worse.

## Proposed by the analysis, not decided

- "else to about 20 000" leaves SKILL.md.
- Whether SKILL.md's text names the saved file as a way on.
