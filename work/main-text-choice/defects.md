# Where `content.md` is not the article

Each is measured on the saved pages before it is adopted. The pages are rows of `docs/sites.md`, with what a read must
give. How an engine is picked: `extract()` and `text_score()` in `readpage.py`, `docs/extraction.md`.

- **The extractor's pick lets a text full of other things outweigh the article**: `main` with the site's menus over
  defuddle's article (Cumhuriyet's "Bir bardak suyun hatırına Bartın", a saved page, not in the registry), `main` with
  275 lines of contents over trafilatura's section (Britannica's Bourbon reforms), trafilatura's feed of other stories
  over a short article (Il Fatto Quotidiano). Find why, and whether a rule costs another page: what the measured rule
  of `pick-rule-and-small-fixes` leaves of these three.
- **A desktop's copy of a responsive pair** given back inside an article alone. Taking `hidden` out wherever a desktop
  width shows the element was measured and not adopted: 98 of 2 158 pages changed, two texts for the worse. What is
  done today: `tabs.variants_shown()` and `tabs.hidden_on_desktop()`.
- **A text whose blocks are all menu**, on a page its scripts draw, reads `ok`: premierleague.com's table gave its h1
  and 62 lines of menu. Such a text is weak, the browser's turn, or `maybe a fragment` with `--alternate` advised.
- **The text of Bloomberg Law's article on the AI Act** has each link of a sentence on a line of its own (`defuddle
  (browser)`): the cause by hand first.
- **The block rule puts back readers' comments after an article's end**, as if they were the article's (dev.to).
  Blocks past the text's last block under a comments heading or region stay out, as a paywalled page's do.
- **A shop's product data as the text's last line**: `https://stans.com/pages/how-much-sealant` ends with 508 bytes of
  JSON, the inside of a `<textarea class="hide" aria-hidden="true" data-variant-json>`; the block rule put back two
  blocks there (673 bytes). None of 1 592 saved pages has a `<textarea>` that opens with JSON, so a rule for it needs
  more shops first.

Seen beside them, to be weighed with the first: `text_score()` counts words by spaces, so between two extractions of a
Chinese page the number of headings decides (`check-hypotheses`, 1), and it counts a `#` line inside code as a heading
(`converter-structure`).
