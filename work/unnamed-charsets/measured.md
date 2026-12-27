# Pages that name no charset: both measurements

Of the item `unnamed-charsets`. How a charset is chosen: `intl.decode_page()` in `scripts/intl.py`.

**Measured** on Wikipedia prose in ten languages' old code pages (42 cases): with `charset_normalizer` 30 right and 3
wrong with no doubt said; without it 9 right and none wrong in silence.

Measured again on made pages of 70 to 1 200 bytes (2026-12-05, `charset_normalizer` 3.5.1), 75 cases. Greek, Thai
and Arabic read right at every length; Hebrew and windows-1250 (Czech, Polish, Hungarian) from about 110 bytes.
Still wrong: Czech and Polish in ISO-8859-2 and Turkish in either of its code pages at almost every length, the
longest with no doubt said; a sentence under some 100 bytes in windows-1250 (said doubtful) or in Hebrew (read as
Cyrillic, with no doubt said).
