"""Where the skill's own environment is, and how a run goes into it (readpage.py --setup builds
it: envsetup.py). A Python of a fixed version with the engines, Node with defuddle, Playwright's
browser and OCR's language data, in a folder of the user's (home()) - never in the skill's, which
some harnesses list file by file to the agent.

readpage.py and mcp_server.py call use() before anything else: when the environment is there,
the run goes on under its Python, with its tools first on PATH; without it the standard library
core and whatever the machine has read as before. Kept small and stdlib-only (Python 3.8+): every
run imports it before the environment, if any, takes over.
"""
import json
import os
import re
import stat
import sys
import threading

STATE_SCHEMA = 1


def _size_note():
    """What --setup downloads and keeps (no markitdown, no pandoc, and Node is Playwright's own: nothing of
    nodejs.org): measured by real installs on GitHub's runners (2026-11-21, the bytes the network adapter received and
    the folder's size without uv's cache, which is hard-linked into it): Windows x64 359 MB and 0.9 GB, Linux x64
    393 MB and 0.96 GB (arm64 370 MB, 0.92 GB), macOS arm64 348 MB and 0.82 GB - with English's OCR pack alone; the
    fourteen packs and osd of 2026-11-22 are 35 MB more, the four vertical packs and frk of 2026-11-23 14.3 MB more
    (53.7 MB of OCR data in all, by the lock's sizes)."""
    if os.name == "nt":
        return "downloads about 410 MB, takes about 0.9 GB on disk, no admin rights"
    if sys.platform == "darwin":
        return "downloads about 400 MB, takes about 0.85 GB on disk, no admin rights"
    return "downloads about 445 MB, takes about 1.0 GB on disk, no admin rights"


SIZE_NOTE = _size_note()
# the download in a round figure for every system, for the two texts a model reads before it asks its user: the MCP
# server's instructions take it from here, and tests/contract.py holds SKILL.md to it
SIZE_ROUND = "~0.5 GB"
_STATUS = {"home": "", "used": False, "why": ""}   # what use() did, for the setup report and --caps


# ---------------------------------------------------------------- the machine's programs
def _own_entries(path):
    """The entries of a PATH that name one folder wherever we stand: absolute ones. An empty entry, "." or "bin" is the
    current folder or lies in it, and an agent's current folder is the project it works on, not the machine's."""
    out = []
    for p in path.split(os.pathsep):
        bare = p.strip('"') if os.name == "nt" else p
        if os.path.isabs(bare) and (os.name != "nt" or os.path.splitdrive(bare)[0]):
            out.append(p)
    return out


def find_program(name):
    """The full path of a program on PATH, None when there is none: shutil.which(), which on Windows looks in the
    current folder before PATH, but of PATH's absolute entries alone. The one lookup of the skill's modules; only
    `ps`, `vm_stat` and `defaults` of a POSIX system still go by name, for _own_path() has cleaned PATH by then."""
    exts = [""]
    if os.name == "nt":
        exts = [e for e in (os.environ.get("PATHEXT") or ".COM;.EXE;.BAT;.CMD").split(";") if e]
        if any(name.lower().endswith(e.lower()) for e in exts):
            exts = [""]
    for folder in _own_entries(os.environ.get("PATH", os.defpath)):
        for ext in exts:
            p = os.path.join(folder.strip('"') if os.name == "nt" else folder, name + ext)
            if os.path.exists(p) and os.access(p, os.X_OK) and not os.path.isdir(p):
                return p
    return None


def system_program(name):
    """A program of Windows itself (taskkill.exe) by its full path."""
    return os.path.join(os.environ.get("SystemRoot") or r"C:\Windows", "System32", name)


def still_folder():
    """A folder of the system's own, which only an administrator writes in, for a program to work in: some take
    settings from their current folder (yt-dlp its yt-dlp.conf), and Python's -m its modules."""
    return os.path.join(os.environ.get("SystemRoot") or r"C:\Windows", "") if os.name == "nt" else "/"


def _own_path():
    """The same rule for whatever this process starts and what that starts in turn: PATH without the entries that are
    not the machine's, and on Windows the variable that keeps cmd.exe, and a library's own lookup, out of the
    current folder."""
    have = os.environ.get("PATH")
    if have is not None:
        own = os.pathsep.join(_own_entries(have))
        if own != have or not own:             # to a POSIX exec an empty PATH is the current folder
            os.environ["PATH"] = own or os.pathsep.join(_own_entries(os.defpath))
    if os.name == "nt":
        os.environ["NoDefaultCurrentDirectoryInExePath"] = "1"
        if not os.environ.get("COMSPEC"):
            os.environ["COMSPEC"] = system_program("cmd.exe")


_own_path()                                  # at the import: both front ends and --setup load this module first


# ---------------------------------------------------------------- where it is
def home():
    """READ_PAGE_HOME, else a folder of the user's that every agent on the machine sees: the OS's
    one for application data on macOS and Linux, `.read-page` in the home folder on Windows. Not
    AppData there: Windows gives a packaged app (MSIX - Claude's desktop app is one) a private copy
    of whatever its processes write under AppData, so an environment an agent builds there does
    not exist for a terminal or for the next agent, and its files are slow to reach (a stat 372 us
    against 49 in the home folder)."""
    v = (os.environ.get("READ_PAGE_HOME") or "").strip()
    if v:
        return os.path.abspath(os.path.expanduser(v))
    return default_home()


def default_home():
    """The folder home() names where READ_PAGE_HOME is not set."""
    if os.name == "nt":
        return os.path.join(os.path.expanduser("~"), ".read-page")
    if sys.platform == "darwin":
        base = os.path.expanduser("~/Library/Application Support")
    else:
        base = os.environ.get("XDG_DATA_HOME") or ""
        if not os.path.isabs(base):
            base = os.path.expanduser("~/.local/share")
    return os.path.abspath(os.path.join(base, "read-page"))      # (an XDG_DATA_HOME of /a//b or /a/./b: one name)


# tessdata_fast's pack for a language (ISO 639-1 -> tesseract's three letters): what --setup fetches besides English
# for the language of the machine it runs on. Chinese goes by script: chi_sim (zh-CN, zh-SG, Hans), chi_tra (zh-TW,
# zh-HK, zh-MO, Hant). English needs none.
_OCR_PACK = {"ja": "jpn", "ko": "kor", "ru": "rus", "de": "deu", "fr": "fra", "es": "spa", "it": "ita", "pt": "por",
             "pl": "pol", "uk": "ukr", "tr": "tur", "ar": "ara", "he": "heb", "iw": "heb", "hi": "hin", "th": "tha",
             "vi": "vie", "nl": "nld", "sv": "swe", "da": "dan", "fi": "fin", "el": "ell", "cs": "ces", "hu": "hun",
             "ro": "ron", "bg": "bul", "id": "ind", "ms": "msa", "fa": "fas", "bn": "ben", "ta": "tam", "ca": "cat",
             "hr": "hrv", "sk": "slk", "sl": "slv", "lt": "lit", "lv": "lav", "et": "est", "sr": "srp", "nb": "nor",
             "no": "nor", "nn": "nor", "be": "bel", "kk": "kaz", "ka": "kat", "is": "isl"}


