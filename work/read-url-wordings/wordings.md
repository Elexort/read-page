# What the rules of read-url held that read-page does not say

read-url is the skill this one replaced. Of the 36 rules of its SKILL.md that a matrix matched, 35 are carried over,
and the six the matrix lacked were walked on 2026-12-06 (its README and its three reference files were not). Two of
the six are not carried, on purpose:

- "Three services in a row blocked: stop" belonged to an agent that walked the services itself: one command walks them
  now, and its status says when to stop, so the agent counts nothing.
- "First a fetch tool you already have" is turned round: the skill is used whenever the answer depends on a page not
  yet read, for a harness's own fetch gives no proof of what it obtained.

The rest, and three more that the walk met, are wordings of SKILL.md, of `references/` or of the answer's advice, each
to be measured on agents before it is adopted:

- **A question about a page's own order** ("the first item", "the top story"): the main text may leave blocks out or
  reorder them, and nothing tells the agent to take `page.md` for such a question.
- **A figure beside the prose**: read-url had the agent look at the picture when the answer is a number, a table or a
  diagram, for the text goes stale. read-page shows a picture as a marker and has `--ocr`; nothing says when to open
  one.
- **A run with no user to ask**: read-url said to report what was tried and what would help. read-page's steps that
  ask the user have no such way out.
- **A private page goes to no third-party reader**, and a reader that the harness has as an MCP tool is one too:
  read-page's rule speaks of its own readers alone.
- **`not_found`**: read-url said to find the right address, and to look for an archived copy of a page that is gone;
  read-page says "report it" (the answer's advice offers the archive already).
- **The brief to a user whose own browser is driven** lost details: the window open and not minimized, their tabs left
  alone, acting only on what they approve, and a word at the end that the browser is free.
- **A reader's text of a page that is not UTF-8** may come garbled (read-url named Tavily and Exa), and nothing checks
  a reader's text for it. First read such pages through each reader and see.

In this file "a user" and "their" are the user of the agent that runs the skill.
