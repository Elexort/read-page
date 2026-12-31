# Parked ideas

None is promised.

- **Video.** How to read a video better is looked at much later, when everything more important is done. `docs/video.md`
  (What is not done) names what was turned down; what was measured of a speech recognition is below.
  Not measured: a lecture's slides as pictures, the key frames without repeats saved with markers for a model that
  looks, where OCR of the frames was turned down. Not looked at: a video's speakers named, for interviews and hearings
  (pyannote or WhisperX: a heavy dependency, a Hugging Face token, licence questions), and a transcript translated (a
  paid call: a decision about the product before any code).
- **Captions of players that no rule knows** (Microsoft Learn's shows, PeerTube): yt-dlp reads them, but a try on every
  page with a player takes 4 to 10 s where there are none (2026-12-29).
- **`--setup` with its steps overlapped** (the branch `weak-laptop-overlap`). Measured at 7 to 19 % sooner on weak
  machines, under the 15 % set beforehand, and not adopted. To be measured again after 1.0. Its downloads side by side
  gained nothing where they were measured (62 and 68 s against 68 and 65): the link is the limit.
- **The machine's own Chrome or Edge** in the place of the browser that `--setup` downloads, for a lighter install. Not measured.
- **MCP over HTTP** (`streamable-http`), for one server that several agents or a container share. A stdio server is
  started by its one client on the machine, which is today's case; cancelling a call is done already
  (`mcp_server.cancel()`).
- **Screenshots of an office file** (DOCX, XLSX, PPTX, EPUB), which need a layout engine: LibreOffice headless to a
  PDF, about 2 s and one more dependency. Today `signals.screenshot_unsupported` says none will come. To be taken up
  when a model misreads a sheet's table from its text.

## What a speech recognition would stand on

Measured in November 2026, on the CPU alone, int8. Why none today: over 43 YouTube clips in six languages the pooled
WER was 8.9 % for the automatic track, 10.9 % for Whisper small and 15.1 % for Whisper base (a tie on professionally
captioned ones; Russian 9.9 against 16.2 %), and on 100 places of 4 RuTube videos the automatic track was right at 34
and Whisper small at 35. It would add 287-345 MB to `--setup` and 4-5 s of CPU an audio minute. The gap it would close:
Chinese on YouTube (no Chinese speech recognition there: 17 of 29 videos that spoke Chinese had no text at all),
Bilibili to an anonymous client (no subtitles without a sign-in), and RuTube videos with no track (18 of 31).

A read would fit 9-10 minutes of speech on a fast machine, 4 performance cores of an i7-12700K at 4 threads; on 4
efficiency cores, a weak laptop's class, every
engine was 2.3 to 3.4 times slower, and Whisper small got 2.8 minutes of English and 2.4 of Chinese through in 43 s, the
budget that test gave an engine. For Chinese, the gap's main language, on 6 clips, SenseVoice-Small got 9.9 % of the
characters wrong at 2.6 s an audio minute, Whisper small 11.7 % at 4.7 s; but SenseVoice got 38.8 % of English words
wrong. faster-whisper at 8 threads was 1.7 to 2.9 times slower than at 4, so a thread count taken from the cores is not
safe. No ffmpeg is needed: yt-dlp fetches one audio-only format with no merge, and PyAV, 19 to 36 MB with wheels for
Windows, glibc and musl Linux and macOS, x64 and arm64 each, decodes it. Only the first minutes need to come: the first
10 minutes of a 63-minute talk came as byte ranges of the info's format address in 1.1 s, where yt-dlp's whole-audio
download took 8 to 25 s (a stream address's `available_at` came about 6 s after the info). RuTube has no audio-only
stream, only HLS, about 1.9 MB a minute.