def ocr_pack_for(name):
    """The tessdata_fast pack for a locale name (`zh_CN`, `zh-TW`, `ja_JP.UTF-8`, `sr_Latn`, `ru`): '' for English
    and for a language without a pack."""
    base = str(name or "").replace("-", "_").split(".")[0].split("@")[0]
    lang, _, rest = base.partition("_")
    lang = lang.lower()
    if lang == "zh":
        return "chi_tra" if re.search(r"(?i)hant|(^|_)(tw|hk|mo)$", rest) else "chi_sim"
    if lang == "sr" and re.search(r"(?i)latn", rest):
        return "srp_latn"
    return _OCR_PACK.get(lang, "")


def system_language(env=None):
    """The language this machine is set to, as a locale name (`zh-CN`, `ru_RU.UTF-8`), '' when it cannot be told:
    Windows' user locale first (an `LANG` there is a Unix shell's, not the user's), else the environment's
    (`LC_ALL`, `LC_MESSAGES`, `LANG`, `LANGUAGE`), on a Mac then its own setting."""
    env = os.environ if env is None else env
    if os.name == "nt" and env is os.environ:
        try:
            import ctypes
            buf = ctypes.create_unicode_buffer(85)
            if ctypes.windll.kernel32.GetUserDefaultLocaleName(buf, 85) and buf.value:
                return buf.value
        except (AttributeError, OSError, ValueError):
            pass
    for k in ("LC_ALL", "LC_MESSAGES", "LANG"):
        v = (env.get(k) or "").strip()
        if v and v not in ("C", "POSIX") and not v.startswith("C."):
            return v
    v = (env.get("LANGUAGE") or "").split(":")[0].strip()
    if v:
        return v
    if sys.platform == "darwin" and env is os.environ:
        import subprocess
        try:
            p = subprocess.run(["defaults", "read", "-g", "AppleLocale"], stdin=subprocess.DEVNULL,
                               stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=10)
            return p.stdout.decode("utf-8", "replace").strip() if p.returncode == 0 else ""
        except (OSError, subprocess.SubprocessError):
            return ""
    return ""


def _os_languages():
    """The languages the user put in this machine's list, in its order: Windows' display languages (Settings,
    Language: `['en-US', 'ru']`; else the UI's own list), a Mac's AppleLanguages; [] elsewhere and where the
    list cannot be read."""
    if os.name == "nt":
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Control Panel\International\User Profile") as k:
                v = winreg.QueryValueEx(k, "Languages")[0]
            got = [str(x) for x in (v if isinstance(v, list) else [v]) if x]
            if got:
                return got
        except (ImportError, OSError, ValueError):
            pass
        try:
            import ctypes
            num, size = ctypes.c_ulong(0), ctypes.c_ulong(0)
            k32 = ctypes.windll.kernel32
            if k32.GetUserPreferredUILanguages(8, ctypes.byref(num), None, ctypes.byref(size)) and size.value:
                buf = ctypes.create_unicode_buffer(size.value)       # MUI_LANGUAGE_NAME: "en-US\0ru-RU\0\0"
                if k32.GetUserPreferredUILanguages(8, ctypes.byref(num), buf, ctypes.byref(size)):
                    return [x for x in buf[:size.value].split("\0") if x]
        except (AttributeError, OSError, ValueError):
            pass
        return []
    if sys.platform == "darwin":
        import subprocess
        try:
            p = subprocess.run(["defaults", "read", "-g", "AppleLanguages"], stdin=subprocess.DEVNULL,
                               stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=10)
        except (OSError, subprocess.SubprocessError):
            return []
        text = p.stdout.decode("utf-8", "replace") if p.returncode == 0 else ""
        return re.findall(r'(?m)^\s*"?([A-Za-z]{2,3}(?:[-_][A-Za-z0-9]+)*)"?,?\s*$', text)
    return []


def system_languages(env=None, windows=None):
    """The user's languages without repeats. On Windows its display languages in the user's order, and the user
    locale only when there are none: the locale is the regional format (dates, numbers - "English (Europe)" is
    en-150, an English UI with German formats de-DE), not a language the user reads. Elsewhere the one the
    machine is set to first (system_language), then the others the user set up - LANGUAGE's list (`ru:en`), a
    Mac's AppleLanguages."""
    env = os.environ if env is None else env
    windows = os.name == "nt" if windows is None else windows
    own = _os_languages() if env is os.environ else []
    if windows and own:
        names = list(own)
    else:
        names = [system_language(env)] + (env.get("LANGUAGE") or "").split(":") + own
    out, seen = [], set()
    for x in names:
        x = str(x or "").strip()
        if x and x not in ("C", "POSIX") and not x.startswith("C.") and x.lower() not in seen:
            seen.add(x.lower())
            out.append(x)
    return out


OCR_MORE_PACKS = 3          # the packs beyond English that --setup fetches for the user's languages (a few MB each)
# The packs --setup fetches for everyone (2026-11-22): the languages with the most web text by Common Crawl's
# CC-MAIN-2026-43 (pages by their main language: eng 42.6 %, rus 6.3, deu 5.8, jpn 4.9, fra 4.8, spa 4.7, zho 4.4 -
# both of its scripts -, ita 2.6, por 2.5, ..., kor 0.9), Korean before Italian: English reads Italian at 1.3 % CER
# (0.5 with its pack) and Korean not at all. Then four scripts English reads as nothing, whose pack saves the most CER
# for its share of the web after those (ara 0.67 % of pages x 83 points, ell 0.51 x 83, tha 0.35 x 98, heb 0.26 x 82),
# 4.9 MB together. 27.4 MiB; osd.traineddata (10.1 MiB) tells a scanned page's script, and each page is read with its
# script's pack - never with all of them at once (5.2 s a page against 2.15 on the ten languages, and never better
# than the page's own pack: docs/ocr.md).
OCR_DEFAULT_PACKS = ("eng", "rus", "chi_sim", "chi_tra", "jpn", "kor", "deu", "fra", "spa", "por", "ara", "ell", "tha",
                     "heb") + (
    # and the vertical packs of the three (2026-11-23): Chinese, Japanese and Korean pages printed in columns read as
    # nothing with the horizontal ones (95-121 % CER on 27 real pages); 7.9 MB. And Fraktur (frk, 6.4 MB): German print
    # to the 1940s, read at 31.5 % CER with English and deu, 20.7 with it (17 real pages)
    "jpn_vert", "chi_tra_vert", "chi_sim_vert", "kor_vert", "frk")
