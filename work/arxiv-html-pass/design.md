# One pass for arXiv's HTML papers

LaTeXML makes them all. The papers are the arXiv rows of `docs/sites.md`, each with what a read must give; the blind
test that raised it is in the maintainer's `local/blind-test-2026-12-03.zip`, to be read when the item is taken up.
Measured on the saved pages before it is adopted.

**The pass, before the extractors**:
- Each `<math>` becomes `$alttext$`, so a paragraph no longer comes twice in two writings.
- A listing, line `<div>`s with no `<pre>`, becomes a code block from its own `data:` link.
- The block rule's test of a kept paragraph sets citation marks aside.

**With it, later**: a note taken out of the title (2611.09802: `…Coding AgentsThanks`), and `span.ltx_p` read as a
paragraph.

**Open with the maintainer**: the rules for a listing, a note and `span.ltx_p` know one generator's class names; a
thing made for one site or generator needs their word first. The lead recommends yes for arXiv, much read in research
tasks, in a module of its own and measured.

**Seen on the same papers, and named by no other item**:
- Speaker labels at the end of the turn before: "User:" has to start its own line (2410.15553v2).
- The correspondence note lost (2410.15553v2, whose `<sup>†</sup>` stays; 2507.11882, "Correspondence to …").
- The text boxes of figures written as glued runs (three papers of the blind test; 2611.09802 is one row that shows
  it). A proposal only.

What is left after the pass (references, contents, tables in figures, dropped headings) is `arxiv-structure`; a figure
drawn by `<object>` is `pictures-and-embeds`.
