# Pictures, icons and embedded videos

Each is measured first. The pages are rows of `docs/sites.md`.

- **One marker for a picture a list repeats**, its count said (PyPI's requests page has 162 identical lines), and a
  header that says when an answer added pictures (`+2 pictures`; PMC's page whose count changed between calls was
  taken for a changed page).
- **Lazy pictures that share one `data:` placeholder** all take the first one's alt (ESPN's F1 standings: every flag
  "Italy"): each keeps its own alt, or its `data-src`, and a `data:` picture is worded as inline.
- **The words of a page's icons and drawings in the text**: an `aria-hidden` icon's SVG `<title>` (IEA's "Chevron down
  16", seven times in the outline), an icon font's ligature (Academia Lab's `keyboard_arrow_down`), inline SVG's
  metadata (fd.nl's "image/svg+xml").
- **A video a page embeds** named by a marker, `[video · YouTube · <id> · <title>]`: maangchi.com's recipe video is in
  no line of its text. A raw `<iframe>` left in a text (emol.com) goes with it.
- **A picture with an empty alt and `aria-hidden`** makes a block a figure, which the block rule puts back first
  (arXiv's notice with its icon; `blockrule.kind()`); a skip link before `<header>` is not taken for chrome (arXiv's
  abstract pages).
- **A picture drawn by `<object>`**, an SVG figure, gets no marker: arXiv 2307.03172's 23 figures give one picture.