OCR_SCRIPT_PACK = "osd"


def ocr_languages(env=None):
    """The languages --setup fetches OCR packs for: READ_PAGE_LANG's (`zh-TW`, `ja,en`) when it is set - the user's
    own word, as a read takes it (intl.user_langs) -, else the machine's (system_languages)."""
    env = os.environ if env is None else env
    named = [x.strip() for x in (env.get("READ_PAGE_LANG") or "").split(",") if x.strip()]
    return named or system_languages(env)


def ocr_default_packs(env=None):
    """The OCR packs --setup fetches whatever the user names: English, the packs of the user's own languages -
    READ_PAGE_LANG's, else the one the machine is set to and the others in the user's list (an English Windows with
    Russian in it gets rus), at most OCR_MORE_PACKS of them -, the rest of OCR_DEFAULT_PACKS, and osd for the script
    of a scan. `--setup --ocr-langs` (READ_PAGE_OCR_LANGS) names more."""
    packs = ["eng"]
    for name in ocr_languages(env):
        pack = ocr_pack_for(name)
        if pack and pack not in packs and len(packs) <= OCR_MORE_PACKS:
            packs.append(pack)
    return packs + [p for p in OCR_DEFAULT_PACKS if p not in packs] + [OCR_SCRIPT_PACK]


# ---------------------------------------------------------------- paths under a POSIX locale that is not UTF-8
# Under LC_ALL=zh_CN.GBK a name outside ASCII is GBK bytes on disk. The skill runs in Python's UTF-8
# mode (-X utf8: SKILL.md's command, its children, the environment's Python), where such bytes are a str with lone
# surrogates: every file call takes them back to the same bytes, but a library that takes a path as UTF-8 (PyMuPDF,
# tesserocr) cannot open it, a file of JSON cannot hold it, and the caller needs it in its own locale's letters.
_CODESET = []


def fs_codeset():
    """The code set of a POSIX locale whose file names are not UTF-8 ("gbk" under zh_CN.GBK); "" where they are
    UTF-8 - every current Linux and macOS - and on Windows, whose paths are wide characters."""
    if not _CODESET:
        cs = ""
        if os.name != "nt":
            try:
                import codecs
                import locale
                cs = codecs.lookup(locale.nl_langinfo(locale.CODESET) or "utf-8").name
            except (ImportError, AttributeError, LookupError, ValueError):
                cs = ""
            if cs in ("utf-8", "ascii"):        # ascii: the C locale, which Python itself takes for UTF-8
                cs = ""
        _CODESET.append(cs)
    return _CODESET[0]


def utf8_clean(p):
    """True when a library that takes a path as UTF-8 (PyMuPDF, tesserocr) opens `p`: on Windows (wide paths), an
    ASCII path, and one whose bytes on disk are its UTF-8. Under a POSIX locale of another code set a name outside
    ASCII is not: it is that code set's bytes."""
    p = str(p or "")
    if os.name == "nt" or p.isascii():
        return True
    try:
        return os.fsencode(p) == p.encode("utf-8")
    except UnicodeError:
        return False


def shown(p):
    """A path of this process's as the user's locale names it, for an answer or a manifest: under zh_CN.GBK the
    folder `资料`, not lone surrogates, which printed as `????` - and which no UTF-8 text holds: an answer naming such
    a folder stopped with an internal error. Bytes the locale does not read (a name in GBK under a UTF-8 locale) are
    marked as such (U+FFFD); any other path comes back as it is."""
    if not isinstance(p, str) or p.isascii():
        return p
    try:
        raw = os.fsencode(p)
    except UnicodeError:
        return p.encode("utf-8", "replace").decode("utf-8")
    cs = fs_codeset() or "utf-8"
    try:
        return raw.decode(cs)
    except (UnicodeError, LookupError):
        return raw.decode("utf-8", "replace")


def arg_text(s):
    """A command-line argument that is words, not a path - what `--from "text"` looks for, an address - as the user
    wrote it. Under a POSIX locale that is not UTF-8 (zh_CN.GBK) a parent writes the quote's `·` as the bytes A1 A4;
    Python's UTF-8 mode holds bytes it cannot read as lone surrogates, and no line holds those. An argument with lone
    surrogates goes back to its bytes and is read in the locale's code set (fs_codeset); one without them is text
    already - a harness writes UTF-8, as most do - and is never re-read (`shown` re-reads every non-ASCII string,
    which is right for a name from the disk and wrong for words); bytes the code set cannot read, and no code set,
    leave it as it is."""
    if not isinstance(s, str) or s.isascii() or not any("\udc80" <= c <= "\udcff" for c in s):
        return s
    cs = fs_codeset()
    if not cs:
        return s
    try:
        return s.encode(sys.getfilesystemencoding() or "utf-8", "surrogateescape").decode(cs)
    except (UnicodeError, LookupError):
        return s


def fs_path(s):
    """The other way: a path given as text - the `dir` of an answer, an MCP client's argument - as this process
    names it. It is taken only when it is there (a path that is there already, or none, comes back as it is): the
    text written in the locale's code set, then in UTF-8. A folder a process in UTF-8 mode made - the reader's child,
    which the MCP server always starts with -X utf8 - has its name's UTF-8 bytes, and `shown` names it by them
    when the code set does not read them: a server with no UTF-8 mode under zh_CN.GBK took that name back in GBK, a
    folder that is not there, and answered an empty text, then "dir is not a directory"."""
    cs = fs_codeset()
    if not cs or not isinstance(s, str) or s.isascii() or os.path.exists(s):
        return s
    for code in (cs, "utf-8"):
        try:
            t = os.fsdecode(s.encode(code))
        except (UnicodeError, LookupError):
            continue
        if os.path.exists(t):
            return t
    return s


def ascii_path(p):
    """`p` as an API that takes narrow characters opens it. tesserocr hands tesseract the path in the
    system's ANSI code page, so on Windows tessdata under a profile named in another alphabet (a local
    account `Иван`) fails to open - and the OCR is silently dead. Such a path goes by its 8.3 short
    name, which is ASCII; "" when it has none (the volume makes no short names, or the path is not
    there). Elsewhere a path comes back as it is when its bytes are its UTF-8, the way tesserocr hands it on, and is
    "" when they are not (a POSIX locale of another code set): such a folder is opened by its own
    name from its parent (tess_arg)."""
    p = str(p or "")
    if os.name != "nt":
        return p if utf8_clean(p) else ""
    if p.isascii():
        return p
    try:
        import ctypes
        get = ctypes.windll.kernel32.GetShortPathNameW
        get.restype = ctypes.c_uint32
        need = get(p, None, 0)
        if not need:
            return ""
        buf = ctypes.create_unicode_buffer(need + 1)
        got = get(p, buf, need + 1)
        short = buf.value if 0 < got <= need else ""
    except (AttributeError, OSError, ValueError):
        return ""
    return short if short.isascii() else ""


