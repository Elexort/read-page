# Brief: `page-text`, the text of a web page made in one way of our own (0.7.0)

You are in charge of the whole work: worktree `.claude/worktrees/page-text`, branch `page-text`. It is the largest change of
the engine so far, some days of work in several sittings: keep `state.md` beside this file, so that you or another can go
on from it at any moment.

## What for

The developer, 2026-12-29: first not worse than the best other tool before independent judges, then better, in what is
really better and not merely different. Shown the variants side by side, they approved this way on 2026-12-31. The
parameters and the bar are in `ROADMAP.md`, `page-text`: whom blind judges choose; pages that lost something of weight; pages
buried in menus; pages where it is unclear what belongs to what. **No rule without the parameter it moves, its value before
and after; one that does not move it goes out again.**

**What is missing is worse than what is extra** (the developer, 2026-12-31, on the pages where our borders had cut off a piece of
the article itself): that is a serious fault, and the borders are to be thought over for it. Where a choice cannot be avoided,
the extra stays; it is still a fault, a slightly smaller one. The aim is all of the useful text first, and nothing beside it.
- Measured by the stand's `scripts/weigh.py`: F(2), in which a lost word costs two extra ones, and the shares of pages that lose
  over 20 and over 5 % of the key. On `dev`, the module alone: the trial 87.74, 3.7 and 8.9 %; Firecrawl Local 84.80, 2.1 and
  5.9 %; the trial with no borders 86.18, 2.2 and 6.2 %; 0.5.5 84.69, 6.7 and 18.5 %. **Aim: at most 2.5 and 7 %, and F(2) no lower than
  the trial's.** If they cannot be had together, bring three or four points of the trade, and the lead decides.
- On the 60 pages of the last comparison judges found something of weight missing on 3 of the trial's, 5 of Firecrawl's and 14 of
  0.5.5's. On new pages the built code is to have fewer than Firecrawl.

## What there is

`L` is `~/read-page-dev/read-page/local/firecrawl-research` (git-ignored, in the base checkout alone).
- `L/better/report.md`: the trial of this way outside the project: what each rule gave and cost, what gets worse, For the
  real work. Its code: `L/better/kept/pagetext_final.py`, `readpage.diff`; the reviewers' words: `review.md`, `review2.md`.
- `L/structure/report.md`: threads, hidden text and complex tables: twelve causes of loss with the smallest mend of each.
- `L/no-setup/report.md`: the same way on the standard library alone, over a tree of our own (`kept/minitree.py`, 385
  lines; `kept/borders.py`); `sh L/no-setup/kept/make.sh EMPTY_FOLDER` makes a copy of the skill that works so.
- `L/their-ways/report.md`: the 36 pages where the other tool's text was chosen over ours, each traced to its cause, and what is
  taken from that (below). Its code is under the AGPL: you work from this report and open neither that code nor `L/inside/`,
  which names what stands in it.
- The stand: `~/read-page-dev/corpus/page-text/` (README first): practice sets, held-out sets, scores, judges.
  **A held-out set is read once, by a frozen version, on the lead's word**; `held-out-looks.tsv` records it.
- `docs/extraction.md`: how the text is made today. `docs/tests.md`: old code against new on the saved pages.

## Decided

1. **The text is made from the page's own HTML by one renderer; what stands inside the borders stays.** No pick among several
   texts, no putting back of dropped blocks. **To cut needs proof, to keep does not**: a block leaves because it is known for what
   it is (a menu, a footer, a contents list, cards of other pages, a form to sign up, what the page cannot show), never because
   it stands outside the core or because an extractor did not take it. A hint from an extractor may only add. Each block that
   was left out can be listed with its reason, so that a loss is found by looking.
2. **One way for everyone, with `--setup` and without**: over a tree of our own on the standard library. The extractors that
   a machine has stay as hints for the borders; without one the borders are found by the words outside links. Whether the
   extractors may leave altogether (1.3 s a read against 3.9 at the same F1, but own content lost on 24 pages against 10) is
   decided on your built code by the lead's blind measurement: keep the place where they are asked so narrow that it can go.
3. **One tree for all HTML of the skill**: pages, the EPUB reader, `tabs._tree`, `mdtable.py`. It becomes a mechanism of
   `ARCHITECTURE.md`.
4. **`page.md` is made by the same renderer without borders**, if it serves no worse; html2text leaves then.
5. **A discussion is written by `scripts/threads.py`**, of any site whose page tells its messages apart: who, when, to whom.
   Comments under an article stand at its end; answers and comments that belong to a post stay with it. No ways of single
   sites (`particular-sites` is put off).
