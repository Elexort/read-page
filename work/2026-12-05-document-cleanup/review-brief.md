# Brief: check one part of the references cleanup

Given by the lead on 2026-12-05 to three reviewers, a part each. Read it whole; the prompt names your part and its
files.

## What was done, and why it is checked

read-page is a skill for AI agents: one command reads a URL or a document. Its folder `references/` ships with the
skill, and an agent that uses the skill opens one of those files when it needs a detail: what a field, a marker, a
status or a flag means, a limit, what to do when something happens. Many of those agents are weak models, and they
act on what the file says, to the letter.

Until today the files also held the project's knowledge of how the skill is built, with the measurements behind it
and the story of each fix. An agent, a part each, rewrote them: what a user of the skill needs stayed in
`references/`, how the skill is built moved to new files in `docs/`, history went. `references-brief.md` beside this
file is what those agents were asked to do; read it first.

A rewrite of this size can lose a fact, weaken it, or change its meaning in passing, and the one who wrote it is the
last to see that. You are the second pair of eyes. A wrong or missing line in `references/` becomes a wrong act of
every agent that reads it, so that is where your care goes first.

## What you are given

- The old files, as they stood before the rewrite: a folder the prompt names.
- The new files, in the repository: your part's files in `references/` and in `docs/`.
- The part's ledger, `ledger-<part>.md` beside this file: for each stretch of an old file, where its text went.
- The part's `proposed-lines-<part>.md`: lines its writer proposes for other documents, and its questions.
- The code, in `scripts/`, for checking a claim: `scripts/readpage.py` is very large, so search it, do not read it
  whole.

## What to check

1. **Nothing a user needs was lost or changed.** Go through each old file from its first line to its last. For
   every statement that an agent using the skill would act on, find where the new `references/` file says it. Report
   each one that is gone, each one that now says less or more than it did, and each one whose meaning moved. A
   number must be the same number. Text that the ledger marks as moved to `docs/`, as history, or as said in
   another file is not a loss, unless you judge that a user of the skill needs it: then say so and say why.
2. **The new reference files hold only what their reader needs.** Report what is still history (what the skill
   used to do, what a version changed), the story of a measurement (its date, what was tried first), an issue
   number or a name that means nothing outside the project, and any sentence that can be read two ways or that a
   weak model could take for an instruction it was not meant to follow. Report any two statements that contradict
   each other, in one file or between a reference file and `SKILL.md`.
3. **What was mended is right.** Where the ledger says a claim did not hold and was changed by the code, check the
   new claim at the code, and say what the code shows.
4. **The move to `docs/` kept the facts.** Take every fifth row of the ledger that is marked as moved to `docs/`
   and find the passage there: its numbers the same, its meaning the same, the names of functions and constants
   kept. If more than one in ten of those fails, say so first: the whole move then needs a second pass.
5. **Links.** A relative link or an anchor in your part's new files that leads nowhere.

Beyond these, report anything that looks wrong to you, even where no point above covers it.

Style is not yours to judge: wording, order and length are the writer's, unless they make a statement unclear or
wrong.

## What is not yours

Change no file but your own result. Do not run the test suites. Where you cannot tell whether a user of the skill
needs a passage, do not decide: list it as a question for the lead.

## The result

Write it to the file the prompt names, in English, and end your turn with a short account of it. In the file:

- first, in one line, your judgement of the part: sound; sound once the listed items are mended; or to be done
  again, and why;
- then what you found, the gravest first. For each: the old file and its line, the new file and its place, what
  the old one said, what the new one says, and why it matters;
- then your questions for the lead;
- then what you checked and found right, in counts (statements traced, mended claims checked at the code, ledger
  rows sampled), so that the lead knows how far the check reached, and what you could not check.

A finding you are not sure of is still worth its line: say how sure you are.