def tess_arg(td):
    """(the path tesserocr is given for the tessdata folder `td`, the working directory to give it from or None).
    `td` itself where it opens (ASCII; off Windows, a name whose bytes are its UTF-8) and its 8.3 short name where
    Windows has one. Where it has none - a volume that makes no short names: the D: of a CI runner, a dev drive; a
    folder named in GBK under a POSIX locale of that code set - the folder's own name, which is ASCII, from its parent
    (the process's working directory takes any path: only the argument is the trouble). ("", None) when none of
    that opens it: the folder's own name is outside ASCII."""
    short = ascii_path(td)
    if short or not td:
        return short or td, None
    parent, name = os.path.split(os.path.abspath(td))
    if name.isascii() and os.path.isdir(td):
        return name, parent
    return "", None


_CWD = threading.RLock()                 # the working directory is the whole process's: one mover at a time


class tess_dir(object):
    """`with ownenv.tess_dir(td) as path:` - hand `path` to tesserocr (get_languages, PyTessBaseAPI) and let it
    start inside the block. When the path is relative (tess_arg) the working directory is the folder's parent
    for the block only: tesseract reads its data when it starts, and the picture is read after. tesserocr
    opens a narrow path in the system's ANSI code page, so a tessdata folder under a profile named in another
    alphabet (a local account `Ivan`, in Cyrillic) was dead for OCR without a word; a
    runner's own volume made the short name the 2026-11-21 CI relied on impossible."""

    def __init__(self, td):
        self.td, self.old = td, None

    def __enter__(self):
        path, cwd = tess_arg(self.td)
        if cwd:
            _CWD.acquire()
            try:
                self.old = os.getcwd()
                os.chdir(cwd)
            except OSError:
                self.old = None
                _CWD.release()
                return ""
        return path

    def __exit__(self, *exc):
        if self.old is not None:
            try:
                os.chdir(self.old)
            except OSError:
                pass
            self.old = None
            _CWD.release()
        return False


# what to say when OCR cannot start for a path (the one fix that works: --setup would meet the same wall)
NONASCII_WHY = "its language data is in %s, a folder whose name has characters outside ASCII that OCR cannot open"
NONASCII_FIX = ("set READ_PAGE_HOME to a folder with an ASCII-only path (C:\\read-page, say: --setup makes a new one "
                "yours alone), then run readpage.py --setup there")


def ocr_fix(why):
    """The fix for an OCR that does not start, when its reason names one; '' otherwise."""
    return NONASCII_FIX if "outside ASCII" in str(why or "") else ""


def load(d=None):
    """setup.json: what --setup built and where; {} when there is none."""
    try:
        with open(os.path.join(d or home(), "setup.json"), encoding="utf-8") as fh:
            info = json.load(fh)
        return info if isinstance(info, dict) and info.get("schema") == STATE_SCHEMA else {}
    except (OSError, ValueError):
        return {}


def at(d, rel):
    """A path setup.json keeps relative to the folder."""
    return os.path.join(d, *str(rel).split("/")) if rel else ""


def _same(a, b):
    try:
        return os.path.normcase(os.path.realpath(a)) == os.path.normcase(os.path.realpath(b))
    except (OSError, ValueError):
        return False


def edits(a, b):
    """Letters to change, add, drop or swap to turn a into b (optimal string alignment)."""
    d = [[i + j if not (i and j) else 0 for j in range(len(b) + 1)] for i in range(len(a) + 1)]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] != b[j - 1]))
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                d[i][j] = min(d[i][j], d[i - 2][j - 2] + 1)
    return d[len(a)][len(b)]


def meant_setup(arg):
    """Whether this argument is --setup, or a flag readpage.py's typo_fixed (which runs only after the
    hop) will read as --setup: `--stup`, `--Setup`. --setup builds the environment from outside it - its
    worker, uv's pip fallback and the machine-Python fallback all use the Python they were started in."""
    a = str(arg)
    if not a.startswith("--"):
        return False
    body = a[2:].partition("=")[0].lower()
    return bool(body) and (body == "setup" or edits(body, "setup") <= (1 if len(body) <= 6 else 2))


def _skip():
    return "env" in set(x.strip() for x in os.environ.get("READ_PAGE_SKIP", "").split(","))


def _python_ok(py):
    """The environment's Python can start: its file is there, and so is the Python it was made
    from (a venv names it in pyvenv.cfg; --setup's own, inside the folder)."""
    if not py or not os.path.isfile(py):
        return False
    cfg = os.path.join(os.path.dirname(os.path.dirname(py)), "pyvenv.cfg")
    try:
        with open(cfg, encoding="utf-8") as fh:
            for line in fh:
                k, _, v = line.partition("=")
                if k.strip() == "home" and v.strip():
                    base = v.strip()
                    return any(os.path.isfile(os.path.join(base, n))
                               for n in ("python.exe", "python3", "python"))
    except OSError:
        return False
    return True


def status():
    """What use() found: the folder, whether this run is in the environment, and why not."""
    return dict(_STATUS)


def python_name(exe):
    """A Python as a command line names it - the interpreter of an answer's next: line (readpage.agent_python): the
    file's name without .exe (python, python3, python3.12, py, pypy3), pythonw as python (it has no console to print
    to); "python" for anything else - no name, a host program's, a name a shell would split."""
    name = os.path.basename(str(exe or "").replace("\\", "/"))
    if name.lower().endswith(".exe"):
        name = name[:-4]
    if re.match(r"(?i)pythonw", name):
        name = name[:6] + name[7:]
    return name if re.match(r"(?i)py[A-Za-z0-9._+-]*$", name) else "python"


# a path a command line holds as it is, with no quotes, in bash, sh, cmd and both PowerShells: letters, digits and . _
# / : + - alone (cmd splits at , ; = and a space, PowerShell reads ( ) { } @ $, bash ( ) & ; * ? [ ~ and more)
PLAIN_PATH = re.compile(r"^(?:[A-Za-z]:)?/[\w./:+-]*$")
# a handed command (READ_PAGE_PYTHON_NAME): a name, a plain path, `py -X.Y`, or "-" for none
HANDED = re.compile(r"^(?:-|py -\d+(?:\.\d+)?|py[\w.+-]*|(?:[A-Za-z]:)?/[\w./:+-]+)$")


def _same_file(a, b):
    def norm(p):
        p = os.path.realpath(p)
        head, tail = os.path.split(p)
        if tail.lower().startswith("pythonw"):              # pythonw is python's twin, which the name reaches
            tail = tail[:6] + tail[7:]
        return os.path.normcase(os.path.join(head, tail))
    try:
        return norm(a) == norm(b)
    except (OSError, ValueError):
        return False


