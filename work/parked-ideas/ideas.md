# Parked ideas

None is promised.

- **Video.** How to read a video better is looked at much later, when everything more important is done. `docs/video.md`
  (What is not done, and why) has what was measured and turned down; what a speech recognition would stand on is below.
  Not measured: a lecture's slides as pictures, the key frames without repeats saved with markers for a model that
  looks, where OCR of the frames was turned down. Not looked at: a video's speakers named, for interviews and hearings
  (pyannote or WhisperX: a heavy dependency, a Hugging Face token, licence questions), and a transcript translated (a
  paid call: a decision about the product before any code).
- **`--setup` with its steps overlapped** (the branch `weak-laptop-overlap`). Measured at 7 to 19 % sooner on weak
  machines, under the 15 % set beforehand, and not adopted. To be measured again after 1.0. Its downloads side by side
  gained nothing where they were measured (62 and 68 s against 68 and 65): the link is the limit.
- **MCP over HTTP** (`streamable-http`), for one server that several agents or a container share. A stdio server is
  started by its one client on the machine, which is today's case; cancelling a call is done already (`docs/mcp.md`).
- **Screenshots of an office file** (DOCX, XLSX, PPTX, EPUB), which need a layout engine: LibreOffice headless to a
  PDF, about 2 s and one more dependency. Today `signals.screenshot_unsupported` says none will come. To be taken up
  when a model misreads a sheet's table from its text.

## What a speech recognition would stand on

Measured in November 2026, on the CPU alone, int8. The 9-10 minutes of speech a read that `docs/video.md` names are a
fast machine's, 4 performance cores of an i7-12700K at 4 threads; on 4 efficiency cores, a weak laptop's class, every
engine was 2.3 to 3.4 times slower, and Whisper small got 2.8 minutes of English and 2.4 of Chinese through in 43 s, the
budget that test gave an engine. For Chinese, the gap's main language, on 6 clips, SenseVoice-Small got 9.9 % of the
characters wrong at 2.6 s an audio minute, Whisper small 11.7 % at 4.7 s; but SenseVoice got 38.8 % of English words
wrong. faster-whisper at 8 threads was 1.7 to 2.9 times slower than at 4, so a thread count taken from the cores is not
safe. No ffmpeg is needed: yt-dlp fetches one audio-only format with no merge, and PyAV, 19 to 36 MB with wheels for
Windows, glibc and musl Linux and macOS, x64 and arm64 each, decodes it. Only the first minutes need to come: the first
10 minutes of a 63-minute talk came as byte ranges of the info's format address in 1.1 s, where yt-dlp's whole-audio
download took 8 to 25 s (a stream address's `available_at` came about 6 s after the info). RuTube has no audio-only
stream, only HLS, about 1.9 MB a minute.
