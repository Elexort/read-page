# One answer for both front ends: what is agreed, and what goes with it

Agreed with the developer on 2026-12-27. The code is as it was before: nothing here is done yet.

## The design

Shared code puts the whole answer together: header, advice, notes, text, outline, `next:`. The server only carries it:
the arguments in, the blocks out, and what a client can take (the size of a result, pictures). Today it renders the
answer itself from the manifest and the folder's files (`tool_read_url()`, `tool_read()`, `in_tool_terms()`, the notes
after the text), and most of the differences that nobody chose come from there.

The lead's proposal, still open: the server makes its instructions from SKILL.md's own sections when it starts
(`tool_terms()` turns a flag into an argument already), so that one text is written once.

## What changes for whoever uses it

1. **Going on.** Under `next:` stands `read_url` with the same address, `from`, `chars` and the arguments that a new
   read would need, as the command has them. `read` stays for pictures and the other files of a folder. Where the folder
   is gone, the page is read again and the answer says so. Checked on small models first: that they do not mix up the
   two tools.
2. **Outside services** are allowed in the first call, as SKILL.md's sample command does: the instructions get a sample
   call, `read_url(url, allow_external=true)`, and say when to leave the argument out. The rule itself stands there
   already.
3. **The time leaves the answer's first line**, in both. `manifest.json` keeps it. On `read`'s first line it was that of
   the last run on the folder, not of the call.
4. **A denied picture stays denied**: `deny_images` wins over `inline_images`, and the answer says so. Today
   `inline_images` wins in silence.
5. **A guessed size flag** (`--limit`, `lines`) is answered with a pointer to `chars` in both; today by the command
   alone.
6. **The notes on screenshots** (how many screens the page has, why a document has none) stand in both answers. Today
   `--screenshots` on a document says nothing in a command's answer: the reason is in `manifest.json` alone
   (`screenshot_unsupported`).
7. **`isError`** is for a wrong call and an internal error, as the exit codes are. A page that could not be read is an
   answer, whatever its status.
8. **A second read of a page that is being read** waits within its own time and then says that the page is still being
   read (below).
9. **Calls at once**: the server runs four and a fifth waits, why four is not recorded. Measure on a weak machine, and
   count the browsers that run in the shared code, so that commands are bound by it too.
10. **An update under a running server**: it notices that the skill's files changed and says that it is to be started
    again.

## The second read of one page

- Today the second call waits for the first, up to 150 s (`PAGE_LOCK_SECONDS`), then takes its saved answer. The wait
  stands outside the 55 s: a client that gives up at 60 s gets nothing (the wait ran, the rest was read). It bites
  when a `--download` or a hung read holds the page. The length was chosen when the worst read took about 115 s.
- **Hypothesis**: waiting inside the read's 55 s and then answering "this page is being read by another call, ask
  again" is better than reading into a folder of its own, or than today's.
- **What settles it**: a test with a held lock (the answer comes in time and says why), a test of two reads of one
  address at once and of what the folder holds afterwards (none exists, though the MCP server runs four reads side by
  side), and agents given that answer: do they ask again, once. What happens where the volume gives no lock (a network
  share, WSL's `/mnt`), where a read goes on without one, is looked at with it.
- One bound, one answer. The reason goes to `docs/deadline.md`; its rule that a read ends by 55 s is then true of this
  wait.

## Faults that go with it

- Where the saved copy is gone, the CLI answers the new read from its line 1. `read_url` answers from the line asked,
  while its advice says "from line 1".
- `--from 1` reads the saved copy, whatever its age and flags. `read_url` with `from=1` makes an ordinary read, against
  the tool's own description: it fetches the page again, and replaces the saved text, once the copy is over 15 minutes
  old, was a failure, or was read with another `allow_external`, `alternate`, `download` or `screenshots`.
- Where a read has no `page.md` (a PDF, a document), a continuation that names it goes on in `content.md` on the CLI,
  and its advice says so. `read_url` gives the same advice but prints that `page.md` is empty; `read` answers with an
  error.
- A few of the skill's lines still name the CLI's flag to a model that has none: the line on a quote not found, the
  marker of a denied picture, the text of a media file over the limit.
- The server's notes stand after `next:`, where its own instructions say that everything is the page's words.
- With `inline_images` a picture whose marker stands in an outline of first words (a text without headings) is attached there
  too, and again at its place in the text (`content_blocks()`).
- `fitted()` renders one answer up to four times to make it fit a client's limit, twice that where pictures are left out:
  shared code that knows the notes' size before it renders does it once.