def python_command(exe):
    """The interpreter as the command under an answer's next: names it (readpage.agent_python), so that every shell
    reaches this very interpreter: its name (python_name) when that name, looked up on PATH as a shell does, is this
    interpreter's file; else its absolute path, in forward slashes, when it needs no quotes (PLAIN_PATH); else on
    Windows `py -X.Y` when the py launcher is on PATH; else "" - the answer then gives the words. The name alone, as
    until 2026-11-28, said `python` after a read started with `py -3.13` - python.org's installer puts py on PATH
    and leaves `python` to the Store's alias, which answered "Python was not found" in every shell.
    An interpreter of no known file: "python"."""
    exe = str(exe or "")
    if not exe:
        return "python"
    name = python_name(exe)
    found = find_program(name)
    if found and _same_file(found, exe):
        return name
    path = os.path.abspath(exe)
    path = path.replace("\\", "/") if os.name == "nt" else path
    if PLAIN_PATH.match(path):
        return path
    if os.name == "nt" and find_program("py"):
        return "py -%d.%d" % sys.version_info[:2]
    return ""


def use(script, argv):
    """Go on under the environment's Python when there is one and this is not it (POSIX: exec;
    Windows: a child with the same arguments, our console and exit code, which ends with us).
    In it, its tools come first. Returns when this process is the one to read."""
    d = home()
    _STATUS.update(home=d, used=False, why="")
    if _skip():
        _STATUS["why"] = "READ_PAGE_SKIP=env"
        return
    info = load(d)
    if not info.get("python"):
        _STATUS["why"] = "not set up"
        return
    py = at(d, info["python"])
    if _same(sys.prefix, at(d, info.get("env"))):
        hs = os.environ.pop("READ_PAGE_HANDSHAKE", "")      # first of all: the first process learns that we started
        if hs:
            try:
                os.unlink(hs)
            except OSError:
                pass
        _tools(d, info)
        _STATUS["used"] = True
        return
    if not _python_ok(py):
        _STATUS["why"] = "its Python is missing: run --setup again"
        return
    if any(meant_setup(a) for a in (argv[:argv.index("--")] if "--" in argv else argv)):
        # (after `--` stands the address, never a flag: the MCP server puts it there)
        _STATUS["why"] = "--setup works from outside it"
        return
    if os.environ.get("READ_PAGE_ENV_CHILD"):
        _STATUS["why"] = "a child of it, yet another Python"       # never a loop
        return
    # The environment is entered by running again under its Python. Not a venv of the caller's: the pinned engines
    # need 3.11 or newer, and a venv dies with its base. Not its packages on sys.path: the caller's would mix in.
    # -E: the caller's PYTHONPATH and PYTHONHOME stay out of our engines; -B keeps the one wish of
    # theirs -E would drop (PYTHONDONTWRITEBYTECODE: no .pyc anywhere)
    cmd = [py, "-E"] + (["-B"] if sys.dont_write_bytecode or os.environ.get("PYTHONDONTWRITEBYTECODE") else []) \
        + ["-X", "utf8", os.path.abspath(script)] + [str(a) for a in argv]
    os.environ["READ_PAGE_ENV_CHILD"] = "1"
    # the interpreter the agent started the skill with, as a shell reaches it from the agent's PATH (python_command,
    # here, before the environment's tools come first on it): the answer's next: line repeats it, "-" for none
    os.environ.setdefault("READ_PAGE_PYTHON_NAME", python_command(sys.executable) or "-")
    for f in (sys.stdout, sys.stderr):
        try:
            f.flush()
        except (AttributeError, OSError, ValueError):
            pass
    once = _started_once(d, info)
    if os.name != "nt" and once:
        try:
            os.execv(py, cmd)
        except OSError as e:
            os.environ.pop("READ_PAGE_ENV_CHILD", None)
            _STATUS["why"] = "its Python did not start: %s" % e
            return
    # A child, which can be asked how it went: on Windows always (it has no exec), on POSIX until one run
    # of this build has started and reached its first line (exec leaves nothing to fall back from). The
    # child removes a file we made before it does anything else; one that is still there when the child
    # has ended never got as far - an antivirus took a DLL, the standard library or the disk is damaged
    # (the read was then empty with the interpreter's own exit code, which SKILL.md calls a wrong call).
    marker = _handshake_file()
    rc = _child(cmd)
    if rc is None or (marker and os.path.exists(marker)):
        if marker:
            try:
                os.unlink(marker)
            except OSError:
                pass
        os.environ.pop("READ_PAGE_ENV_CHILD", None)
        os.environ.pop("READ_PAGE_HANDSHAKE", None)
        _STATUS["failed"] = True
        _STATUS["why"] = ("its Python did not start" if rc is None else
                          "its Python started and ended (exit code %s) before it reached the read - an antivirus "
                          "or a damaged install may keep it from running: this read runs in the machine's Python; "
                          "READ_PAGE_SKIP=env skips the environment, `readpage.py --setup` repairs it"
                          % (rc - 0x100000000 if rc > 0x7FFFFFFF else rc))
        return
    if os.name != "nt":
        _mark_started(d, info)
    os._exit(_exit_code(rc))                                  # an NTSTATUS code stays what it was


def _exit_code(rc):
    """A child's code as os._exit takes it: NTSTATUS as it was, a signal as the shell shows it."""
    if rc > 0x7FFFFFFF:
        return rc - 0x100000000
    return 128 - rc if rc < 0 else rc


def _handshake_file():
    """A file for the child to remove first thing (READ_PAGE_HANDSHAKE names it); '' where one cannot be
    made - then nobody asks, and the read goes on as it always did."""
    base = os.environ.get("TMPDIR") or os.environ.get("TEMP") or os.environ.get("TMP") or "/tmp"
    # a name of its own, made new: by the pid alone, in a shared /tmp, another user's file of that name made in advance
    # was opened, the child could not remove it (the sticky bit), and a read that worked was taken for a start that
    # failed - and run again in the machine's Python
    path = os.path.join(base, "read-page-start-%d-%s" % (os.getpid(), os.urandom(6).hex()))
    try:
        os.close(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o600))
    except OSError:
        return ""
    os.environ["READ_PAGE_HANDSHAKE"] = path
    return path


def _start_key(info):
    return "%s|%s" % (info.get("env"), info.get("built"))


def _started_once(d, info):
    """POSIX: a run of this very build (setup.json's) has started in the environment's Python and reached its
    first line, so exec is safe from now on. Windows has no exec: always the child."""
    if os.name == "nt":
        return False
    try:
        with open(os.path.join(d, "setup.started"), encoding="utf-8") as fh:
            return fh.read().strip() == _start_key(info)
    except OSError:
        return False


def _mark_started(d, info):
    try:
        with open(os.path.join(d, "setup.started"), "w", encoding="utf-8") as fh:
            fh.write(_start_key(info) + "\n")
    except OSError:
        pass


_JOB = []


