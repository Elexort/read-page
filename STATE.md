# State of the work

The working memory of whoever leads the work, who alone writes it: what is in progress, what is owed, what waits for the
developer. It is edited in place, in the same step as what it tells of; what another document holds is only named here. What
may not be said in public, and the runs and agents of the lead's machine, are in the git-ignored `local/state.md`, kept
by the same rules: read the two together.

## Where things stand

- **0.6.1 is out** (2027-01-01): `main` is c78b424, the tag `v0.6.1` on it, made from 15ceb5d of `dev`. No GitHub Release and no
  advisory: the developer's word. CI is green on all its 42 jobs at bafe525 of `dev`.
- `dev` goes on from it and is pushed as before. 0.7.0 is put together on a local branch that is not pushed before the version is pinned (`CLAUDE.md`, What is public): mends of `one-page-fetch`, `download-limits`, `browser-guard` and `slow-and-repeat-reads` go out with it.

## In progress: 0.7.0

**It is not hurried** (the developer, 2027-01-01): tested well before it goes out, and what is found on the way widens it beside what was planned. In it, each accepted by the lead by its report and its key places (paths are on the joint branch):

- **`page-text`** (`work/page-text/report.md`, `work/page-text/live-look/report.md`): a page's text is made by the skill's own code alone. Its own blind judges on 51 practice pages read live: ours better 29, Firecrawl Local 11, equal 11.
- **Pages that scripts draw** (`work/dropped-content/drawn-by-scripts/report.md`; the developer: taken): on 139 pages not seen before 10 read `ok` without a part of their own, now 7; a mean read 2.06 -> 2.28 s. The lead's additions: `--refresh` reads such a page anew, for a `304` tells of its HTML alone (the old figures were given as checked); a place that says in its name that it waits for
  a table of the page's subject is a reason too (the NBA's standings came), as are three places that say what they wait for: 71 -> 75 of 3,108 saved pages.
- **Scans** (`work/ocr-reading/lost-text/report.md`; taken): of 14 pages lost whole none is silent, of 46 that lost a block 14 are; a page printed in columns says that it is read badly (half of its characters are wrong). The median page 3.5 % slower.
- **Tables and the portions of an answer** (`work/answer-and-continuation/tables/report.md`; taken): a later portion begins with the names of its columns. Right answers of small models on later portions: Haiku 44 -> 72 of 72, Qwen4 35B 46 -> 69 of 70, Laguna XS 10 -> 43 of 72. Answers needed: pages +0.2 %, documents +2.9 %, nearly all in
  ten huge sheets. Left as they are, by the lead: that price, and a table that begins within a tenth of a portion's top may be cut (4 pages' tables of 1,834).
