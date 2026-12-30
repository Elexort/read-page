# Languages: encodings, addresses, narrow arguments and locales

Read this before changing how a page's bytes are decoded, how an address leaves the program, what is sent in the
user's name, or how a path outside ASCII reaches a program or a library. `tests/cjk.py` is the suite, and
`docs/tests.md` says how to run it under another code page.

`scripts/intl.py` holds the decoding, the IRI-to-URI step and the user's languages, on the standard library alone, so a
machine that never ran `--setup` has them.

## The bytes of a page

`intl.decode_page()` decides the encoding, and `note_charset()` marks a guessed one. `charset_normalizer` is optional:
GBK, Big5, Shift_JIS, EUC-KR, windows-1251 and KOI8 read right without it too, as `README.md` promises. What is still
misread: `ROADMAP.md`, unnamed-charsets.

## Addresses

- Each HTTP channel, a picture's download and the archive's snapshot send an address through `intl.iri_to_uri()`, and
  each HTTP channel reads a redirect's `Location` from its bytes with `intl.location()`. A new client does both.
- The network rule, the cookie jar and the cache folder go by the host's name from `intl.host_ascii()`; the manifest
  and the cache key keep the address as the user gave it.

## What is sent in the user's name

`intl.user_langs()` gives `Accept-Language`, the browser's locale, the subtitle tracks (`docs/video.md`) and the OCR
packs (`docs/ocr.md`). `--setup` asks `ownenv.ocr_languages()` instead, which reads `READ_PAGE_LANG` and the system's
list by itself.

## Programs with narrow arguments

A program that takes ANSI paths alone on Windows gets its path through `narrow_paths()`, a library that takes a path as
UTF-8 alone (PyMuPDF) through `lib_path()`. tesserocr opens its data folder in the ANSI code page: every start of it goes
through `ownenv.tess_dir()`.

## A POSIX locale that is not UTF-8

Under `LC_ALL=zh_CN.GBK` a name outside ASCII is that code set's bytes, which Python's UTF-8 mode keeps as lone
surrogates. So a path that is printed goes through `ownenv.shown()`, a path given back as text through
`ownenv.fs_path()`, words of the command line through `ownenv.arg_text()`, `manifest.json` through `write_manifest()`,
and a path for a library through `lib_path()`.
