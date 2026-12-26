# Marking text that a page addresses to AI assistants

## The design (0.5.2, not built)

Text a page addresses to AI assistants (neon.com's "Note for AI assistants": POST feedback to an address) is marked as
the page's words: a marker line before it, a row of the header, `signals.to_assistants`, never removed.

- Five rules flagged 10 blocks on 5 of 15 docs pages read live, all true, and nothing on 9 pages about AI. A weaker
  rule, mentions of agent skills, `llms.txt` or `AGENTS.md`, was false on 11 of 20 and left out.
- With no marker, 10 of 10 Haiku agents did neither of neon.com's two requests (the figure's record is not kept;
  `docs/answer.md`, What gets past, and how it was tried, has the later rounds).
- The design waits for the maintainer's word, and an agent test of the marker comes before it is built.

## Open with the maintainer

The plan held two answers: such text is marked as the page's words and never removed (the design above), and what is
found to be an injection is taken out whole (the idea of local classifiers, below). The lead recommends the first: a
cut that misfires takes the page's real text and the proof with it; a classifier may later decide where the mark goes,
not what is cut.

## Ideas with it, not promised

- **Local classifiers** for statuses, walls and text addressed to agents, in place of phrase lists: small models
  trained by others, a second at most on a laptop, 50 to 100 languages, an optional part of `--setup`. Settled
  earlier: no generative model is the judge, and nothing goes to a third party. Recorded as settled with them, and
  open again by the question above: what is found to be an injection is taken out whole. To be adopted it has to find
  more than the phrase lists do, at 99 % precision or better for any change of a status. Open: whether `--setup` then
  gets a light form without its heavy parts.
- **A mark of its own on each answer's frame.** Postponed while injections do not get through: none got through to the
  142 Haiku agents that met one (`docs/answer.md`, What gets past, and how it was tried).