def _child(cmd):
    """Windows has no exec (POSIX: not before one start has been seen): run the child on our console and
    wait. We go into a job that closes with us first, so that everything below is born inside it: a
    harness that kills only this process does not leave the read, or what the read started, running.
    (The child put in the job after it started was late for a venv's launcher: it had already put the
    real Python in a job of its own, and that one's children were in none that ended with us.)
    A job around us nests: ours goes inside it. Where we cannot go into a job at all,
    the child is put in one after it started, as it was."""
    import subprocess
    if os.name == "nt":
        mine = _kill_with_us()
    try:
        p = subprocess.Popen(cmd)
    except OSError:
        return None
    if os.name == "nt":
        if not mine:
            _kill_with_us(p)
    else:
        import signal                         # no exec for this first run: what ends us ends the child too
        for name in ("SIGTERM", "SIGHUP"):
            try:
                signal.signal(getattr(signal, name), lambda sig, _f, p=p: p.send_signal(sig))
            except (AttributeError, ValueError, OSError):
                pass
    while True:
        try:
            return p.wait()
        except KeyboardInterrupt:            # the console sent it to the child too; it ends itself
            continue


def _job_api():
    """kernel32 with the job calls typed, and the limit structures: (k32, Extended) - or raises."""
    import ctypes
    from ctypes import wintypes
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.CreateJobObjectW.restype = wintypes.HANDLE
    k32.CreateJobObjectW.argtypes = [ctypes.c_void_p, wintypes.LPCWSTR]
    k32.SetInformationJobObject.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
    k32.QueryInformationJobObject.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD,
                                              ctypes.c_void_p]
    k32.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
    k32.IsProcessInJob.argtypes = [wintypes.HANDLE, wintypes.HANDLE, ctypes.POINTER(wintypes.BOOL)]
    k32.GetCurrentProcess.restype = wintypes.HANDLE
    k32.CloseHandle.argtypes = [wintypes.HANDLE]

    class Basic(ctypes.Structure):
        _fields_ = [("PerProcessUserTimeLimit", ctypes.c_int64), ("PerJobUserTimeLimit", ctypes.c_int64),
                    ("LimitFlags", wintypes.DWORD), ("MinimumWorkingSetSize", ctypes.c_size_t),
                    ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", wintypes.DWORD),
                    ("Affinity", ctypes.c_size_t), ("PriorityClass", wintypes.DWORD),
                    ("SchedulingClass", wintypes.DWORD)]

    class Extended(ctypes.Structure):
        _fields_ = [("BasicLimitInformation", Basic), ("IoInfo", ctypes.c_uint64 * 6),
                    ("ProcessMemoryLimit", ctypes.c_size_t), ("JobMemoryLimit", ctypes.c_size_t),
                    ("PeakProcessMemoryUsed", ctypes.c_size_t), ("PeakJobMemoryUsed", ctypes.c_size_t)]
    return k32, Extended


def _kill_with_us(p=None):
    """A job that closes with us (kill on close; breakaway allowed, for what must outlive a read) and
    the process in it: p, or this one. True when the process is in it."""
    try:
        k32, Extended = _job_api()
        job = k32.CreateJobObjectW(None, None)
        if not job:
            return False
        info = Extended()
        info.BasicLimitInformation.LimitFlags = 0x2000 | 0x800    # kill on close; breakaway allowed
        import ctypes
        k32.SetInformationJobObject(job, 9, ctypes.byref(info), ctypes.sizeof(info))
        if not k32.AssignProcessToJobObject(job, k32.GetCurrentProcess() if p is None else int(p._handle)):
            k32.CloseHandle(job)             # e.g. a job above that cannot nest this one
            return False
        _JOB.append(job)                     # closed by Windows when we end: the job goes with it
        return True
    except Exception:                                          # noqa: BLE001
        return False


def job_ends_us():
    """Windows: whether the job this process is directly in ends everything started in it when it closes
    and lets nothing leave it (kill on close, no breakaway) - how a harness that runs each command in a
    job can keep a command from leaving work behind. Only the job it is directly in: a venv's python.exe
    runs its interpreter in a job of its own (kill on close, silent breakaway), nested in the harness's,
    and that is all such an interpreter sees of it - breakaway_job_ends_us asks a process that has left
    it."""
    if os.name != "nt":
        return False
    try:
        import ctypes
        from ctypes import wintypes
        k32, Extended = _job_api()
        inside = wintypes.BOOL(0)
        if not k32.IsProcessInJob(k32.GetCurrentProcess(), None, ctypes.byref(inside)) or not inside.value:
            return False
        info = Extended()
        if not k32.QueryInformationJobObject(None, 9, ctypes.byref(info), ctypes.sizeof(info), None):
            return False
        flags = info.BasicLimitInformation.LimitFlags
        return bool(flags & 0x2000) and not flags & (0x800 | 0x1000)   # kill on close; no (silent) breakaway
    except Exception:                                          # noqa: BLE001
        return False


def _probe_argv():
    """The child breakaway_job_ends_us runs. -I ignores the caller's PYTHONDONTWRITEBYTECODE, so -B says it
    again: a .pyc of ownenv beside the scripts is what the skill keeps out of its folder."""
    py = getattr(sys, "_base_executable", None) or sys.executable
    code = ("import sys; sys.path.insert(0, %r); import ownenv; sys.stdout.write('1' if ownenv.job_ends_us() else '0')"
            % os.path.dirname(os.path.abspath(__file__)))
    return [py, "-B", "-I", "-S", "-c", code]


def breakaway_job_ends_us():
    """Windows: whether work started apart from this process (CREATE_BREAKAWAY_FROM_JOB) ends with the
    command that started it. A process that breaks away leaves every job that lets it - ours, a venv
    launcher's - and stops in the first that does not (the harness's), so a small child of this kind,
    asked what job it landed in (job_ends_us), tells what detached work will meet. It is run by the base
    Python, never a venv's python.exe: that would wrap it in a launcher job again, and the child would
    read that one. Where the breakaway is refused (the job we are in lets nothing leave), the work stays
    where we are, and what we read ourselves is what it will meet."""
    if os.name != "nt":
        return False
    import subprocess
    try:
        p = subprocess.run(_probe_argv(), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                           stderr=subprocess.DEVNULL, timeout=30,
                           creationflags=0x08000000 | 0x00000200 | 0x01000000)   # no window, own group, breakaway
        got = p.stdout.strip()
        if p.returncode == 0 and got in (b"0", b"1"):
            return got == b"1"
    except (OSError, subprocess.SubprocessError):
        pass
    return job_ends_us()


