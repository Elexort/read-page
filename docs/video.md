# Video: the yt-dlp call, which track is read, and yt-dlp's own update

What a user sees of a video - the transcript's files, how the answer names its track, what a video with no transcript
answers - is in `references/video.md`. This file is how it is built and what the rules rest on. The yt-dlp step's time
bound is in `docs/deadline.md`; how `--setup` installs yt-dlp, and why it alone is not pinned, is in `docs/setup.md`
and `docs/pins.md`.

## The path

An address `VIDEO_URL` matches (a video's own page on YouTube, TikTok, Vimeo, VK, RuTube, Dailymotion, Twitch or
OK.ru) goes to `video_text()` before any other tier. The page's own HTTP request starts beside it
(`Background(fetch_http)`): it gives the video's cover (`page_meta_image`), which stands as picture #1 above the
transcript, or the page itself when no transcript comes. A video read in the skill's environment then starts yt-dlp's
own update (below), which it does not wait for.

When yt-dlp gives no text, YouTube's caption track is asked by two more roads, unless the video has not started (no
road has a track yet, and each costs seconds):

- `transcript_video()`: `youtube-transcript-api`, which `--setup` installs and the lock pins; a YouTube address alone.
  The tracks of `intl.sub_langs()` first, else the video's first track; in a thread of its own, with its own
  `VIDEO_TIMEOUT`. Its cues are written as `transcript.vtt`, each cue's text escaped as WebVTT asks, and read as
  yt-dlp's are. It names no track.
- `markitdown_video()`: a machine's own `markitdown`, a YouTube address alone; only a transcript counts, for the title
  and the description alone are what the page itself gives. YouTube's caption track asked directly took 0.8-1.2 s
  against markitdown's 4.8-5.3 (`docs/documents.md`, Why no markitdown and no pandoc).

A URL that is a media file is another path: `media_kind()` finds it, and it is saved as `media_only` up to
`MEDIA_LIMIT` (100 MB) without `--download`. A file cut in transit goes to `cut_transfer()` - `too_large` where it was
still arriving when its time ran out, `error` where the server stopped or the connection broke - and what arrived is
deleted: a cut fragmented MP4 (YouTube's DASH) opens only as a stream, a cut MP4 with its index at the end not at all.
Only subtitles are asked of YouTube (`--skip-download`), so a stream address, which answers 403 until its
`available_at` (a few seconds after the info), is never requested.

## The call

```
yt-dlp --skip-download --no-playlist --ignore-errors --write-subs --write-auto-subs
       --sub-langs <langs> --sub-format vtt/srt/best --write-info-json
       --print-to-file video:%()j <folder>/video.early.json
       [--cache-dir <env>/cache/yt-dlp] [--js-runtimes node:<path>] [--cookies <file>]
       -o <folder>/video.%(ext)s <url>
```

- **The languages** (`intl.sub_langs()`): `READ_PAGE_SUB_LANGS` alone when it is set; else the user's languages,
  Chinese by the names YouTube gives its tracks (`intl.track_names`: `zh-Hans,zh-CN,zh` or `zh-Hant,zh-TW,zh-HK,zh`),
  then English; and, unless `READ_PAGE_SUB_LANGS` is set, `.*-orig`, YouTube's speech recognition of the video's
  original audio.
- **`--ignore-errors`**: a track that cannot be fetched is a warning, not the end of the call. YouTube answers HTTP 429
  to a request for its machine translation, and the user's `en` is one for a Russian talk: yt-dlp stopped with no
  track and no info file written, so a Russian, Spanish or Portuguese talk read by an English user, or a Chinese one by
  a Chinese user, was "no subtitles" - 16 of 41 videos an English user read, every YouTube video not in English and
  every one with many dubs.
- **`--no-playlist`**: an address that names a video and its playlist (`watch?v=X&list=PL...`, what sharing from a
  playlist gives) was walked as the playlist, and the files read were its first entry's.
- **The early info** (`--print-to-file video:%()j`, `EARLY_INFO`): yt-dlp writes its info file after the last
  subtitle, and a video with a recognition for each of twenty dubs was still fetching them when its time ran out - no
  info, so nothing said which track was the speaker's: the first by name was read (`ar-orig` for an English
  tutorial), called the video's own, with no title, channel, date or description. Printed at the `video` stage, the
  same info is on disk before the first track (4 s into a read whose tracks took 9 more). The info is read from the
  `.info.json` where there is one, else from the early file's last line (yt-dlp appends); the early file, 1.8 MB of a
  video's formats, is removed. A yt-dlp older than the option stops at once with its usage, and is called again
  without it. yt-dlp reads `-o` and `--print-to-file`'s file as output templates, so a `%` in the folder's name is
  doubled.
