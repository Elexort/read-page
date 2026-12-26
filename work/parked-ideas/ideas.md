# Parked ideas

None is promised.

- **Video.** How to read a video better is looked at much later, when everything more important is done.
  `docs/video.md` (What is not done, and why) has what was measured and turned down, and what a speech recognition
  would stand on. Not measured: a lecture's slides as pictures, the key frames without repeats saved with markers for
  a model that looks, where OCR of the frames was turned down. Not looked at: a video's speakers named, for interviews
  and hearings (pyannote or WhisperX: a heavy dependency, a Hugging Face token, licence questions), and a transcript
  translated (a paid call: a decision about the product before any code).
- **`--setup` with its steps overlapped** (the branch `weak-laptop-overlap`). Measured at 7 to 19 % sooner on weak
  machines, under the 15 % set beforehand, and not adopted. To be measured again after 1.0. Its downloads side by side
  gained nothing where they were measured (62 and 68 s against 68 and 65): the link is the limit.
- **MCP over HTTP** (`streamable-http`), for one server that several agents or a container share. A stdio server is
  started by its one client on the machine, which is today's case; cancelling a call is done already (`docs/mcp.md`).
- **Screenshots of an office file** (DOCX, XLSX, PPTX, EPUB), which need a layout engine: LibreOffice headless to a
  PDF, about 2 s and one more dependency. Today `signals.screenshot_unsupported` says none will come. To be taken up
  when a model misreads a sheet's table from its text.