- **The limits of a page's fetch, and the browser's start** (the items `one-page-fetch`, `download-limits`, `browser-guard`; the report is private until the version is out): what was cut, refused or too large is told for what it is by each of the three clients that fetch, in 74 of 75 cases tried where it was 25; reads are no slower. The lead's
  addition: a page that came cut is fetched anew by `--refresh` (the server's `304` gave the same half again).
- **The cache is a folder of the skill's own** inside the one that `READ_PAGE_CACHE` names (on `dev`): a read deleted what was not its own there. The developer, 2027-01-01: it goes out with 0.7.0, with no version of its own before. Beside it: an answer with no text showed an earlier read's without a word.
- **The name of `--alternate` stays** (`work/model-texts/flag-name/report.md`): models ask for `--full` in vain on 2.2 % of first reads and for `--alternate` on none, and where it is needed 82 % ask for it against 92 %.
- **The second look at live pages** (`work/page-text/second-look/report.md`): 180 addresses that sixty ordinary questions brought from a search. Of the 170 that opened the text silently lacked something of weight on 7 (4.1 %), and on 2 (1.2 %) after the mends made on these same pages; of 49 drawn by lot
  Firecrawl Local lacked it on 4, ours on 2. Its further batch: the page's own lines that left as a word about the site, 23 -> 3 of some 1,900 pages; a file without indents comes as code. On the 1,452 practice pages the figures are as before (87.76, 5.6, 1.8).
- **Every page of the registry, `docs/sites.md`, read with 0.7.0** (`work/site-registry/pass-0.7.0/report.md`): 108 -> 121 read right, 54 -> 44 not yet (one of them, a start page whose script replaces an old version number, is new in the table; of 267 pages kept both ways none else has out-of-date figures). Four pages had got worse, Reddit's long thread, SCMP, thoughtsre, Britannica: all four are mended and were read live whole.
- **The lead's own mends**, looked at by a reviewer nine times, the last with nothing to hold the version up, all on the joint branch: a cache that takes no file or no folder is told as that; what a page holds back ("870 remaining items") is told; a Chinese or Japanese text is measured by its characters; over MCP a continuation whose saved copy is gone begins at line 1;
  the article that a page's own data for search engines holds and the page does not show is put under the text (8 of 203 pages with such data; 0.6.1 had it by one of its extractors); `maybe a fragment` is said only where the page's own words outside the text outnumber it (22 false ones of 3,108 saved pages, now none);
  a diagram's title and description; what a page's `<meta>` says of it stays where a part at its side alone says it (GitHub's line on what a repository is).

**Now** (2027-01-02): every branch of a worker is merged into the joint branch, and what its checks showed is mended there. In order:

1. done: the full passes on 0db6bf9 (Windows with a setup, 28 suites; Linux under 3.9, 26, and with a setup, 28; GitHub's Macs, `docs/ci.md`), all green after three checks and one race were mended; to be run anew on the version's last commit;
2. done: the final before blind judges, once, by 78a6e87 (the report is private, for its pages are the developer's own reading): **the bar is met on all three lines**. Of 60 unseen pages our text was chosen on 28, Firecrawl Local's on 9, 23 equal (Sonnet), and 33 : 9 : 18 (Opus); 0.6.1 had 18 : 32 : 10. Lost something of weight: ours 2, Firecrawl's 8 and 11. WCXB's held-out half:
   F1 86.84 against 85.15; with the extractors as a hint 86.36. Held-out threads 22 : 4 : 2, tables 8 : 0, hidden text 8 : 6 : 1. These figures stand for that commit; its pages are practice from now on;
3. done: the stress round with small models on 9474d88 (`work/agent-rounds/0.7.0/report.md`, joint branch): ten answers, none wrong in its main point; three were hampered by the skill;
4. done: **what both showed is mended** (`work/agent-rounds/0.7.0/mends/`, and the branch `after-final`, whose report is private), merged at 7762814 and looked at by a fresh reviewer twice. Of 3,108 saved pages 147 have another text than at 78a6e87. Beside other tools, `docs/sites.md`: 226 of 260 facts, were 181. The bench: 71 of 71.
   The lead's own additions: pictures that a page holds in its own address come as files (R's vignettes and reports, Jupyter: on eight real pages 117 of 117 charts had been lost without a word); a broken address costs itself, not the page; pages with megabytes of such pictures are read up to four times faster;
5. **built, waits for the developer's word (question 0 below): text that a page shows in a frame** (`<iframe>`, `<frameset>`), which the skill did not look into and did not tell of. Where the page is only a window on it, nothing of it came, mostly with the status `ok`: Kaggle's notebooks, the apps of Hugging Face, Naver's blogs, RPubs (read as "needs an account"), old Javadoc, journals with a viewer of PDF.
   It is on the branch `frames` (3af16f8, eight commits on top of `v0.7.0-work`, so a merge only moves the head); report: `work/pictures-and-embeds/frames/report.md` there. Accepted by the lead on 2027-01-02, 09:15: on 34 pages of the worker's list 31 have 91-100 % of the frame's words (33 had 0-28 %); on 13 pages that the worker had not seen the whole of the main text came on all (0-8 % before; Firecrawl Local 0-21 %); none of 482 ordinary pages with adverts on got a frame's text, a read takes no longer; of 3,108 saved pages 4 differ, each by a line `Chart: ADDRESS`. Three looks by a reviewer. Lines for `ARCHITECTURE.md`, `ROADMAP.md` and `docs/sites.md` stand ready in the report;
   **Found while accepting it (2027-01-02, 09:20), measured; a worker mends both since 09:55 on the branch `comes-short` (from `frames`; brief `work/now/comes-short/brief.md` there), whether they go into 0.7.0 is the developer's word, to be asked with its figures. Each is a text that comes short with the status `ok` and not a word:**
   a) **threads of forums on Discourse that the browser reads**: it holds only the posts near the window. On 7 of 48 forums (OpenAI's, Django's, fast.ai's, Signal's, Postman's, Rasa's, Tumult's) 12-61 % of the words of the first 20 posts; the other 41 give 88-100 % (38 of them by the site's own Markdown). A window of the browser as tall as the page brought all of it on the four tried, in 1.5-2 s (5,949 to 35,918 characters). On 154 pages that the browser reads 23 grew by over 10 %, 12 more than doubled (feeds, reviews, comments too), none lost anything;
   b) **a site's own Markdown that lacks a part of the page**: of 144 different pages that came so, 30 have under 80 % of the text that the same page gives by its HTML, 13 under half: a list that scripts draw (streamlit.io/gallery: 28 words of 210), a short summary (jina.ai/reader, zapier.com/developer-platform), a tab, comments. On about 10 it is the other way round: a table of prices written out for agents (zapier.com/pricing, vercel.com/pricing, posthog.com/pricing). The rule now looks at the HTML only where the Markdown has 400 words or fewer, or says that a machine on the way made it (`fetch_as_html()`).
6. done: an early full pass of every suite on the joint branch with the mends (Windows with a setup, Linux under 3.9 and with a setup, GitHub's Macs, an Intel one among them): all green. Left: with what the developer's answers bring, the full passes on the last commit, the bench, and the release on the developer's word.

The callers' limits were measured anew on 2027-01-01 in all 16 programs: none disagrees with the table; every answer of ours came whole but in Gemini CLI's shell with nobody to ask, whose guard is described in `docs/callers.md`.

**Left for the lead before the pin**: `docs/sites.md`, Beside other tools, read anew on the commit with the mends (`work/site-registry/ahead-and-behind/`); README's first screen, by the developer's answer. Done on the joint branch: README's Proof and `docs/marketing/cases.md` with the final's figures, the coverage measured (87 %, `tools/coverage.sh`).

To be asked with figures after the version: whether a rule may know the class names of LaTeXML, the program that makes arXiv's HTML, `particular-sites`. Counted on 17 saved papers: 5 have listings, which come without a code block, 6 have "thanks:" glued to an author, one table in 44 is a run of words.

## Owed to the developer

- The figures they were promised are given, and what the round with small models showed (2027-01-02, 04:05). Told on 2027-01-02, 07:10: the mends are in, what was found since (the charts of R's reports, a broken address, heavy pages, 226 of 260 facts), the frames before the mend. Owed next: how the full passes ended, the frames' figures after the mend; then their word on the release.

## Waits for the developer's answer

Asked on 2027-01-02, all three with the lead's advice; the two below at the end of the report on the final, and all three together at 07:10 («Согласны со всеми тремя советами?»):

0. «Читать содержание вложенных окон: брать в 0.7.0 или отдельной версией. В 0.7.0: выпуск сдвинется ещё на несколько часов работы и проверок, зато уйдёт молчаливая потеря на Kaggle, Hugging Face, Naver, RPubs и в научных журналах. Отдельной версией: 0.7.0 выйдет раньше, но на этих сайтах скилл и дальше будет отдавать пустую обёртку с пометкой, что всё хорошо. Советую взять в 0.7.0.»
   If no: the branch `frames` waits, and its item goes into `ROADMAP.md`.
1. «Убрать из установки четыре программы, которые раньше извлекали текст (trafilatura, readability, html2text, defuddle). Наш код их больше не вызывает. Я проверил их и как подсказку: потерь чуть меньше, но мусора больше, и общий балл ниже (86,4 против 86,8). Убрать сейчас: уйдёт 36 чужих пакетов, места освободится немного, около 30 МБ из 960; установку придётся заново проверить на всех
   системах, но прогоны после исправлений всё равно нужны. Советую этот вариант. Убрать отдельной версией: 0.7.0 выйдет немного раньше, но лишние программы пока останутся у пользователей.» What changes: `work/now/documents-0.7.0/extractors.md` on the joint branch. If yes, a worker of its own takes it at once, beside the mends.
2. «Заменить фразу на первом экране описания проекта. Сейчас там сказано, что на 226 сложных страницах ни один текст не пришёл урезанным без предупреждения. Это проверка от 6 ноября, и позже мы такие страницы нашли. Предлагаю написать: «На 60 случайных страницах двое слепых судей нашли потерю чего-то важного в нашем тексте на 2, в тексте Firecrawl Local — на 8 и 11». Другой вариант: просто убрать старую фразу.»
   README, lines 21-25 on the joint branch.
