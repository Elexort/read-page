# The MCP server

`scripts/mcp_server.py` gives an agent without a shell the same reader through two tools: `read_url` reads a page
or a document and answers with the text the CLI prints, and `read` goes on in the files it left. The answer, its
size, its limits and its rules are the CLI's ([answer.md](answer.md)); this file says what differs.

## Running it

`python -X utf8 scripts/mcp_server.py`: stdio JSON-RPC, protocol `2025-06-18`, the standard library alone (no MCP SDK
needed). After `readpage.py --setup` the server runs under the skill's own environment by itself, whatever Python the
client starts it with, and so does every read it starts. Restart it after `--setup`, an update or a changed variable.
A client that offers an older protocol version is answered with this one and may disconnect; a JSON-RPC batch is
answered with an error (`-32600`).

```json
{"mcpServers": {"read-page": {
  "command": "python",
  "args": ["-X", "utf8", "/home/me/.agents/skills/read-page/scripts/mcp_server.py"]
}}}
```

The server reads and writes UTF-8 whatever the machine's code page is, so a client config without `-X utf8` (a
Chinese Windows, code page 936) still delivers `https://例子.测试/页面` and a folder under `C:\Users\张三` intact, and a
UTF-8 BOM before the first message is dropped. Keep the flag all the same: it makes the reads the server starts UTF-8
too. Under a POSIX locale that is not UTF-8 (zh_CN.GBK) a folder an answer names is found again when a model sends it
back, with or without the flag.

## What a model is told

A model that reads with the server alone never reads SKILL.md. It has two things:

- the server's `instructions`, sent at `initialize`: they carry SKILL.md's procedure in the tools' own terms - its
  rules, every status and its step, what `missing:` and `improve:` ask, what the first line's engine tells,
  `content.md` and `page.md`, the markers, the time, and "When nothing works". Many clients put them in the model's
  prompt, some drop them, and Claude Code keeps their first 4 096 characters.
- the tools' descriptions, which every client shows: they say whose the words are - the text, the outline's headings
  and the pictures are the page's; the call under `next:` is always a read of the same page, with nothing after it.

