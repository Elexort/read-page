# Languages: encodings, addresses, narrow arguments and locales

Read this before changing how a page's bytes are decoded, how an address leaves the program, what is sent in the
user's name, or how a path outside ASCII reaches a program the skill runs. What an agent is told of the same is in
`references/engines.md` (Languages and encodings); which OCR packs and subtitle tracks are taken is in
`docs/ocr.md` and `docs/video.md`. The decoding, the IRI-to-URI step and the user's languages are in
`scripts/intl.py`; `tests/cjk.py` is the suite, and `docs/tests.md` says how to run it under another code page.

Everything here runs on the standard library alone, so a machine that never ran `--setup` has it.

## The bytes of a page

The order in which a page's encoding is taken:

1. A BOM.
2. The header's charset (a `latin-1` there counts as unsaid), then `<meta>`. A declared `gb2312`, `gbk` or `x-gbk` is
   read as gb18030, `big5` as Big5-HKSCS, `shift_jis` as Windows-31J and `euc-kr` as Windows-949, as a browser does:
   the strict codecs stop at the first character outside their set, and most Chinese pages that say gb2312 hold one.
   A declared label is set aside only when another reading is clearly better, so a true gb2312 over rare characters (a
   periodic table) is kept.
3. Strict UTF-8; a character cut in two by the size limit stays UTF-8.
4. The bytes themselves. A body that says nothing is read as each of GB18030, Big5-HKSCS, Shift_JIS, EUC-JP, EUC-KR,
   windows-1251, KOI8-R and KOI8-U, and the reading whose non-ASCII characters are most often the common ones of its
   script wins: about 800 ideographs of both variants, the kana, the 150 Hangul syllables a Korean text is three
   quarters made of. Ideographs alone cannot tell GBK from Big5 - both decode every pair of bytes into ideographs -
   the common ones can.

Each of the first three (a BOM, the header or `<meta>`, UTF-8) is kept only when the text reads like its script.
GBK, Big5, Shift_JIS, EUC-JP, EUC-KR, KOI8-R, windows-1251 and UTF-16 all read right, with or without
`charset_normalizer`.

