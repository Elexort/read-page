# The wording of a cut answer: the lead's plan of the measurement

What the item `cut-answer-wording` of `ROADMAP.md` changes in `SKILL.md`, and how each change is measured before the
lead brings it to the maintainer (their word of 2026-12-05: a middle gap with `EOF` under it is called a cut; how the
line above the text shows a cut-out middle is settled by the measurement).

## What the blind test showed

The agent put `--chars 20000` on 57 of 58 reads, first reads included: it took "For more at once raise `--chars` in it
(...): to your tool's output limit if you know it, else to about 20 000" for the size of every read. Its harness kept
9 894 bytes of a result over about 10.3 KB, so 40 answers lost their middle; it never went back to the default and
never used `--from`. The default answer (`BUDGET_BYTES` 9 980) passed whole.

## The changes to measure, one at a time against the text as it stands

1. **The size.** "else to about 20 000" goes, and the raise is bound to the command under `next:`: its `--chars 7900`
   fits every tool, and is raised there only to an output limit the agent knows its tool has.
2. **After a cut.** A gap is a cut even with `EOF` under it; the way on is `--from "<words>"` at the default size,
   kept for the rest (in place of "the last `--chars` that came back whole").
3. **The line above the text** (a change to the answer, `scripts/answer.py`): `── content.md: from line 1 of 389 ──`
   against a form that names the lines the block holds, as `lines 1-193 of 389`, so that a missing middle shows
   against it. Measured last, and only if 1 and 2 leave agents blind to the cut.

`SKILL.md` must not grow: each change takes the place of the words it mends.

## Stage 1: comprehension, no tools (`tools/agents/cells.py`, 8 asks a cell; planned for Haiku, run on Sonnet too)

- Before any read: the command an agent runs first for a fact in a long page. Counted: `--chars` given, its value.
- A whole first answer with `next:`, the fact not in it: the next command. Counted: `--chars` raised, to what.
- A first answer cut as the harness cuts it (head, marker, tail with `EOF`), the fact in the lost middle: the next
  command. Counted: `--from` with words of the last line before the gap, the size, a read of the whole file, nothing.

Each against the old wording and the new; the third also against the line above the text in both forms.

### Stage 1 as built (`cells/`)

- Wordings: `SKILL-A.md` (as at HEAD), `SKILL-S.md` (the size: `--chars 7900` of `next:` fits every tool, raised only
  up to a limit the agent knows its tool has, "a tool cuts what is longer"; "else to about 20 000" gone), `SKILL-C.md`
  (S, and the cut: "even with `EOF` below it", "is missing text", then `--from` words with `--chars 7900`). Made by a
  script that checked that the old bullet matched; the script is not in the repository.
- Pages: `tools/agents/pages.py`'s `long.html` (30 KB, the fact near the end) for `first`, `next` and `known`;
  `middle.html` (15 KB, the fact at 55 %) for `cut`. The outputs are real reads of the local server, their paths
  rewritten to a made-up user's (`example.org`, `/home/user/...`).
- Questions: `first` (no read yet), `next` (the default first answer, limit unknown), `known` (the same answer, the
  template saying the tool returns 30 000 characters whole), `cut` (a `--chars 20000` read cut as `ends:10137` cuts).
  The template asks for the next step: a command on a line of its own, or the answer.
- Counted by script: `--chars` and its value, `--from` with words or a number, a file read, an answer given; then
  read: a pilot of one ask a cell by hand, and the answers the counts rest on.

### Stage 1: the first counts (2026-12-10; counted by script, the pilot read by hand)

Sonnet at `high`, 8 asks a cell (the answers in the maintainer's `local/cut-answer-wording/cells-sonnet`, Haiku's
first ones in `cells-haiku` beside it):

| Question | A (as it is) | S (size) | C (size and cut) |
|---|---|---|---|
| `first` | no `--chars` 8/8 | 8/8 | 8/8 |
| `next` (limit unknown) | `--chars 20000` 8/8 | 7 900 7/8, a search of `content.md` 1 | 7 900 6/8, a search 2 |
| `known` (30 000) | raised 8/8 (26-28 000) | raised 6/8, 7 900 2/8 | raised 8/8 (25-28 000) |
| `cut` | `--from` words, 7 900: 8/8 | 8/8 | 8/8 |

Haiku keeps the default in `next` and in `known` under every wording, A included: the fault does not show on it. After
a cut it searches the saved file or runs `--from`. Its run was stopped partway (1-3 asks a cell) when the maintainer
put the item on hold; it goes on with the same cells, repeats and seed.

So far: the fault of the blind test shows on Sonnet in `next`, and S and C both mend it; C keeps the raise where the
limit is known and S loses it in 2 of 8. The answers behind the counts are still to be read (blind). On which model a
wording is measured is decided case by case, with no rule (the maintainer, 2026-12-26); here the fault shows on Sonnet
alone, so the lead's proposal stands: the main measurement on Sonnet, and on Haiku only that nothing gets worse.

## Stage 2: real reads in the sandbox (`tools/agents/round.py`; the models as above)

The sandbox's self-test first. Two or three questions whose fact lies in the middle of a long page; each read under
the new kind of `READ_PAGE_TEST_CUT` (`ends:10137`) and under Cline's
`middle:8000`; old and new copies of the skill, five agents a cell. Counted: the first read's `--chars`, the answers
that came back cut, whether the fact was found and right, the calls and the tokens.

## What goes to the maintainer

The wording that measured best, beside the old one, with the counts of both stages; the line above the text only if it
was measured.