- **The environment's yt-dlp** gets `--cache-dir` (its solved player challenges in the environment, not in
  `~/.cache/yt-dlp`) and, with the environment's Node, `--js-runtimes node:<path>`: yt-dlp looks only for deno by
  itself, and YouTube's player challenges need a JavaScript runtime. A read then solves a challenge when one is asked
  ("Solving JS challenges using node"), 4.8 s against 2.8 s without one. The solver came with `yt-dlp[default]`. A
  machine's own yt-dlp gets neither.
- **Cookies**: where the read has cookies for the site (`cookies_for_url`), they go to yt-dlp in a Netscape file
  (`--cookies`): age-gated and members-only videos need the session.
- The call has `VIDEO_TIMEOUT` (20 s), within the read's deadline (`budget.cap`).

**The second call** (`own_tracks`). When the video's info came, yt-dlp was not stopped by time,
`READ_PAGE_SUB_LANGS` is not set and the track picked is not a person's, one more call asks for the video's own
tracks that the first did not, two at most, in this order: the human track in the language the speaker uses
(`track_for`), that language's track, the first of the video's own subtitles, its speech recognition of the original
audio; never a machine translation or a dub's. Where the first call brought speech recognition, only the human track
is asked (`human_only`). It runs only with more than 3 s left, and takes 4-13 s. `track_for` takes a language's
names on a video site (a speaker's `zh-Hant` finds the track `zh-TW`, `en-US` finds `en`) and its variants (`en-GB`,
`pt-BR`), but not several tracks of one language named by an id (`en-uYU-mmqFLq8`: a broadcaster's CC1 and DTVCC1,
each a live-caption track that took 15 s to fetch, with no way to tell which).

## Which track is read

`subtitle_kinds(info)` names each track yt-dlp's info lists:

- `automatic_captions` whose address asks for `tlang=`: `translated from <lang>`, YouTube's machine translation;
- another automatic track: `dub <language>` when the video's audio comes in several languages (`is_dubbed`) and the
  track was made from audio not in the speaker's language, else `auto`;
- `subtitles`: `human`, or `auto` when every name the site gives it says automatic (`_AUTO_NAME`: RuTube's
  `Русский • Авто`), though yt-dlp lists it among the human ones;
- `live_chat` and `danmaku` (`NOT_SUBTITLES`: YouTube's live chat replay, Bilibili's comments) are listed with the
  subtitles and are not.

`spoken_language(info)`: the language of the audio format marked original (`format_note`), else yt-dlp's `language`,
which names the default audio, possibly a dub's (`en` for a Chinese news video whose original is `zh-Hant`; a yt-dlp of
today names the original). A recognition made from a dub's audio is the dub's speech, not the speaker's words.