**A Cyrillic reading** must pass three tests, which the bytes of Greek, Hebrew or Thai read as windows-1251 or KOI8
fail in a text of some length: the ten commonest Russian letters are a good share of its letters; its words are lower
case, Capitalised or UPPER with no Latin letter inside, and a word of three letters has a vowel; and KOI8's box
drawing is not in it (Ukrainian's KOI8-U read as KOI8-R is full of it). Ties go to the codec of the machine's ANSI
code page, or its user's language.

**`charset_normalizer`**, when installed, reads the rest. The double-byte guess wins over it (on 10 to 20 characters of
GBK it answered cp949, cp932 or cp1006), and so does a Cyrillic one when it reads Cyrillic too; it is asked before
anything else for the other single-byte scripts (Greek, Hebrew, Thai, Arabic, Turkish, Central European).

**Measured** on Wikipedia prose in ten languages' old code pages (42 cases): with `charset_normalizer` 30 right and 3
wrong with no doubt said; without it 9 right and none wrong in silence.

Measured again on made pages of 70 to 1 200 bytes (2026-12-05, `charset_normalizer` 3.5.1), 75 cases. Greek, Thai
and Arabic read right at every length; Hebrew and windows-1250 (Czech, Polish, Hungarian) from about 110 bytes.
Still wrong: Czech and Polish in ISO-8859-2 and Turkish in either of its code pages at almost every length, the
longest with no doubt said; a sentence under some 100 bytes in windows-1250 (said doubtful) or in Hebrew (read as
Cyrillic, with no doubt said). The mend is planned: `ROADMAP.md`, unnamed-charsets.

How a guess is shown (`url.charset`, `signals.charset_guess`, `(guessed)`, `(doubtful)`) is in
`references/engines.md`.

## Addresses

A raw `https://例子.测试/页面?q=中文` is turned from an IRI into a URI as a browser asks for it (`intl.iri_to_uri`): the
host to punycode, the rest percent-encoded as UTF-8 with the few ASCII characters a browser escapes (`"<>`, a quote in
the query), a tab or a line break left out, a backslash before the query a slash, what is already escaped untouched.
It is done at every place an address leaves the program: curl_cffi, curl (in argv: Git's curl, older Windows curls and
package-manager builds take the ANSI code page, and sent the path in GBK), urllib, a picture, the archive's snapshot.
The address the user gave is what the manifest and the cache key keep.

**The host** goes out as `intl.host_ascii` makes it: escapes in it decoded, as curl, libcurl and urllib all decode
them, then UTS 46 non-transitional as browsers convert a name. The standard library's own IDNA 2003 sent `faß.de` to
`fass.de`, another site; ß, ς and the joiners are kept, with the bidi and joiner rules. Of 41 hosts tried, 40 get
Chrome's `new URL()` name, and the one with an ideographic space, which Chrome makes `a%20b.com`, is refused. The
network rule, the cookie jar and the cache folder go by that very name. A host that has none (escapes that are not
UTF-8, a name a browser refuses, a character no host name holds) is refused.

**A redirect's `Location`** goes on as the bytes it came in, as a browser's does: UTF-8 as its own escapes, any other
byte percent-encoded as it is (`/caf\xe9` -> `/caf%E9`; never re-read in another encoding).

## What is sent in the user's name

`READ_PAGE_LANG` (`zh-CN`, `zh-TW`, `ja`, `ru`, or a list `zh-CN,en`) is the user's language. Unset, it is the
operating system's list (`ownenv.system_languages`), then English:

- on Windows the display languages in the user's order (Settings, Language), and its user locale only when there are
  none (the locale is the regional format: an English Windows with German formats is de-DE);
- elsewhere the language the machine is set to first (`LC_ALL`, `LC_MESSAGES`, `LANG`, `LANGUAGE`: `zh_TW.UTF-8` is
  zh-TW; a Mac's own setting), then the others the user put in it.

From it come:

- `Accept-Language` on every HTTP channel: `zh-CN,zh;q=0.9,en;q=0.8`; `en-US,en;q=0.9,ru;q=0.8` for English first with
  Russian after it, whatever the regional format. For an English or unknown user curl and urllib send
  `en-US,en;q=0.9`, and curl_cffi leaves its impersonation's own header, which is the same.
- The browser's locale: `zh-CN`, or `en-US` for English, one tag, which Chromium also sends as its Accept-Language.
- The subtitle tracks asked of yt-dlp, and which one is read: `docs/video.md`.
- The OCR language packs: `docs/ocr.md`.

`READ_PAGE_SUB_LANGS` and `READ_PAGE_OCR_LANGS`, when set, are the user's own word and win.

## Programs with narrow arguments

On Windows `pdftotext`, tesseract's command and lynx get their arguments in the ANSI code page. A profile folder
named in Chinese (a character outside code page 936, an emoji; in Big5 a name with 許, 功 or 蓋, whose second byte is
0x5C, a backslash to a program that splits on it) or in Cyrillic made them fail or read nothing.

- Such a file is linked - copied when it is read-only, whose link could not be removed - into an ASCII folder under
  the cache, or reached by its 8.3 name, or, with Python 3.13 and later, staged in the environment's folder when its
  path is ASCII (its stage folders are the user's alone: an ASCII `READ_PAGE_HOME` may be a folder every user reads).
  Never a folder the machine's other users read, such as `C:/Users/Public`. The copy has a name of ours, and the
  program's output is moved back.
- A stage nothing has touched for an hour (a read killed while a document was staged) is removed.
- A Python program the skill runs (yt-dlp, markitdown) is given `PYTHONUTF8=1`: it wrote the ANSI code page, and its
  output is read as UTF-8.

**tesserocr's data folder.** tesserocr opens its data folder in the system's ANSI code page, so
`C:\Users\Иван\.read-page\tessdata` failed under code page 1252 and OCR was dead without a word. The folder goes by its
8.3 short name where the volume makes one (the system volume does; a runner's `D:` and a dev drive do not), else by
its own name, which is ASCII, from its parent: the working directory is moved there while tesseract starts
(`ownenv.tess_dir`; it reads its data at the start, and the picture is read after). Measured against a Cyrillic folder
on code page 1252: the absolute path fails, the relative one reads.

## A POSIX locale that is not UTF-8

Under `LC_ALL=zh_CN.GBK`, a legacy Chinese, Japanese or Korean Linux, a name outside ASCII is that code set's bytes,
which the skill, in Python's UTF-8 mode, keeps as they are.

- A library that takes a path as UTF-8 - PyMuPDF, the skill's own readers' processes - gets such a document through a
  link of ours under an ASCII name in the cache (copied where it cannot be linked).
- tesserocr gets its data folder by its own name from its parent: it takes a path as UTF-8 ("surrogates not
  allowed").
- `manifest.json` holds such a name escaped; the answer and `--json` name the folder in the locale's letters
  (`资料`); a folder or a file given back in those letters (MCP's `read`, an MCP client's path) is the one they name.
- A name of another code set's bytes under a UTF-8 locale is shown with U+FFFD for the bytes it cannot read.

## The MCP server's standard input

The MCP server reads its standard input as UTF-8 whatever the locale, and drops a BOM before the first line. Without
that, a Python not told `-X utf8` read it in the locale's code page, and a Chinese URL or folder arrived as other
characters.