6. **What the page hides is shown and marked**, everywhere in one way; hidden columns of a table and dialogs that the page
   cannot show stay out.
7. **An author or a date that only the metadata has is told in one line that says so.** It is not the page's own line, so it is
   named in `SKILL.md` and in the MCP server's words, and guarded against imitation.
8. A raised figure through `docreaders.up()` and `raised()`; the rule for `^` in `siteapi._flat()` goes then.
9. `choose()` of the trial is not taken over as it is: the borders are designed anew, few thresholds, each with its figure.
10. **The borders stay**, on the terms of 1. The other tool has none: it deletes what it knows by name and keeps the rest. Put
    into the trial, its way costs 2.28 points of F1 and buries pages in menus; the learned filter it is trying takes out
    references, captions and authors on the developer's kind of pages.

## Small rules taken from the pages where the other tool was better

Tried on the practice pages together: F1 +0.10 (+0.04..+0.16), 71 pages better and 25 worse, 8 of the 26 open pages mended;
the lead ran them again and got the same. In a design of your own they may come out as one or two rules, or be needless:
what counts is that the pages named in `L/their-ways/report.md`, part 1, are read right. The variants: `kept/pagetext-tried.py` there.
1. The h1 that agrees with the page's title is the title, though another h1 stands nearer; the date beside it comes along, not
   all that stands between.
2. A link to a place of the page itself counts as a link everywhere, so a contents list is known for what it is and goes, in a
   `nav`, an `aside` or a list. One made without such links is known by its heading and by its lines repeating the headings.
3. A footer inside `<main>` is the site's when half of it is links or it bears a copyright; never inside an `<article>`. A menu in
   an `<aside>` between the title and the text goes.
4. Nothing is cut in its middle: a table goes to its end. A form that holds a third of the page's words is the page. What the
   extractor took is not dropped for one word: "popular" counts in a heading of its own alone.
5. A value inside a button is text where a label or a heading stands right before it.
6. Comments stay under the post they are of; they are gathered at the end only when they follow the whole article.
7. The rule that parts a signature from a post stays. A picture that was not downloaded is told without a signed address of
   hundreds of characters. A listing drawn as a table of line numbers is one block of code with its indentation.

Tried and not taken: widening to the end of the section or to siblings of one look (F1 falls); every button's words; no `<aside>` at
all (a book's side notes and a manual's warnings go); a safety net that starts again without borders.

A page that is mostly cards (a catalogue, a listing) loses most today: 26 of the 35 pages of `dev` on which the trial lost over a
fifth and Firecrawl did not. There the cards are the text; without borders 13 such pages get better and 60 dirtier. Look at which
cards come in, then ask blind judges on some thirty such pages.

## Pages that the released version reads wrong, for which this is made

Found by the comparison of 2026-12-28; each is to be read right, or named in the report with the reason. More of them, on pages
that may not be named here: `L/faults-found.md`.
- **Who said it**: names of those who comment lost, or put to another's words: schneier.com, blogs on blogspot, comments of
  GitHub's issues and gists, `quotes.toscrape.com/js`; the owners' names in GitHub's trending list; WCXB's page 884, a quotation
  under a wrong name.
- **Title, author, date**: missing in the text on 28 of 40 pages of real research, though `manifest.json` has them. A site's data
  may be wrong: WCXB's pages 550, 413, 5665 and 5583 have a date there that the page does not show.
- **A site's own Markdown that is no text**: `pytorch.org/get-started/locally/` answers with its editor's code in base64, and the
  read says `ok`. What a server gives as Markdown is held against the page before it is taken.
- **Lost without a word**: 8 % of RFC 9110's lines; an article's standfirst; "See also"; the player of a video in the middle of a
  page (`deno.com/blog/v2.0`, `godotengine.org/article/godot-4-0-sets-sail`).
