# Video: what is read of a video

A video is read through its subtitles. This file says which addresses take that path, which subtitle track is read
and how the answer names it, and what a video with no transcript answers. Documents are in
[documents.md](documents.md); the answer's files and statuses in general are in [answer.md](answer.md).

## What is read

| Address | What is read | The answer |
|---|---|---|
| a video's own page on YouTube (watch, shorts, live, embed, youtu.be), TikTok, Vimeo, VK, RuTube, Dailymotion, Twitch (videos, clips), OK.ru | its subtitles, through yt-dlp | the transcript; [below](#the-transcript) |
| a page whose own data hold the transcript of its video or recording (a TED talk's: schema.org's `transcript` in its JSON-LD) | the page, and that transcript | the page's text with a section `## The transcript, from the page's own data`, without times: after what the video is about on the video's own page, at the end on any other; `transcript:page` in `chain.tried` |
| a page with an embedded player, any other page of those sites (`vimeo.com/about`) | the page | the page's text, not the video's: the player's iframe is not followed |
| a video file (a `.mp4` address, `Content-Type: video/*`) | nothing | `media_only`: the file is saved; no text, no transcription |
| an audio file | nothing | `media_only`: the file is saved; no text |

Only subtitles are asked of the site (`--skip-download`): the video itself is not downloaded. An address that names a
video and its playlist (`watch?v=X&list=PL...`) is read as the video alone.

## The transcript

- `content.md`: the transcript in blocks of up to 30 s, each starting with its time, `[0:18] ...` (`[1:02:03]` past an
  hour), so a quote can be cited. A block ends at a pause of 2 s or after 30 s of speech.
- `transcript.vtt`: the cues, in WEBVTT and UTF-8 whatever format the site sent (VTT, SRT, SBV, TTML, DFXP, YouTube's
  srv1-3 and json3, ASS, LRC), one cue a line of speech. yt-dlp's own file stays beside it as `video.<lang>.<ext>`.
- `page.md`: the same transcript, then the uploader's description under `## The video's description`; the header's
  `outside the text:` row names its line. The description holds the uploader's own figures, links and chapters.
- The first line names the engine (`video:yt-dlp`), who made the video and when (`by "PyCon US", 2026-07-02`), and the
  track ([below](#how-the-answer-names-the-track)).
- YouTube's automatic captions roll, each cue showing the line before beside the new one: they are read line by line,
  every line once, and a line the speaker says twice stands twice.

## Which subtitle track is read

**The tracks asked for.** `READ_PAGE_SUB_LANGS` (`en,ru`) when it is set, those alone. Else the user's languages
(`READ_PAGE_LANG`, else the system's list; Chinese by YouTube's names for its tracks), then English, then the track the
video speaks in (`.*-orig`, YouTube's speech recognition of its original audio): `zh-Hans,zh-CN,zh,en,.*-orig` for
`READ_PAGE_LANG=zh-CN`, `en,.*-orig` for an English user. When the video has none of those, or only a machine's
(speech recognition, a dub's, a machine translation), and its info names the language the speaker uses, one more call
asks for the speaker's own track (4-13 s more): an English reader of a Russian talk with human `ru` subtitles gets
them.

**The track read**, the first there is:

1. a human track in the user's languages, in their order;
2. the human track in the language the speaker uses;
3. the words as spoken: speech recognition in the speaker's language;
4. the speech recognition of a dub;
5. YouTube's machine translation, only when the video has nothing else.

The speaker's language is the audio track marked original, else yt-dlp's `language`, which for a dubbed video names
the default audio - possibly a dub's. YouTube's automatic dubbing gives many videos several audio languages: a
recognition made from a dub's audio is the dub's speech, not the speaker's words. A variant of a language counts as
the language (`pt-BR` spoken, `pt-PT` subtitles; `zh-Hant`, `zh-TW`). Not taken for the speaker's human track:
several tracks of one language named by an id (`en-uYU-mmqFLq8`: a broadcaster's live captions, each 15 s to fetch).
The live chat replay and Bilibili's comments (`live_chat`, `danmaku`) are listed with the subtitles and are not
subtitles.

### How the answer names the track

The answer's first line names the track and says whose words it is; `content.track` keeps the name alone.

| First line | The track |
|---|---|
| `subtitles en: the video's own, not speech recognition` | a person's track |
| `subtitles fr, automatic: numbers and names may be misheard` | speech recognition of the language spoken |
| `subtitles en, automatic, of a dub (original audio zh-Hant): numbers and names may be misheard` | speech recognition of a dubbed audio: not the speaker's words |
| `subtitles zh-Hans, machine-translated from en` | YouTube's machine translation |
| `subtitles en, automatic, the speaker's or a dub's: numbers and names may be misheard` | yt-dlp was stopped before the video's info came: YouTube's recognition of one audio track, whose is not known |
| `subtitles en, of a kind not known` | yt-dlp was stopped before the video's info came: any other track |

Speech recognition's words are what it heard: whether "0.2 g of active dry yeast" was said or misheard, the track
cannot tell. Where the kind is not known, `advice:` says yt-dlp was stopped. A track a site itself names automatic
(RuTube's `Русский • Авто`) is named automatic, though yt-dlp lists it among the human ones.

## Limits

- Subtitles only. The skill does not transcribe the audio, read the video's frames, or keep an index of a video: a
  video without a subtitle track is read as its page ([below](#what-a-video-that-gives-no-transcript-answers)).
- One track a read; no translation of the skill's own, no speaker labels, no confidence.
- yt-dlp has 20 s, within the read's deadline. A video with a recognition for each of many dubs is asked for all of
  them by `.*-orig`, and its read takes 13-19 s.

**When yt-dlp gives no track**, YouTube's caption track is asked for through `youtube-transcript-api` (which `--setup`
installs), in the same form; else a machine's own `markitdown`. Not for a video that has not started: no road has a
track yet. The engine says which: `video:yt-dlp`, `video:transcript-api`, `video:markitdown`; only yt-dlp's read
names its track.

## What a video that gives no transcript answers

The page is read as a page (its title, description and comments), and `signals.no_transcript` says why; the `advice`
and the `missing:` line name what to do. yt-dlp's own words decide it - its last `ERROR:` line, or the warning of a
track it was refused:

| yt-dlp said | The answer |
|---|---|
| a premiere or a live event that has not started (`Premieres in 2 hours`, `This live event will begin in 38 days.`) | `advice: the video has not started yet (…): it has no subtitles until it has aired; read it again after that, with --refresh`, and `missing: transcript - read it again after it has started, with --refresh`. No other road to a track is tried |
| HTTP 429, too many requests, and nothing else arrived | `advice: the site refused the request for subtitles (…): try again in a few minutes, with --refresh` |
| any other error (a private or members-only video, an age check, a country block, a bot check) | `advice: yt-dlp stopped with: …`: its words, not "no subtitles" |
| nothing, and no track | `no subtitles in en,ru (set READ_PAGE_SUB_LANGS to change)`, the page read as a page |
| the read's time ran out before it ended | `advice: yt-dlp did not finish in 20 s …: read it again, with --refresh` |

`--refresh` is named because the answer of a read is kept 15 minutes.

**A media file cut in transit** (the connection broke, the server stopped sending, the time ran out) is `error`
(`the connection broke after 11K of 1.9M of the video file`), or `too_large` when it was still arriving as the time
ran out (`rerun with --download: no time limit, the file arrives whole`). What arrived is not kept: a cut fragmented
MP4 (YouTube's DASH) opens only as a stream, a cut MP4 with its index at the end not at all.

## yt-dlp itself

yt-dlp is the one engine whose version `--setup` does not pin, since the sites change under it from week to week:
`--setup` installs the newest release that has been out three days, in the skill's environment. A video read there
looks for a newer one every three days, in a process of its own that the read does not wait for;
`READ_PAGE_SKIP=update` turns that off, and `--setup` updates it too. A machine's own yt-dlp is left as it is. The
environment's yt-dlp is given the environment's Node, so a YouTube read solves the site's JavaScript challenge when
one is asked.