`pick_subtitle(files, langs, kinds, spoken)` takes, of the files yt-dlp wrote (`video.<lang>.<ext>`), the first by:
the tier (a person's, then speech recognition, then a dub's recognition, then a machine translation); the place in the
languages asked, a `-orig` track before a language not asked; the speaker's language first. A language with several
files is read in the best format (`subtitles.EXTS`' order). With no info at all, a `-orig` track in a language the
reader asked for comes before another's: `ar-orig` was read before `en-orig` for its name alone.

`track_note()` writes the track's name for `content.track`; `answer.py` adds what it is beside it on the first line
(`: numbers and names may be misheard` for an automatic one, `: the video's own, not speech recognition` for a
person's, nothing for a machine translation or a track of a kind not known). Without the info (yt-dlp stopped in its
first seconds) a kind is not claimed: `automatic, the speaker's or a dub's` for a `-orig` track, `of a kind not known`
for any other. A call stopped by time with its tracks still coming, whose track is not known to be the speaker's own,
gets advice that says so (`_VIDEO["kind"] = "cut"`).

A person's track is not always a person's text. Of 92 YouTube videos whose human and automatic tracks were both
fetched, 24 had a human track with the automatic track's cue times (half of them or more the same): the recognition
uploaded as it was, or mended in YouTube's editor - Russian 11 of 23, Portuguese 4 of 9, English 1 of 16. Such
a track is named `the video's own, not speech recognition` all the same. On another 13 the reverse held: the
automatic name served the person's track and no recognition could be fetched, the case "Rolling captions" speaks
of.

## Formats (`scripts/subtitles.py`)

yt-dlp is asked for VTT, then SRT, then the best the site has (`SUB_FORMATS`): RuTube gives SRT only, a broadcaster's
site TTML, a YouTube track in another client's form srv1-3 or json3, an anime site ASS, a lyrics site LRC.
`subtitles.to_vtt(raw, ext)` turns any of them into one WEBVTT text, which `vtt_to_text` reads and `transcript.vtt`
holds (in UTF-8).

- **The bytes** (`subtitle_text`): by the BOM (UTF-8, UTF-16, UTF-32), else UTF-8 (a character cut at the read's end is
  no reason to doubt it), else the guess a page's bytes get (`smart_decode`). A UTF-16 SRT read as UTF-8 had no cue, a
  cp1251 one was U+FFFD throughout. At most `SUB_LIMIT` (16 MB) is read: a ten-hour video's track is a few MB.
- **TTML and DFXP** (`_ttml`): elements by their local name - EBU-TT-D, the broadcasters' TTML, writes `<tt:p>`, and
  none of its cues was read - and attributes in either quote. A paragraph's time is its own, else its spans' (the
  first begin, the last end); a time under a `<div>` that has one is relative to it; a paragraph with no time keeps
  its text at the end of the cue before it. A track yt-dlp named by its address's `.xml` is read as the TTML or the
  YouTube XML it holds (`_xml`).
- **Escaping**: a cue's text is escaped in the WEBVTT the module writes (`&`, `<`, `>`), and a cue is read back tags
  first, then entities (`cue_text`), so `<`, `>` and `&` stand in the transcript as they were said: an SRT's "x < y and
  y > z" lost its middle, and a VTT's `&amp;` and `&gt;&gt;` stayed escaped. YouTube's srv1 escapes twice.
- **ASS**: a Dialogue line's vector drawing (`{\p1}m 0 0 l ...{\p0}`, a sign's or a karaoke effect's shape) is no
  words (`_ass_words`); override blocks are taken out.

RuTube: 13 of its 31 readable videos of the census below had automatic subtitles in SRT, which read 2 100 to 17 400
words each; the 18 with no track read as their page. Judged at 25 places on each of 4 of them, RuTube's track was
right at 34 of the 100 and Whisper small at 35.

## Rolling captions

YouTube's automatic VTT shows a screen of two rows (a broadcaster's, three): the line before and the new line, whose
words carry their times (`<00:00:13.620>`); a cue of 10 ms shows the new line alone before the next comes. A phrase
stood in three cues, and a reader that dropped a cue only when it equalled the one before gave the agent x2.97 the
words (a one-hour talk of 8 800 words as 26 400): 169 of the 183 automatic files of 125 real videos; the other 14 are a
person's text that yt-dlp lists as automatic.

`subtitles.rolled_cues()` takes a track whose words carry times and in which a row is carried up somewhere. The bottom
row of a cue is the new line, whatever it says (a line the speaker says twice stands twice); a row above it that is the
line the screen showed last is carried and left out; a row the screen did not show is a line, not lost. A caption row
of digits alone is a line. `unrolled()` writes `transcript.vtt` one cue a line, with the time it came in and the cue's
end; yt-dlp's own file, with the word times, stays as `video.<lang>.vtt`.

`vtt_to_text(vtt, block_seconds=30)` groups cues into blocks that start with their time: a block ends at a pause over
2 s or once it covers 30 s. A cue every two seconds is noise; no timestamps at all leave nothing to cite. A pause in a
rolling track is counted from when the line before was last spoken (its last word's time), since a line is shown
until the next comes and the cues have no gaps. On 48 clips (Japanese apart), 18 311 blocks of 9.5 words of speech
each became 2 961 of 59. Against the measurement's own rule ("a line equal to one of the last three is a repeat"):
every line of the track once, and 348 lines more, which are said again.

A person's track has no word times and is read as it was, a roll-up one too (4 of the 100 human tracks repeat their
lines, x1.5 the words, and still do): 99 of the 101 human tracks, the 25 RuTube tracks and the 14 "automatic" files that
are a person's text are byte for byte the same, in the text and in `transcript.vtt`. The other 2 human tracks are a
broadcaster's live captions (`es-uYU-mmqFLq8`, `pt-uYU-mmqFLq8`) in the rolling form, and read once.

