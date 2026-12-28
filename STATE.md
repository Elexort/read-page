# State of the work

The working memory of whoever leads the work, who alone writes it: what is in progress, what is owed, what waits for the
developer. What is planned is in `ROADMAP.md`. What may not be said in public is in the lead's notes in the
developer's git-ignored `local/` (`CLAUDE.local.md` has its map): read them together with this file.

## Where things stand

- **0.5.5 is pinned on the local `dev`, a861e2e, and both full passes on that tree are green** (2026-12-28): 23 suites on
  Windows (Python 3.13; three groups at once, `formats` alone), 21 under WSL (3.9). Skipped: what the other system has,
  and the paid readers' live reads; asked with a made-up key, those three services answer the new code as they do 0.5.4.
- **`--setup` from nothing with the pinned code** ended well on both systems (2026-12-28): 1 min 43 s under WSL, 2 min
  9 s on Windows, `10/10 check` in each. On it `environment`, `mcp_smoke` and `contract` are green on both,
  `browser_live` on Windows; under WSL a page drawn by scripts was read by hand.
- **The bench on the last candidate**, 08a92cb (the pin's `scripts/` but for the version): 71 of 71, one case on its
  second try, for the site walled this machine and Jina failed that once. Two handshakes broke and were asked again
  with the check on; no read went past a certificate. A cached read takes 0.6 s, as in 0.5.4.
- **The two mends made just before the pin** are merged: a row of an office file's table is one line, and what a page
  gets whose certificate is not accepted (`docs/fetching.md`).
- **The bench and the stress round before 0.5.5** are done, on 7d4467b: 71 of 71 and 8 of 8, no text worse than 0.5.4
  gives it (`work/now/release-0.5.5/report.md`). Their other findings are in the items of `ROADMAP.md`.
- **The check on a Mac tries by itself, once an hour** (since 2026-12-28), in the public repository, where the Macs are
  free: the branch `ci-mac` holds the pin's tree encrypted, its workflow runs what `macos.yml` and the `setup` job of
  `install.yml` run on a Mac, and the log says a suite's name and counts alone. Macs with Apple's processor (`macos-15`,
  `macos-26`: one of them is enough) and with Intel's (`macos-15-intel`) are asked for by two chains of tries, each
  till its kind was given, or till 2027-01-31. **The first Intel Mac was given at once** (14:15 UTC, run 52313016317):
  its suites run, about 100 minutes. All of it is made by `work/now/release-0.5.5/mac/`:
  - what happened: `python -X utf8 work/now/release-0.5.5/mac/watch.py --once`. Without `--once` it waits and then says
    so: the lead keeps it running in the background, and starts it again after a restart;
  - a result: `gh run download <run> -D <folder>`, then `bash .../mac/seal.sh read <folder>/<artifact>/plain.bin <out>`;
  - another tree (a mend, a new pin): `seal.sh make <commit> <new folder>`, `seal.sh push <folder>`: the old tries end;
  - to stop it: `gh workflow disable mac.yml`. To be removed with the release: the branch, the secret `NEXT_KEY`, the
    environment `mac-pause`, the workflow's runs, the key in `local/release-0.5.5/`.
- **What stood in for a Mac before**: nine suites under Linux with the temp folder behind a link, as macOS has it, on
  ea6ed38: all held but one check of `environment`, red for the stand-in's own paths. macOS itself last ran our code on
  2026-12-27, before the merge of `safe-reads`.
- **0.5.4** is released: pinned, published, tagged. `main` has stood since 2026-12-05 at 0.5.4 with later texts and
  comments; it changes with the next version, its README too.
- **0.5.5** is `safe-reads`, `slow-server-cut` and the two mends: all are done and merged. It goes out once its checks
  have passed: the developer has given their word (2026-12-27; they were told of the two mends on 2026-12-28). What was
  planned for it before is 0.5.6 and stays on hold (`ROADMAP.md`, The versions).
- **The local `dev` is ahead of `origin/dev` and is not pushed until 0.5.5 is ready to go out**, documents included:
  since the merge of `safe-reads` its diff shows what is wrong in the version people have.
- **The documents** are those of the common rules of 2026-12-26: the move to them is over. The old texts are in git:
  `git show 2879afe:docs/<file>` before the last cut, `git show 74c2bb9:<file>` before the move.
- **CI is red** since 2026-12-10 from the causes in `work/slow-server-cut/causes.md` alone; a red of any other check is
  new. On 2026-12-27 GitHub had no machine for the macOS jobs, tried again and again.

## What is next

1. **The Mac's result**: read it, mend what it shows, seal the mended tree anew. Green on a Mac with Apple's processor is
   what the release waits for; Intel's is welcome, and if it alone comes, the developer is asked.
2. **The release of 0.5.5** after it, by `docs/release.md` from its point 5 on: the leak scan
   (clean on 2026-12-28 up to the pin), the push, CI, the release and the tag follow close upon one another, for from the
   push on the faults can be read. If CI is red then, it is settled with the developer at once what to do. `publish.py`
   names main's commit after the last commit of `dev`: that one is to say "0.5.5: closes vulnerabilities, please
   update". The pin bears the date 2026-12-28 in `SKILL.md` and `CHANGELOG.md`: if it goes out on another day, that
   commit corrects both. With CI green the item `slow-server-cut` is closed.
3. **After it**: `safe-reads` and `slow-server-cut` leave `ROADMAP.md` with their folders, `work/now/release-0.5.5/` and
   the private folders that go with the release too; a line in `docs/release.md` on the order that a version about
   safety takes; then **`kept-cookies`**: the developer said yes to its rule on 2026-12-28.

## Waits for the developer

- **How MCP opens files** (asked on 2026-12-28, after the list of what goes out in 0.5.5 was shown). They were told how it
  works, by a run of both versions: a page of the server's own cache opens in both; a copy of its folder elsewhere and
  a folder of another cache opened in 0.5.4 and do not in 0.5.5; a folder already cleaned away and a document of the
  user's opened in neither. The options: (1) as in 0.5.5; (2) copies too, but only a page's own files of them; (3) the
  folders that the user allows in the server's settings, for copies and for documents of their own. The lead's advice:
  (1) in 0.5.5, and (3) as an item of its own after the release, for it alone brings something new. The question, word
  for word: "Оставляем MCP в 0.5.5 как есть, а разрешённые папки делаем отдельной задачей после выпуска?" With a yes: an
  item in `ROADMAP.md`, its place in the order agreed with them. With (2) or (3) in 0.5.5: a new pin, both passes again.
- **Told to them on the same day**: the known weak places that 0.5.5 does not mend (the developer's private notes), of
  which `browser-guard` needs their choice when it is taken up.

## Decided by the developer on 2026-12-28

- **0.5.5 is not released until it has been checked on a Mac**, however long GitHub takes to give one. No temporary private
  repository. The lead sets up tries that repeat by themselves in the public one, in such a way that nobody can read
  the version's code before it is out.
