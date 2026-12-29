# Video: which code reads a video

Which code reads a video's subtitles, and what was turned down. Read it before changing that path. What a user sees of
a video is in `references/video.md`; how `--setup` installs yt-dlp is in `docs/setup.md`.

## The path

`read()` sends an address that `VIDEO_URL` matches to `video_text()` (yt-dlp; a second call asks for `own_tracks()`).
With no text it tries `transcript_video()` (youtube-transcript-api), then `markitdown_video()`. The page's own request
runs beside them, for the cover or, with no transcript, for the page.

- Which track is read: `subtitle_kinds()`, `spoken_language()`, `pick_subtitle()`. Its name is `track_note()`'s; the
  words beside the name on the answer's first line are `answer.py`'s, and the table in `references/video.md` repeats
  both.
- Formats and YouTube's rolling captions: `scripts/subtitles.py`, then `vtt_to_text()`.
- yt-dlp's own update: `ownenv.refresh_ytdlp()` starts it apart from the read; `envsetup.ytdlp_update()`, which
  `--setup` runs too, installs it.

- A page of any other site that holds the transcript in its JSON-LD: `with_transcript()`, from the page as it came, with
  no yt-dlp and no request more. So TED is no row of `VIDEO_URL`: yt-dlp takes 5-10 s for a talk (its captions come in
  fragments), and the page holds the same words, in the language asked for (`?language=ru`).

## What is not done

- No try of yt-dlp on every page that may hold a video (2026-12-29): a try that finds nothing takes 4-10 s, and of eight
  more sites tried by hand two gave subtitles, Microsoft Learn's shows and PeerTube.
- Not local speech recognition: where a platform has an automatic track, Whisper small is no better than it, and it
  would add hundreds of MB to `--setup` and much CPU time to a read (`ROADMAP.md`, parked-ideas).
- Not OCR of a video's frames: it takes the video's bytes and gives a few dozen slide words, about half of them noise.
