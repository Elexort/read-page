# Clicking, measured and not done

The evidence of hypothesis 5 (`hypotheses.md`). What is marked without a click: `docs/tabs.md`.

Every control of the main content that only discloses - a tab not selected, a button with `aria-expanded="false"`
that is no link, menu or form control, a closed `<details>` - was clicked in turn in Chromium, as the browser step
loads a page, and the text that came into view compared with the HTML's: on the 34 pages of `docs/tabs.md`, on the 54 of
the acceptance bench that loaded, and on 10 of the 34 under an emulated Celeron (November 2026).

- What a click adds: of the phrases it brought into view, 81 % were in the HTML already on the 34 pages and 53 % on
  the bench - text the markers now give with no click (90 to 100 % on Notion's, DigitalOcean's and Slack's prices
  and kubectl's install). 37 of 90 hidden tabs of the 34 pages had no panel in the HTML (shadcn's and Next.js's
  31, Stripe's 5, Groq's 1), and 10 of 28 on the bench and other saved pages. On the bench most
  of what a click added was menus: Steam's review filters, GitHub's "..." menus, discuss.python.org's popovers. So
  clicking would buy the panels some libraries draw only when opened (code for another package manager, a
  dashboard's other tabs) and what a few sites fetch on a click: a few pages, most of them documentation with code
  tabs.
- What it costs: a click on the 34 pages took 213 ms to a quiet DOM at the median, 1.67 s at p90, 2.8 s at most;
  a page took 0.2 to 30 s (Node's 60 summaries of `fs` 13.4 s, DigitalOcean's 33 FAQ items 28.6 s), where the
  browser step has 20 s. The Celeron added 0 to 30 %: the time is the page's, not the CPU's.
- What went wrong, all seen: a click replaced the controls found (shadcn's tabs vanished when one opened), and each
  stale one waited Playwright's 30 s; `aria-expanded` names menus and pickers as well as sections; a covered or
  off-screen control needed the DOM's `click()`, which skips the pointer events some libraries listen to (Radix's
  `mousedown`), on AWS 8 of 11 clicks, MS Learn 10 of 13, Stripe 7 of 9; opening one accordion section closed
  another; a click rewrote the address (MS Learn, Google Cloud), the same document each time.
- What it would take: the browser for every page with a closed control in its main content (it runs today only
  where the HTTP text is weak), one state at a time with a fresh look after each click, a bound per click and per
  page, and a filter for menus and pickers.
