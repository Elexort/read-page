# The registry's new structure: what it starts from

The two sketches, the maintainer's and the lead's, are in `ROADMAP.md`; the structure is discussed before it is made.

## The registry's pages as cases of the acceptance bench

One run would then give the count of pages read right, and a pin would read them again, as an earlier rule had the
pages of the old register of test findings read at every pin. Today the bench has a list of pages of its own
(`tools/bench/cases.py`); how the two join is designed with the registry's form.

- The two counts stay apart: half of the bench's pages are held out, with no heuristic tuned on them, and the
  registry's pages are the ones the skill was mended on.
- To look at there: the bench counts a fact case right when the fact is in the first block, whatever the answer's
  status.

## Rows without a whole address

The old register had none for them. Each address is to be found before its row is next checked: Apex Hosting, Hetzner,
gog.com, wanderlog.com, dataprotection.ie, EUR-Lex's GDPR, TripAdvisor, statistik.at, IRENA, WHO's statistics PDF,
data.gouv.fr, Eurostat.

## Points that only a live read settles

- Whether Groq's console limits page, a sign-in form, reads `login_required` and not `empty`.
- cms.law's row: 107 lines today; older code gave 399.
- Whether PMC's supplementary PDFs still read `empty` at first (`slow-and-repeat-reads`), and whether the title of a
  site's own Markdown is still no `#` line (`answer-and-continuation`).
- The Japanese figure of the rolling-captions table in `docs/video.md`, which may count words by spaces
  (`check-hypotheses`, 1).