- arXiv's HTML: the references become footnotes and mix with the real ones.
- **Found by the stress round of 0.6.0** (2026-12-31):
  - short labels of sections lost, so that lists run together: Apple's specifications of the iPod touch
    (`web.archive.org/web/20220605204008id_/https://www.apple.com/ipod-touch/specs/`): "FaceTime HD Camera", "Capacity and Price"; "Table 2"
    and "Figure 3" of NEJM's article, so that a table under a wrong caption shows no sign of it;
  - `support.apple.com/ipod-touch`: four cards of a few words and a link each ("Tech Specs", "User Guide") gone, their like kept;
  - the headline in neither the text nor the header, for its words stand scattered over the first lines: Nikkei Asia, both essays of
    `waitbutwhy.com` on procrastination;
  - a space inside a word at its italics: "won 't", "glimp_ se" (`stackoverflow.com/questions/1732348`; html2text's doing, in a site
    API's post too);
  - teasers and widgets taken for text: Nikkei's "Read Next", TED's other talks, a chat's labels on `city.shinjuku.lg.jp`, 110 of 149 lines
    of a Japan Times article: a paywalled page then has no word of it in the answer's first line.

## First a plan, then the building

Read the reports, the trial's code and ours, then send me a plan of one or two pages and stop: the modules and what each is
responsible for; what of today's code leaves (`blockrule.py`, `sitechrome.py`, `noscript_notes()`, parts of `readpage.py` and
`engines.py`); how the borders are found; the order of the steps, each with the parameter it moves; what a page that
the new way fails on or is late with gets; what `engine` in the answer says (`README.md` promises that an answer names the
engine that gave the text); what you need decided. Then in this order: the tree and the renderer; the borders; the title,
date and author; comments and threads; hidden text and tables; the rest one by one.

**The plan is accepted** (`plan.md`, 2026-12-31), with these answers: `engine` says `html`, and `html (whole page)` where no borders were
found; loss first, as above; no old way is kept as a fallback; three new files in `scripts/`, two old ones go; statuses come right
after the borders. **Stop after step 4** (borders and statuses) with a short report and a frozen commit: the borders are the heart of
the work, and the lead looks at them before the rest is built on them.

## Easy to go wrong

- **Pages that got worse in the trial**, each to be read right or named in the report: Uber's article (its h1 is "Introduction":
  no title, date, author); Hugging Face's label values that are buttons; a table inside `<template>` (NYT); a price page
  whose explanations show on hover (Notion); the feed of a Bluesky profile; footers after the last paragraph; hackaday's
  current date on top; language lists of wikis, menus of aawsat, offers of hn.cz.
- **Statuses lean on the text's length**: a shorter text falls under the limits of a wall and of a sign-in. MDN's article on
  429 became `blocked`, 18 pages `login_required` without the setup, two "not found" pages `ok`. `docs/statuses.md`.
- **Made-up and huge pages**: the trial's search for things said twice took 45-87 s on 20,000 equal blocks; nested quotes
  made 8 MB of `>`. Every step is linear, has a bound and keeps to `budget.cap()`. No pattern with `.*?` over a page.
- What a page hides may be written for the agent that reads it: `ROADMAP.md`, `injection-marking`.
- 4 of 2,730 saved pages count comments that the text does not hold: the answer says so.
- Two pages of the trial's end held entries that only the page's scripts draw (one of them the "cut" project page of Craft). That
  is not yours: `ROADMAP.md`, `dropped-content`.
- Definition lists of Python's and Rust's documentation: the names of functions stand above their texts.
- `tests/blocks.py` is mostly about the code that leaves: rewrite it with it, do not keep checks of what is gone.

## Constraints

Python 3.8, the standard library alone must do. CPU: a read of an ordinary page costs no more than today. No new library. The
answers' other lines, the markers and `content.md`'s promise that no line moves stay as they are. Addresses and texts of
the developer's own reading stay out of git. `dev` moves beside you (0.6.0 goes out from it): merge it often.
Readers' keys unset in whatever you start; no paid credit.
**While 0.6.0 is being checked on this machine** its suites measure seconds on the fast cores. Until the lead says that it is out,
whole sets run on the four slow cores alone (affinity mask F0000) at idle priority, no more than four processes; when the lead
says that a full pass runs, nothing runs.

## How it is checked, and the report

Each step: the practice sets, the saved pages old against new (`tools/measure.py`, `tests/corpus_offline.py`), its own cases in a
suite. At the end: all suites, lint, a review of the borders and one of the whole by separate agents on your model. Then you
report with a frozen commit, and the lead holds the bar: 60 pages that nobody has read, two blind judges, WCXB's held-out half,
the held-out half of threads, hidden text and tables; and with it the question of the extractors. Go through the roadmap's items
that this overlaps (`ROADMAP.md`, `page-text`, last line; `table-form`, `hidden-text`, `arxiv-html-pass`) and say of each
whether it is settled, wholly or in part. `report.md` here, under 150 lines.