def _tools(d, info):
    """Inside the environment: its programs before the machine's, its browsers and OCR data."""
    env = at(d, info.get("env"))
    add = [os.path.join(env, "Scripts" if os.name == "nt" else "bin")]
    if info.get("node_bin"):                     # (an environment of before 2026-11-21 named a pandoc too)
        add.append(os.path.dirname(at(d, info["node_bin"])))
    if info.get("npm_bin"):                      # defuddle's command, as `npm ci` of the skill's lock puts it
        add.append(at(d, info["npm_bin"]))
    if info.get("npm"):                          # ... and as `npm install -g` did, before that lock
        npm = at(d, info["npm"])
        add.append(npm if os.name == "nt" else os.path.join(npm, "bin"))
    have = os.environ.get("PATH", "").split(os.pathsep) if os.environ.get("PATH") else []
    seen = set(os.path.normcase(p) for p in have)
    new = [p for p in add if p and os.path.isdir(p) and os.path.normcase(p) not in seen]
    if new:
        os.environ["PATH"] = os.pathsep.join(new + have)
    os.environ["PLAYWRIGHT_BROWSERS_PATH"] = at(d, info.get("browsers") or "browsers")
    td = at(d, info.get("tessdata") or "tessdata")
    if not os.environ.get("READ_PAGE_TESSDATA") and os.path.isdir(td):
        os.environ["READ_PAGE_TESSDATA"] = td
    # READ_PAGE_OCR_LANGS stays the user's: the packs --setup fetched are what each page's own are chosen from
    # (readpage._ocr_plan), and named in it they would read every page with all of them at once
    os.environ["READ_PAGE_ENV"] = d


# ---------------------------------------------------------------- what --setup gives here
def machine():
    """x64, arm64, x86, armv7l... - the CPU our Python runs on."""
    import platform
    m = (platform.machine() or "").lower()
    return {"amd64": "x64", "x86_64": "x64", "x64": "x64", "arm64": "arm64", "aarch64": "arm64",
            "i386": "x86", "i686": "x86", "x86": "x86"}.get(m, m)


def musl():
    if not sys.platform.startswith("linux"):
        return False
    try:
        return any(n.startswith("ld-musl") for n in os.listdir("/lib"))
    except OSError:
        return False


def mac_version():
    import platform
    try:
        return tuple(int(x) for x in platform.mac_ver()[0].split(".")[:2])
    except ValueError:
        return (0,)


def platform_name():
    """This machine, as a sentence says what it lacks: "musl Linux on arm64", "Windows on ARM", "macOS 14.7 on x64"."""
    m = machine()
    if os.name == "nt":
        return "Windows on ARM" if m == "arm64" else "Windows on %s" % m
    if sys.platform == "darwin":
        return "macOS %s on %s" % (".".join(str(x) for x in mac_version()), m)
    return "%sLinux on %s" % ("musl " if musl() else "", m)


def linux_family(text=None):
    """The package manager of this Linux by its /etc/os-release (ID and ID_LIKE, or `text`): apk, apt, dnf,
    zypper or pacman; '' when it is none of those."""
    if text is None:
        try:
            with open("/etc/os-release", encoding="utf-8") as fh:
                text = fh.read()
        except OSError:
            return ""
    ids = set()
    for ln in text.splitlines():
        k, _, v = ln.partition("=")
        if k.strip() in ("ID", "ID_LIKE"):
            ids.update(v.strip().strip("\"'").lower().split())
    for fam, names in (("apk", ("alpine",)), ("apt", ("debian", "ubuntu")),
                       ("dnf", ("fedora", "rhel", "centos", "rocky", "almalinux", "amzn")),
                       ("zypper", ("suse", "opensuse", "sles")), ("pacman", ("arch", "manjaro"))):
        if ids & set(names):
            return fam
    return ""


def sudo():
    """'sudo ' for a user; '' for root, whose container has no sudo and needs none."""
    try:
        return "" if os.geteuid() == 0 else "sudo "
    except AttributeError:                       # Windows
        return "sudo "


# what the machine's own package manager calls each tool (winget / brew / a Linux family's packages)
_SYSTEM = {"curl": ("winget install --id cURL.cURL", "brew install curl", {}, "curl"),
           "chromium": ("winget install --id Google.Chrome", "brew install --cask google-chrome", {}, "chromium"),
           "poppler": ("winget install --id oschwartz10612.Poppler", "brew install poppler",
                       {"pacman": "poppler", "zypper": "poppler-tools"}, "poppler-utils"),
           "tesseract": ("winget install --id UB-Mannheim.TesseractOCR", "brew install tesseract",
                         {"apt": "tesseract-ocr", "apk": "tesseract-ocr"}, "tesseract"),
           "lynx": ("choco install lynx", "brew install lynx", {}, "lynx")}
_INSTALL = {"apt": "apt install", "apk": "apk add", "dnf": "dnf install", "zypper": "zypper install",
            "pacman": "pacman -S"}


def system_install(what, family=None, root=None):
    """The command a user of *this* machine types to get `what` (curl, chromium, poppler, tesseract, lynx) from
    its own package manager: winget or choco on Windows, brew on macOS, and on a Linux the one its os-release
    names (apt where it is unknown) - without `sudo` for root, which a container has none of."""
    win, mac, names, default = _SYSTEM[what]
    if os.name == "nt":
        return win
    if sys.platform == "darwin":
        return mac
    fam = (linux_family() if family is None else family) or "apt"
    pre = (sudo() if root is None else ("" if root else "sudo "))
    if fam == "apt" and what == "chromium":
        return "%sapt install chromium-browser  (or %ssnap install chromium)" % (pre, pre)
    return "%s%s %s" % (pre, _INSTALL[fam], names.get(fam, default))


def ocr_here():
    """tesserocr 2.13 carries tesseract 5.5.4 in its wheels for these, and only these."""
    m = machine()
    if os.name == "nt":
        return m == "x64"
    if sys.platform == "darwin":
        return mac_version() >= (15,)
    return m == "x64" or (m == "arm64" and not musl())


def gives(name):
    """Whether --setup installs this engine on this machine: the fix the setup report and the
    answers name. curl, lynx and pdftotext are the machine's own (pymupdf does pdftotext's work)."""
    if name in ("curl", "lynx", "pdftotext"):
        return False
    if name in ("tesseract", "ocr", "ocr-langs", "ocr-language"):
        return ocr_here()
    return True


def problem(name):
    """What the last --setup could not do for this engine, with the command that would: or ''."""
    for p in load().get("problems") or []:
        if isinstance(p, dict) and p.get("part") == name and p.get("fix"):
            return p["fix"]
    return ""


def fix(name, default):
    """The one line that would give this engine here."""
    return problem(name) or ("readpage.py --setup" if gives(name) else default)