An answer's own rows are in the tools' terms. Where the CLI's advice names a flag, the server's names the argument -
`refresh=true` for `--refresh`, `allow_external=true`, `ocr=3` for `--ocr 3`, `file="page.md"` -, and where it points
at SKILL.md's "When nothing works", the server's points at its instructions. `readpage.py --setup` stays as it is: a
shell command, the user's to run, or the model's if it has a shell, on the user's yes. Only the skill's own rows are
so worded (`advice:`, `missing:`, `improve:`, `document:`, `screenshots:`, `ocr:`, `environment:`, `ignored:`, and
`reason:` where it is the advice's own copy), never the page's text, and nothing inside a quote of a page's or a
site's words, an address or a path. The folder's `manifest.json` keeps the CLI's words.

## The tools

```
read_url(url, allow_external?, force_external?, alternate?, download?, deny_images?, screenshots?,
         inline_images?, refresh?, file?, from?, chars?, ocr?, probe?, probe_units?)
read(dir, file?, from=1, chars?, ocr?)
```

- The arguments are the CLI's flags without dashes: `--allow-external` is `allow_external`, `--from` is `from`, and
  so on. `inline_images` is the one argument of `read_url` the CLI does not have ([Pictures](#pictures)).
- `read_url(..., ocr=N)` answers with the text drawn in picture N, as `--ocr N` does, and
  `read(dir, file="img/...", ocr=true)` with a picture's text instead of the picture.
- `probe` and `probe_units` are for testing a client, not for reading: README's [Proof](../README.md#proof) section
  describes them.
- An argument outside the schema, or a value a tool cannot use (`from: -3`), does not refuse the call: it is left
  out, and the answer's `ignored:` line names it, as the CLI does with a flag that is not its own. A misspelled
  argument (`allow_externl`) is the one meant.
- No argument chooses where the files are written: always the page's folder of the cache. The CLI's flags that have no
  argument: `--json` (the folder's `manifest.json`, `read(dir, file="manifest.json")`), `--setup` and `--ocr-langs` (the
  user's yes, in a shell), `--caps` and the setup report (`missing:` and `improve:` name what a read lacks), and
  `--version` (the server's `serverInfo.version`).

## What read_url answers

`read_url` answers with the text the CLI prints - a header, then the text whole, or an outline, the first block and
the call that goes on. The line under `next:` differs, a read call, not a command; the header's own rows name
the tools' arguments (see above); and notes on pictures and screens may stand after the text:

```
read-page · ok · defuddle · content.md 24.7 KB, 389 lines · 1.9 s
files: C:\Users\me\AppData\Local\Temp\read-page\pages\example.com-9c1f… (content.md, page.md, manifest.json)
outline (line, heading):
      1 ## Installation
      …
── content.md: from line 1 of 389 ──
(the text)
── next: line 127 of 389 ──
read(dir="C:/Users/me/AppData/Local/Temp/read-page/pages/example.com-9c1f…", file="content.md", from=127)
```

- The call names its folder, in forward slashes on Windows (a client's JSON takes them unescaped), and `chars` where
  the size was asked for or the client is not known. The last block ends with `── EOF content.md: lines 352-389 of 389 ──`, as on the CLI.
- `dir` is the folder on the `files:` line. `read_url(url, from=127)` gives the same block, also from the saved copy,
  the page not fetched again (its block's pictures come).
- A call that names no `file` goes on in the text read last; a named one becomes the text being read. `read_url`
  without `from` starts at `content.md`, or `page.md` for a fragment. So a model that drops `file` still reads the
  same text under the same line numbers.
- `from` and `chars` are the CLI's `--from` and `--chars`, on both tools ([answer.md](answer.md#going-on---from)):
  `from` takes a line number or a piece of text - a quote, a heading, a marker such as `from="[img #3]"` -, digits
  alone being a line number (`from="2023"` as `from=2023`; `from="2023 report"` looks for the number). A quote no line
  holds gets the outline and no next line. Without `chars` an answer holds as much as the client passes on to its model
  whole, by the name it gives at `initialize`, and 7 900 characters for a client that is not known
  ([answer.md](answer.md#how-much-one-answer-holds)); a client that is known is told of `chars` only as the way back after
  a cut. `to` is no argument: it is
  named, `to 120 (gone: chars sets the size)`, and the call goes on.
- A result is its blocks and `isError`, nothing else: no `structuredContent` (the tools declare no `outputSchema`, so
  the protocol asks for none). The manifest is the folder's file, `read(dir, file="manifest.json")`; the header says
  what a model needs of it - the status, the folder, the advice, the next line.

## read, by file type

| File | Result |
|---|---|
| text (`content.md`, `page.md`, `manifest.json`, `raw.html`) | the block that starts at line `from`, inside the same size, naming the next line. The pictures of a `content.md` or `page.md` block are downloaded first, as a CLI continuation's are - none for a page whose pictures were denied. A line longer than a whole answer (a minified `raw.html`) shows its head and says so |
| image (`img/03-alt.png`, `raw.jpg`) | a native `image` block and a caption `[WxH size] name` |
| audio, video, other binary | metadata only (name, type, size); audio is attached only with `READ_PAGE_MCP_MEDIA=audio` in the server's environment, and a client that renders audio |

Pictures go as `image` blocks, everything else as text with a path: most clients render no other media type.

## Pictures

The text's pictures are downloaded by default and stand in it as numbered markers,
`[img #3 · 100x80 3K · alt] img/03-alt.png` (the number is the file's; [answer.md](answer.md#pictures)).

- `deny_images=true` keeps the text and downloads nothing: the marker says `not downloaded` and keeps the address.
- `inline_images=true` turns the marker of every content picture into a real `image` block right after it, several
  on one line too (a gallery row), in reading order:

  ```
  text block -> [img #3 · 100x80 3K · alt] img/03-alt.png -> image block -> next text block
  ```

  The caption always stays, so a client that renders nothing still gets the paths. Without `inline_images` only
  captions are returned. Leave it off with a context under 1M tokens, or with a provider that takes 1-3 images a
  request (Llama 4 on Bedrock, Vertex, Azure): the markers name the files either way.
- A URL that serves a single image (`media_only`) comes back as that image at once - one hop, no `read` call.
- A picture URL that points at a private host is never fetched; `signals.images_private_skipped` counts them.

Which pictures go in with `inline_images`: only the content pictures - not a decoration (the same picture 3 times or
more in the text, 48 px or less, 1 KB or less), and not a logo, icon, avatar or badge of 100 px or less, by its name,
`alt` or address. Screenshots asked for go first, then the biggest pictures; each stands right after its marker. A
picture that did not fit keeps its marker, and a note counts it.

What one answer may carry - the first limit reached cuts:

| Limit | Value |
|---|---|
| the text | what the client passes on whole; 7 900 characters, 9 980 bytes and 495 lines for one that is not known - counted on the blocks of one result together (below) |
| one picture | PNG or JPEG; a long side over 1 568 px is scaled down, proportions kept; at most 3.75 MB, a heavier PNG becomes one JPEG at q95 |
| the whole answer | 25 000 tokens, or Claude Code's `MAX_MCP_OUTPUT_TOKENS` where it is lower: the text, plus `ceil(w/28)*ceil(h/28)` and about 150 for the path line each picture costs; 256 pictures; 20 MB |

- Converting needs Pillow (GIF, WebP, AVIF, BMP, scaling) and PyMuPDF (SVG). Without them only a PNG or JPEG that
  already fits goes in, and the rest stays a marker; the setup report names both.
- The text gives up the room the pictures, the notes and the JSON take: the server counts the blocks of one result
  together as Cline counts them - the result's JSON, so the escapes of the text too (a line's `\n` is two characters,
  a quote two), and `[image attached]` for each image block; for a client known to count the text itself, the text alone -
  and when they would pass the text's three limits, the
  text is rendered again inside what is left. A block ends at a paragraph, so it loses at most a paragraph more than
  it must; the pointer to the next line names where the shorter block ends. `read`'s blocks the same. A quote that no
  line holds (the outline) is not shortened.
- With Cline, leave `inline_images` and `screenshots` off, and read a picture's words with `ocr`: Cline hands the
  model an image block as its base64 inside the text, cut, and no picture is seen.

## Time and calls at once

- Every read ends by its 55 s deadline ([answer.md](answer.md#limits)), under the about 60 s at which clients cancel a
  call. The server stops a read still running at 58 s (none with `download`) and says so; if that read had already
  printed its answer and only its exit hung, the answer is what the call gets.
- Calls run four at a time. Two calls for the same page do not write one folder at once: the second waits and gets
  the cached answer, if the first ends within the second's 58 s.
- `notifications/cancelled` kills that call's process tree (the browser and curl it started too), and the call gets
  no answer, as the protocol asks; a call still waiting for a slot never starts.
- A client that gives up on a call sooner: the instructions say to call once more - a read that ended meanwhile
  answers from its saved copy - and, if it gives up again, to tell the user that the client's tool timeout for
  read-page is under 60 s.

## What the server opens

- `read(dir, ...)` accepts only a page's folder in the cache, the one on the answer's `files:` line. Any other path -
  `C:\Windows`, a home folder, a copy of such a folder elsewhere, a network path - is refused with a clear error, so a
  model under a page's influence cannot turn the tool into a general file reader. In such a folder it gives the page's
  own files: the texts, `manifest.json`, `raw.*` or the file under its server's name, `img/`, `shots/`, a PDF's
  `page-NN.png`, `transcript.vtt`.
- `read_url` takes a path or a `file://` URL only of the same files, checked after links are resolved; anything
  else is refused with a pointer to the CLI, which reads any path.
- An address that starts with `-` is refused ("an address or a path, not a flag"): a model's argument is never read
  as a flag.