## When yt-dlp gives no track

`ytdlp_why(stderr)` reads yt-dlp's last `ERROR:` line, else the warning of a track refused with 429:

- `upcoming`: a premiere or a live event that has not started (`Premieres in`, `will begin`, `is_upcoming`): no stream
  and no track exist yet, and no other road is tried;
- `limit`: HTTP 429 or "too many requests";
- `error`: anything else it said, given in quotes as the site's and yt-dlp's words;
- nothing: "no subtitles in <langs>".

A call stopped by time before any subtitle file was written says so (`_VIDEO["kind"] = "timeout"`): that is not
"this video has no subtitles". The answers' wording is in `references/video.md`.

## The census

The track rules were measured on 222 public videos (YouTube in nine languages, Bilibili, RuTube), 199 of whose infos
could be read (163 YouTube, 31 RuTube, 5 Bilibili), each read as an English, a Russian, a Chinese and a German reader.

- **Dubs.** 60 of the 163 YouTube videos offered their audio in several languages (YouTube's automatic dubbing). 39
  listed a recognition of a dub: 7 have only that (5 Chinese news videos with the English dub's, a Portuguese one and a
  Russian talk), and 14 list the recognition of three dubs or more, up to 19 `-orig` tracks, which `.*-orig` asks for
  all: 13-19 s a read, inside the 20 s step but not by much (`ROADMAP.md`, slow-and-repeat-reads). One more is named a
  dub's and is not: a video whose original audio YouTube takes for English while it is spoken in Russian lists the
  Russian recognition as a dub's.
- **What the answers did.** The infos run through the code before and after the rules, with a stand-in for yt-dlp
  that has exactly the tracks the info lists (796 answers: 199 videos, four readers), and again with YouTube refusing
  its translations, as it does; and 41 videos read for real by an English reader, 6 and 7 of them by a Chinese and a
  Russian one. Where YouTube answers its translations: 618 answers the same, 28 the same text with the dub named, 52
  (RuTube) nothing before and the transcript after, 10 a machine's recognition before and a human track after, 88 a
  dub's recognition before and the speaker's own after (22 videos); none worse. Where it refuses them: 244 the same,
  470 "no subtitles" before and the recognition after, 44 the human track, 22 the dub's speech, 10 a dub's recognition
  before and the speaker's own after. Real, the English reader: 28 of 41 better, 6 the same, 5 the same text with the
  dub named, the premiere said instead of "no subtitles", and a RuTube read that ran out of time (read at the rerun);
  the Chinese and the Russian reader's 13 videos: 10 better, 1 the same, 2 the same text, one named `subtitles ru` for
  a recognition before (without the info nothing says which: the info arrives now).
- **No track at all.** The videos were found by each site's search, which leans to popular videos, more often
  subtitled: a floor. On YouTube 2 of 134 in English, Russian and seven other languages had none. In Chinese 17 of
  32: YouTube makes no Chinese speech recognition, and of the 29 that speak Chinese 22 had no Chinese text (5 only
  the recognition of an English dub) and 17 no text at all, at a median of 72 minutes. Bilibili gave an anonymous
  client no subtitles on any video (only `danmaku`; its AI subtitles need a sign-in); RuTube had none on 18 of 31.

## yt-dlp's own update

A video read in the environment calls `ownenv.refresh_ytdlp()`, which starts no update where:

- the read is not in the environment, or `READ_PAGE_SKIP=update` is set;
- `ytdlp.stamp` in the environment's folder is younger than `YTDLP_EVERY_DAYS` (3);
- `ytdlp.failed` is younger than `YTDLP_RETRY_HOURS` (1): the last look failed a moment ago (offline, a mirror down);
- `ytdlp.lock` or `setup.lock` is held: an update or a `--setup` is at work.

Else `envsetup.ytdlp_background()` starts `envsetup.py --ytdlp <folder>` detached; nothing waits for it. It is not
started where a Windows job around the read would end it with the read, seconds in. The worker (`_ytdlp_worker`) holds
`ytdlp.lock` (a `--setup` holds it too, for as long as it runs), gives way to a `--setup` at work, and makes three
tries twenty seconds apart (on Windows a read still running the old yt-dlp holds its file); it logs to
`setup-detail.log`.

`ytdlp_update()` installs the release `ytdlp_plans()` picks: the newest that has been out `YTDLP_AGE_DAYS` (3) by
pypi.org's upload dates, never older than the one installed, with what it brings in beyond the lock, each by its exact
version and held to pypi.org's SHA256; the next release down where one does not install (`YTDLP_CANDIDATES`, 3).
Where pypi.org does not answer, the index's dates decide (`ytdlp_command`: one `--exclude-newer`), and an index that
gives none is named (`NO_DATES_WHY`). It never goes backwards: a result older than the version before is put back and
said so. The stamp is touched after an update that worked, never before (an updater killed with its command had
already said "looked", and nothing looked again for three days); a look that failed writes `ytdlp.failed`. A new
release has the old ones cleaned from uv's cache (`uv cache clean yt-dlp yt-dlp-ejs`): every release would stay there
for good otherwise, about one every three days.

## What is not done, and why

- **No local speech recognition.** Where a platform's automatic track exists, Whisper small int8 is no better than
  it: pooled WER 8.9 % automatic, 10.9 % Whisper small, 15.1 % Whisper base over 43 YouTube clips in six languages; a
  tie on the professionally captioned ones (5.9 against 6.5 %); Russian 9.9 against 16.2 %; 42 questions on names and
  numbers answered alike. It would add 287-345 MB to `--setup`, 4-5 s of CPU an audio minute and so only 9-10 minutes
  of speech a read, for the one gap it closes: Chinese on YouTube (no speech recognition there), Bilibili to an
  anonymous client, RuTube videos with no track. The verdict held on the 41 clips whose human track, the measure,
  was not made from the automatic one (9.2 against 11.2 %). Per language the automatic track got English 5.9 % of
  the words wrong (13 clips), Portuguese 6.6 (3), French 8.4 (9), Russian 9.9 (9), German 12.9 (4), Spanish 15.9
  (5), and Japanese 15.1 % of the characters (5); it kept 84 % of the names and 94 % of the rare words a person's
  track has (German and Japanese aside), which is what `numbers and names may be misheard` rests on.

  What a speech recognition would stand on, if it is taken up again (November 2026, CPU alone, int8). The 9-10
  minutes are a fast machine's, 4 performance cores of an i7-12700K at 4 threads; on 4 efficiency cores, a weak
  laptop's class, every engine was 2.3 to 3.4 times slower, and Whisper small got 2.8 minutes of English and 2.4 of
  Chinese through in 43 s, the budget that test gave an engine. For the gap's language, on 6 Chinese clips,
  SenseVoice-Small got 9.9 % of the characters wrong at 2.6 s an audio minute, Whisper small 11.7 % at 4.7 s; but
  SenseVoice got 38.8 % of English words wrong. faster-whisper at 8 threads was 1.7 to 2.9 times slower than at 4,
  so a thread count taken from the cores is not safe. No ffmpeg is needed: yt-dlp fetches one audio-only format
  with no merge, and PyAV, 19 to 36 MB with wheels for Windows, glibc and musl Linux and macOS, x64 and arm64 each,
  decodes it. Only the first minutes need to come: the first 10 minutes of a 63-minute talk came as byte ranges of
  the info's format address in 1.1 s, where yt-dlp's whole-audio download took 8 to 25 s (a stream address's
  `available_at` came about 6 s after the info). RuTube has no audio-only stream, only HLS, about 1.9 MB a minute.
- **No OCR of a video's frames**: tens to a hundred-odd slide words in a lecture's first minutes, about half of
  those looked at being noise, for the video's bytes.
  Measured on the first 8 minutes of four talks, a key frame kept where it changed: 45 to 132 words a talk that the
  transcript lacks where it had slides, 6 on a stage; 0.3 to 5 s a minute of video on one efficiency core; at 480p
  no Chinese screen text was read. If slides are wanted, they would come as pictures (`ROADMAP.md`, parked-ideas).
- **No index of a video, no raw stream.** The retrieval a chat product does over a long video is the caller's here:
  an agent reads one URL and searches its text (`content.md`, `page.md`, `--from`). A vector index inside a CLI would
  add an embedding model, a database and a query interface to do what the model does on a 250 000-character
  transcript; the raw video stream is the most expensive form there is.