# ---------------------------------------------------------------- the browser's sandbox on Linux
# Chromium walls a page's process off by user namespaces, or, where the system refuses it those, by a setuid helper of
# root's that an installed browser brings: these. Their interface has stood since 2012, so one version's serves a browser
# of another (each was tried with a newer browser of ours, 2026-12-31). Fedora's is not setuid, openSUSE's has none
SANDBOX_HELPERS = (
    "/opt/google/chrome/chrome-sandbox",
    "/snap/chromium/current/usr/lib/chromium-browser/chrome-sandbox",
    "/usr/lib/chromium/chrome-sandbox",                               # Debian's chromium-sandbox, Arch's chromium
    "/opt/microsoft/msedge/msedge-sandbox",
    "/opt/brave.com/brave/chrome-sandbox",
    "/opt/vivaldi/vivaldi-sandbox",
    "/usr/lib/x86_64-linux-gnu/opera-stable/opera_sandbox",
    "/opt/yandex/browser/yandex_browser-sandbox")
_HELPER_NEEDS = 1 << 6 | 1 << 7 | 1 << 18 | 1 << 21     # CAP_SETGID, CAP_SETUID, CAP_SYS_CHROOT, CAP_SYS_ADMIN


def _told(path):
    """What the kernel says in a file of /proc, '' where it says nothing."""
    try:
        with open(path, encoding="ascii", errors="replace") as fh:
            return fh.read().strip("\0\n ")
    except OSError:
        return ""


def helper_rights():
    """What a helper gets of root's rights when this process starts it: (whether it gets any: none under no-new-privileges,
    as in a systemd unit or under bubblewrap; whether all it needs are there to be had: not in a container)."""
    said = dict(re.findall(r"(?m)^(NoNewPrivs|CapBnd):\s*([0-9a-f]+)", _told("/proc/self/status")))
    return said.get("NoNewPrivs", "0") == "0", int(said.get("CapBnd", "0"), 16) & _HELPER_NEEDS == _HELPER_NEEDS


def _root_alone(path):
    """The file behind `path` when it is a setuid program of root's that everyone may run, and neither it nor a folder
    above it can be written to by anyone else; else ''."""
    try:
        path = at = os.path.realpath(path)
        st = os.lstat(path)
        if not (stat.S_ISREG(st.st_mode) and st.st_mode & stat.S_ISUID and st.st_mode & stat.S_IXOTH) \
                or os.statvfs(path).f_flag & os.ST_NOSUID:
            return ""
        while st.st_uid == 0 and not st.st_mode & (stat.S_IWGRP | stat.S_IWOTH):
            if at == os.path.dirname(at):
                return path
            at = os.path.dirname(at)
            st = os.lstat(at)
    except OSError:
        pass
    return ""


def installed_helper():
    """The first sandbox helper of an installed browser that is fit to be started, '' for none."""
    return next((real for real in map(_root_alone, SANDBOX_HELPERS) if real), "")


def sandbox_helper(exe):
    """The helper of an installed browser that can wall off the pages of the browser `exe`, '' for none. Chromium takes
    one from CHROME_DEVEL_SANDBOX if `exe` is the user's own file; a value the user has set there stands, even an empty one."""
    if not sys.platform.startswith("linux") or os.geteuid() == 0 or "CHROME_DEVEL_SANDBOX" in os.environ:
        return ""
    try:
        if os.stat(exe).st_uid != os.getuid() or helper_rights() != (True, True):
            return ""
    except OSError:
        return ""
    return installed_helper()


def userns_refused():
    """What keeps a program of the user's from making user namespaces, as far as the system tells: "off" (every program's),
    "apparmor" (one's without a profile that allows them; ours has none unless the user gave it one), else ''. Asked of
    this process's own label: what an app with such a profile starts (a terminal in VS Code) is let too. In a container
    the rule is its host's, and not the only one."""
    if not sys.platform.startswith("linux"):
        return ""
    if "0" in (_told("/proc/sys/user/max_user_namespaces"), _told("/proc/sys/kernel/unprivileged_userns_clone")):
        return "off"
    if (_told("/proc/sys/kernel/apparmor_restrict_unprivileged_userns") == "1"
            and _told("/proc/self/attr/current") == "unconfined" and helper_rights()[1]):
        return "apparmor"
    return ""


def sandbox_profile(exe):
    """(the folder of the browsers that `exe` is one of, the commands that give them an AppArmor profile, the ones that
    take it back). `exe` is Playwright's download, <folder>/chromium_headless_shell-1260/chrome-headless-shell-linux64/
    <program>: the profile leaves the number open, for it goes up with every version."""
    from shlex import quote
    folder = os.path.realpath(exe)
    for _ in range(3):
        folder = os.path.dirname(folder)
    path = re.sub(r'([\\"*?\[\]{}^@])', r"\\\1", folder) + "/chromium*/*/{chrome,chrome-headless-shell,headless_shell}"
    lines = ("abi <abi/4.0>,", "include <tunables/global>",
             'profile read-page-browser "%s" flags=(unconfined) {' % path, "  userns,", "}")
    where = "/etc/apparmor.d/read-page-browser"
    return (folder,
            ["printf '%%s\\n' %s | sudo tee %s" % (" ".join(quote(ln) for ln in lines), where),
             "sudo apparmor_parser -r %s" % where],
            ["sudo apparmor_parser -R %s" % where, "sudo rm %s" % where])


YTDLP_EVERY_DAYS = 3                 # how often a video read looks for a newer yt-dlp
YTDLP_RETRY_HOURS = 1                # ... and how long after a look that failed (offline, a mirror down)


def refresh_ytdlp(every_days=YTDLP_EVERY_DAYS):
    """yt-dlp is the one engine that is not pinned: a video read in the environment looks for a
    newer one every few days - in a process of its own that nothing waits for, never inside the
    read. True when one was started. READ_PAGE_SKIP=update turns it off; --setup updates it too."""
    if not _STATUS.get("used") or "update" in set(
            x.strip() for x in os.environ.get("READ_PAGE_SKIP", "").split(",")):
        return False
    d = _STATUS.get("home") or home()
    import time
    try:
        if time.time() - os.path.getmtime(os.path.join(d, "ytdlp.stamp")) < every_days * 86400:
            return False
    except OSError:
        pass                                     # never looked: look now
    try:
        if time.time() - os.path.getmtime(os.path.join(d, "ytdlp.failed")) < YTDLP_RETRY_HOURS * 3600:
            return False                         # the last look failed a moment ago: not again at once
    except OSError:
        pass
    try:
        import envsetup
        # the stamp is the updater's, touched after an update that worked; what keeps the reads of
        # this minute from starting a second one is its lock: an update or a --setup at work holds one
        if envsetup._locked(os.path.join(d, "ytdlp.lock")) or envsetup._locked(os.path.join(d, "setup.lock")):
            return False
        return bool(envsetup.ytdlp_background(d))
    except Exception:                            # noqa: BLE001  (an update that cannot start is no read's failure)
        return False


def setup(script, skill_version):
    """readpage.py --setup (envsetup.py does the work)."""
    import envsetup
    return envsetup.setup(script, skill_version)
