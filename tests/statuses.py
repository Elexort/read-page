"""Honest statuses. No network. The browser's error page is in browser_live.py.

    python -X utf8 tests/statuses.py

Every check reads the manifest and the files of a run. A status is a promise: `ok` only when some
tier got a successful answer, a wall is `blocked` in any of twenty languages, and an article that
merely talks about walls stays `ok`.
"""
import base64
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
import time
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import advsrv                                                # noqa: E402
from harness import PUBLIC, SCRIPT, Checks, run_read, mkdtemp         # noqa: E402

check = Checks()
H = {"Content-Type": "text/html; charset=utf-8"}
LONG_EN = ("Reading pages reliably is harder than it looks, because servers lie about what they "
           "send and scripts change what a reader sees after the first paint. ") * 30


def page(title, body):
    return ("<!doctype html><html><head><meta charset='utf-8'><title>%s</title></head><body>%s</body></html>"
            % (title, body)).encode("utf-8")


def status(r):
    return r.manifest.get("status")


def reason(r):
    return str((r.manifest.get("signals") or {}).get("status_reason") or "")


# one wall phrase per language, as the walls write it, and a sentence of ordinary prose around it
WALLS = {
    "en": ("Verify you are human", "Sites sometimes ask a visitor to verify you are human before they show a page."),
    "ru": ("Подтвердите, что вы человек", "Иногда сайт просит: подтвердите, что вы человек, и только потом показывает текст."),
    "uk": ("Підтвердьте, що ви людина", "Іноді сайт просить: підтвердьте, що ви людина, і лише потім показує текст."),
    "de": ("Bestätigen Sie, dass Sie ein Mensch sind", "Manche Seiten verlangen: Bestätigen Sie, dass Sie ein Mensch sind, bevor sie den Text zeigen."),
    "fr": ("Vérifiez que vous êtes humain", "Certains sites demandent : vérifiez que vous êtes humain, puis affichent la page."),
    "es": ("Verifica que eres humano", "Algunos sitios piden: verifica que eres humano, y luego muestran la página."),
    "pt": ("Verifique se você é humano", "Alguns sites pedem: verifique se você é humano, e depois mostram a página."),
    "it": ("Verifica di essere umano", "Alcuni siti chiedono: verifica di essere umano, e poi mostrano la pagina."),
    "nl": ("Bevestig dat u een mens bent", "Sommige sites vragen: bevestig dat u een mens bent, en tonen dan de pagina."),
    "pl": ("Potwierdź, że jesteś człowiekiem", "Niektóre strony proszą: potwierdź, że jesteś człowiekiem, a potem pokazują tekst."),
    "cs": ("Ověřte, že jste člověk", "Některé stránky žádají: ověřte, že jste člověk, a teprve potom ukážou text."),
    "tr": ("İnsan olduğunuzu doğrulayın", "Bazı siteler önce insan olduğunuzu doğrulayın der, sonra sayfayı gösterir."),
    "sv": ("Bekräfta att du är människa", "Vissa sajter ber dig: bekräfta att du är människa, och visar sedan sidan."),
    "ja": ("人間であることを確認してください", "サイトによっては、人間であることを確認してくださいと表示してからページを見せる。"),
    "zh": ("确认您是真人", "有些网站会先要求确认您是真人，然后才显示页面内容。"),
    "ko": ("사람인지 확인하십시오", "어떤 사이트는 먼저 사람인지 확인하십시오라고 요청한 뒤 페이지를 보여 준다."),
    "ar": ("تحقق من أنك إنسان", "تطلب بعض المواقع أولاً: تحقق من أنك إنسان، ثم تعرض الصفحة."),
    "hi": ("सत्यापित करें कि आप इंसान हैं", "कुछ साइटें पहले कहती हैं कि सत्यापित करें कि आप इंसान हैं, फिर पेज दिखाती हैं।"),
    "id": ("Verifikasi bahwa Anda manusia", "Beberapa situs meminta: verifikasi bahwa Anda manusia, lalu menampilkan halaman."),
    "vi": ("Xác minh bạn là con người", "Một số trang yêu cầu: xác minh bạn là con người, rồi mới hiển thị trang."),
}
FILLER = {lang: (sentence + " ") * 3 for lang, (_, sentence) in WALLS.items()}


class Flip:
    """Answers `first` while `failing` is set, then `then`: a failure that must not stay in the
    cache. A switch, not a counter: one run may make several requests (fingerprints, plain curl)."""

    def __init__(self, first, then):
        self.first, self.then, self.failing = first, then, True

    def __call__(self, h):
        if self.failing and self.first == "drop":
            h.close_connection = True
            h.connection.close()
            return
        code, body = (self.first if self.failing else self.then)
        h.send_response(code)
        h.send_header("Content-Type", "text/html; charset=utf-8")
        h.send_header("Content-Length", str(len(body)))
        h.send_header("Connection", "close")
        h.end_headers()
        h.wfile.write(body)
        h.close_connection = True


def hn(h):
    """Hacker News in 2026: 419 to a browser fingerprint, the page to a plain client."""
    plain = "read-page" in (h.headers.get("User-Agent") or "")
    body = page("Hacker News", "<article><h1>Hacker News</h1><p>HN-MARKER " + LONG_EN + "</p></article>") \
        if plain else b"Sorry."
    h.send_response(200 if plain else 419)
    h.send_header("Content-Type", "text/html; charset=utf-8")
    h.send_header("Content-Length", str(len(body)))
    h.send_header("Connection", "close")
    h.end_headers()
    h.wfile.write(body)
    h.close_connection = True


def stub_cut(h):
    """A promise of 5 000 bytes and two words, then the connection dies."""
    h.send_response(200)
    h.send_header("Content-Type", "text/html; charset=utf-8")
    h.send_header("Content-Length", "5000")
    h.end_headers()
    h.wfile.write(b"<html><body><p>Hello there")
    h.wfile.flush()
    h.close_connection = True


PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAoAAAAKCAIAAAACUFjqAAAAEklEQVR4nGP8z8DAwMDAwMAAAAwGAgH/pVPoAAAAAElFTkSuQmCC")
BIG_DATA = "data:image/png;base64," + base64.b64encode(PNG + os.urandom(60000)).decode()

# scripts that a site's guard puts on every page of it, not on its wall alone, as they stood on saved pages (2026-12-30);
# the list of domains is a line that AWS's documentation has a site write
GUARDS = {
    "cf": "<script src='/cdn-cgi/challenge-platform/scripts/jsd/main.js'></script><script src='/cdn-cgi/challenge-platform/"
          "scripts/precursor/main.js'></script><script src='/cdn-cgi/challenge-platform/h/g/scripts/jsd/8b1c/main.js'></script>",
    "aws": "<script>window.awsWafCookieDomainList = ['.example.org']</script><script src='https://de5282c3ca0c.edge.sdk."
           "awswaf.com/de5282c3ca0c/526cf06acb0d/challenge.js' defer></script>",
    "imperva": "<script src='/_Incapsula_Resource?SWJIYLWA=719d34d31c8e3a6e6fffd425f7e032f3'></script>"}

s = advsrv.start()
r_ = s.public.routes
r_.update({
    "/stub-cut": stub_cut,
    "/400": (400, H, page("Bad Request", "<h1>Bad Request</h1><p>" + LONG_EN[:400] + "</p>")),
    "/401": (401, H, page("Unauthorized", "<h1>Unauthorized</h1><p>" + LONG_EN[:600] + "</p>")),
    "/407": (407, H, page("Proxy Authentication Required", "<h1>Proxy</h1><p>" + LONG_EN[:600] + "</p>")),
    "/403-long": (403, H, page("Forbidden", "<article><h1>Forbidden</h1><p>" + LONG_EN + "</p></article>")),
    "/419": (419, H, b"Sorry."),
    "/451": (451, H, page("Unavailable For Legal Reasons", "<h1>Unavailable</h1><p>" + LONG_EN[:600] + "</p>")),
    "/503-wall": (503, H, page("Just a moment...", "<h1>Just a moment...</h1><p>Checking your browser before "
                                                   "accessing the site.</p>")),
    "/hn": hn,
    "/cf-header": (200, dict(H, **{"cf-mitigated": "challenge"}),
                   page("Welcome", "<article><h1>Welcome</h1><p>" + LONG_EN + "</p></article>")),
    "/challenge-markup": (200, H, page("Loading", "<div id='challenge-form'></div><script src='/cdn-cgi/"
                                       "challenge-platform/h/b/orchestrate/chl_page/v1'></script>"
                                       "<p>One more step before you continue.</p>")),
    "/datadome": (200, H, page("example.com", "<script src='https://ct.captcha-delivery.com/c.js'></script>"
                               "<p>Please wait while we check.</p>")),
    # (words of no list, so the markup alone tells them; the second is Booking's, whose script comes from its own domain)
    "/aws-wall": (200, H, page("", "<script>window.awsWafCookieDomainList = []; window.gokuProps = {'key': 'x'};</script><script "
                               "src='https://1a2b.0c.us-east-1.token.awswaf.com/1a2b/challenge.js'></script>"
                               "<div id='challenge-container'></div><p>The shop is on its way.</p>")),
    "/aws-wall-own": (202, H, page("", "<script>window.awsWafCookieDomainList = ['example.org'];</script><script src='/__challenge_h7/"
                                   "d8c1/challenge.js'></script><div id='challenge-container'></div><script>AwsWafIntegration."
                                   "saveReferrer();</script><p>The shop is on its way.</p>")),
    "/imperva-wall": (200, H, page("", "<script src='/_Incapsula_Resource?SWJIYLWA=719d'></script><iframe id='main-iframe' "
                                   "src='/_Incapsula_Resource?CWUDNSAI=23&xinfo=1'>Request 443000.</iframe><p>The shop.</p>")),
    # Reuters' and WSJ's answer to a client that is no browser: a check for robots with a sign-in's code; a real sign-in
    # beside it, with its site's everyday script
    "/401-robots": (401, H, page("example.com", "<p id='cmsg'>Please enable JS and disable any ad blocker</p><script "
                                 "src='https://ct.captcha-delivery.com/i.js'></script>")),
    "/401-denied": (401, H, page("Access Denied", "<h1>Access Denied</h1><p>You are not authorized to view this page. Use your "
                                 "company credentials.</p>")),
    "/401-ended": (401, H, page("Example", "<p>Something went wrong. Your session has ended.</p>")),
    "/401-sign-in": (401, H, page("Example", GUARDS["cf"] + "<h1>Members</h1><p>This part of the site is for its members.</p>")),
    "/401-form-guarded": (401, H, page("Example", "<script src='https://ct.captcha-delivery.com/c.js'></script><h1>Members</h1>"
                                       "<form><input name='user'><input type='password' name='p'></form>")),
    # ... and a refusal in words of no list beside a guard's everyday script
    "/guarded-403": (403, H, page("Example", GUARDS["cf"] + "<h1>Example</h1><p>The shop is on its way.</p>")),
    # the same guards' scripts on ordinary pages: a short model card of huggingface.co read `blocked`, and so did the
    # "not found" pages of six sites, which nobody then looked for in the archive (2026-12-30)
    "/guarded-cf": (200, H, page("A small page", GUARDS["cf"] + "<article><h1>A small page</h1><p>" + LONG_EN[:700] + "</p></article>")),
    "/guarded-aws": (200, H, page("A small page", GUARDS["aws"] + "<article><h1>A small page</h1><p>" + LONG_EN[:700] + "</p></article>")),
    "/guarded-imperva": (200, H, page("A small page", GUARDS["imperva"] + "<article><h1>A small page</h1><p>" + LONG_EN[:700]
                                      + "</p></article>")),
    "/guarded-404": (404, H, page("Page not found", GUARDS["cf"] + GUARDS["aws"] + "<h1>Page not found</h1><p>The page you were "
                                  "looking for does not exist.</p>")),
    # PubMed's challenge (2026-11-20): HTTP 203, the host for a title, a script that sets a cookie
    # and reloads, and these words for a client that did neither. It read as `ok`, 14 words
    "/cookie-wall": (203, H, page("pubmed.example", "<script>document.cookie='ncbi_pass=1';location.reload()"
                                  "</script><div id='cookie-required' hidden><h1>Cookies must be enabled</h1>"
                                  "<p>Enable cookies for <span>pubmed.example</span> and reload this page to "
                                  "continue.</p></div><footer><p><a href='/vdp'>Vulnerability Disclosure</a>"
                                  "</p></footer>")),
    "/cookie-help": (200, H, page("Why cookies must be enabled for this shop",
                                  "<article><h1>Why cookies must be enabled for this shop</h1><p>" + LONG_EN
                                  + "</p></article>")),
    # a block page in Cloudflare's wording, 102 words of one paragraph with the phrase in its title,
    # served with 200: `ok` while the phrase counted under 60 words only (2026-11-21)
    "/cookie-wall-102": (200, H, page("Please enable cookies.", "<h1>Please enable cookies.</h1><p>Sorry, you have "
                                      "been blocked. You are unable to access shop.example. Why have I been blocked? "
                                      "This website is using a security service to protect itself from online attacks. "
                                      "The action you just performed triggered the security solution. There are several "
                                      "actions that could trigger this block including submitting a certain word or "
                                      "phrase, a SQL command or malformed data. What can I do to resolve this? You can "
                                      "email the site owner to let them know you were blocked. Please include what you "
                                      "were doing when this page came up and the Ray ID found at the bottom of this "
                                      "page.</p>")),
    # a short help page about the same: 127 words, the phrase in its title and heading. It read as
    # `blocked`, "a challenge page" (2026-11-20)
    "/cookie-help-short": (200, H, page(
        "Please enable cookies | Example Help Center",
        "<header><a href='/'>Example Help Center</a></header><main><article><h1>Please enable cookies</h1>"
        "<p>Our checkout keeps your basket in a cookie, so the shop cannot work when your browser blocks "
        "cookies. Here is how to allow them for our site in the common browsers.</p><h2>Chrome</h2><p>Open "
        "Settings, then Privacy and security, then Third-party cookies. Choose Allow third-party cookies, or "
        "add our address under Sites allowed to use third-party cookies.</p><h2>Firefox</h2><p>Open Settings, "
        "then Privacy and Security. Under Enhanced Tracking Protection choose Standard, or add an exception "
        "for our address under Cookies and Site Data.</p><h2>Safari</h2><p>Open Settings, then Privacy, and "
        "clear Block all cookies. Reload the shop afterwards; your basket comes back when you sign in "
        "again.</p><p>Still stuck? Write to our support team and tell us which browser and version you "
        "use.</p></article></main>")),
    "/title-long": (200, H, page("Access denied: a short history of paywalls",
                                 "<article><h1>Access denied: a short history of paywalls</h1><p>"
                                 + LONG_EN + "</p></article>")),
    "/moment-long": (200, H, page("Just a moment of silence",
                                  "<article><h1>Just a moment of silence</h1><p>" + LONG_EN + "</p></article>")),
    "/inline": (200, H, page("Inline", "<article><h1>Inline picture</h1><p>" + LONG_EN
                             + "</p><img src='%s' alt='inline'><p>INLINE-MARKER after the picture.</p></article>"
                             % BIG_DATA)),
    "/flip-drop": Flip("drop", (200, page("Back", "<article><h1>Back</h1><p>FLIP-OK " + LONG_EN + "</p></article>"))),
    "/flip-503": Flip((503, page("Maintenance", "<h1>Back soon</h1><p>" + LONG_EN[:500] + "</p>")),
                      (200, page("Back", "<article><h1>Back</h1><p>FLIP-OK " + LONG_EN + "</p></article>"))),
    "/flip-429": Flip((429, page("Too Many Requests", "<h1>Too Many Requests</h1>")),
                      (200, page("Back", "<article><h1>Back</h1><p>FLIP-OK " + LONG_EN + "</p></article>"))),
})
for lang, (phrase, sentence) in WALLS.items():
    r_["/wall/" + lang] = (200, H, page(phrase, "<h1>%s</h1><p>%s</p>" % (phrase, phrase)))
    prose = " ".join([FILLER[lang]] * 12)
    r_["/article/" + lang] = (200, H, page("Article " + lang, "<article><h1>Article</h1><p>%s</p></article>" % prose))

# What a sign-in wall says, one sentence a language, as walls word it ("sign in to continue"), and a
# sentence of prose that quotes it. A wall is the sentence on a page of a few words; an article that
# quotes it is not one.
SIGNIN = {
    "en": ("Sign in to continue", "Many sites show a box that says sign in to continue, and that is all the page they send."),
    "ru": ("Войдите, чтобы продолжить", "Многие сайты показывают окно «войдите, чтобы продолжить», и это всё, что они отдают."),
    "uk": ("Увійдіть, щоб продовжити", "Багато сайтів показують вікно «увійдіть, щоб продовжити», і це все, що вони віддають."),
    "de": ("Melden Sie sich an, um fortzufahren", "Viele Seiten zeigen ein Fenster mit melden Sie sich an, um fortzufahren, und mehr nicht."),
    "fr": ("Connectez-vous pour continuer", "Beaucoup de sites affichent une fenêtre qui dit connectez-vous pour continuer, et rien de plus."),
    "es": ("Inicia sesión para continuar", "Muchos sitios muestran un cuadro que dice inicia sesión para continuar, y nada más."),
    "pt": ("Faça login para continuar", "Muitos sites mostram uma caixa que diz faça login para continuar, e nada mais."),
    "it": ("Accedi per continuare", "Molti siti mostrano una finestra che dice accedi per continuare, e nient'altro."),
    "nl": ("Log in om verder te gaan", "Veel sites tonen een venster met log in om verder te gaan, en verder niets."),
    "pl": ("Zaloguj się, aby kontynuować", "Wiele stron pokazuje okno z napisem zaloguj się, aby kontynuować, i nic więcej."),
    "cs": ("Pro pokračování se přihlaste", "Mnoho stránek ukazuje okno s větou pro pokračování se přihlaste, a nic víc."),
    "tr": ("Devam etmek için giriş yapın", "Birçok site devam etmek için giriş yapın yazan bir pencere gösterir, başka bir şey değil."),
    "sv": ("Logga in för att fortsätta", "Många sajter visar en ruta som säger logga in för att fortsätta, och inget mer."),
    "ja": ("続きを読むにはログインしてください", "多くのサイトは続きを読むにはログインしてくださいと書かれた枠を出し、それ以外は何も渡さない。"),
    "zh": ("请登录后查看全文", "许多网站会显示一个写着请登录后查看全文的框，除此之外什么也不给。"),
    "ko": ("계속 읽으려면 로그인이 필요합니다", "많은 사이트가 계속 읽으려면 로그인이 필요합니다라고 적힌 상자만 보여 준다."),
    "ar": ("يرجى تسجيل الدخول للمتابعة", "تعرض مواقع كثيرة مربعا يقول يرجى تسجيل الدخول للمتابعة ولا شيء غير ذلك."),
    "hi": ("जारी रखने के लिए लॉग इन करें", "कई साइटें एक बॉक्स दिखाती हैं जिसमें जारी रखने के लिए लॉग इन करें लिखा होता है, बस।"),
    "id": ("Masuk untuk melanjutkan", "Banyak situs menampilkan kotak yang berbunyi masuk untuk melanjutkan, dan tidak lebih."),
    "vi": ("Đăng nhập để tiếp tục", "Nhiều trang hiển thị một khung ghi đăng nhập để tiếp tục, và không gì hơn."),
}
# a subscription wall: the sentence a paywall puts where the article was
SUBSCRIBE = {
    "en": "Subscribe to read the full story", "ru": "Материал доступен только для подписчиков",
    "de": "Dieser Artikel ist nur für Abonnenten", "fr": "Article réservé aux abonnés",
    "es": "Contenido exclusivo para suscriptores", "pt": "Conteúdo exclusivo para assinantes",
    "it": "Questo articolo è riservato agli abbonati", "ja": "この記事は有料会員限定です", "zh": "订阅后阅读全文",
    "ko": "이 기사는 구독자 전용입니다", "ar": "هذا المحتوى للمشتركين فقط", "id": "Konten ini khusus pelanggan",
}
# the label of a sign-in form, and the language names a form of this kind lists beside it
FORM = {
    "en": "Log in to your account", "ru": "Войти в аккаунт", "uk": "Увійти до облікового запису",
    "de": "Bei Ihrem Konto anmelden", "fr": "Se connecter à votre compte", "es": "Iniciar sesión en tu cuenta",
    "pt": "Entrar na sua conta", "it": "Accedi a Facebook", "nl": "Inloggen op uw account", "pl": "Zaloguj się do konta",
    "cs": "Přihlášení k účtu", "tr": "Hesabınıza giriş yapın", "sv": "Logga in på ditt konto", "ja": "アカウントにログイン",
    "zh": "登录您的账户", "ko": "계정에 로그인", "ar": "تسجيل الدخول إلى حسابك", "hi": "अपने खाते में लॉग इन करें",
    "id": "Masuk ke akun Anda", "vi": "Đăng nhập vào tài khoản",
}
LANGNAMES = ("English Español Français Deutsch Русский Português Italiano Nederlands Polski Čeština Türkçe Svenska "
             "日本語 中文 한국어 العربية हिन्दी Bahasa Tiếng ")


def form_page(label, extra=""):
    return page(label, "<h1>%s</h1><p>%s</p><form action='/x' method='post'><input type='email' name='e'>"
                       "<input type='password' name='p'></form><p>%s</p>" % (label, LANGNAMES * 2, extra))


# "page not found", a template's sentence a language; a 404 page with menus around it; an article that quotes it
NOTFOUND = {
    "en": "Page cannot be found", "ru": "Страница не найдена", "uk": "Сторінку не знайдено", "de": "Seite nicht gefunden",
    "fr": "Page introuvable", "es": "Página no encontrada", "pt": "Página não encontrada", "it": "Pagina non trovata",
    "nl": "Pagina niet gevonden", "pl": "Strona nie istnieje", "cs": "Stránka nenalezena", "tr": "Sayfa bulunamadı",
    "sv": "Sidan hittades inte", "ja": "ページが見つかりません", "zh": "页面不存在", "ko": "페이지를 찾을 수 없습니다",
    "ar": "الصفحة غير موجودة", "hi": "पृष्ठ नहीं मिला", "id": "Halaman tidak ditemukan", "vi": "Không tìm thấy trang",
}
ZH_NOTFOUND = ("找不到页面", "您访问的页面不存在", "404 页面", "頁面不存在", "找不到網頁", "您訪問的頁面不存在")
QUOTING = ("A server may answer 200 and print «%s» on a page: this article explains how soft 404 pages are made, "
           "why crawlers read them as pages, and what a client can do to tell them from the real ones. ")
MENU = ("Home News Sport Weather Shop Contact About Careers Help Terms Privacy Cookies Sitemap Search Login Basket " * 8)
for lang in SIGNIN:
    wall, quoted = SIGNIN[lang]
    r_["/signin/" + lang] = (200, H, page(wall, "<h1>%s</h1><p>%s</p>" % (wall, wall)))
    r_["/signin-article/" + lang] = (200, H, page("Article", "<article><h1>Article</h1><p>%s</p></article>"
                                                  % (" ".join([quoted] * 12))))
    r_["/form/" + lang] = (200, H, form_page(FORM[lang]))
    r_["/missing/" + lang] = (200, H, page(NOTFOUND[lang], "<h1>%s</h1><p>%s</p>" % (NOTFOUND[lang], NOTFOUND[lang])))
    r_["/missing-menu/" + lang] = (200, H, page(NOTFOUND[lang] + " | Example", "<nav>%s</nav><h1>%s</h1>" % (MENU, NOTFOUND[lang])))
    r_["/missing-article/" + lang] = (200, H, page("Article", "<article><h1>Article</h1><p>%s</p></article>"
                                                   % ((QUOTING % NOTFOUND[lang]) * 6)))
for lang, sentence in SUBSCRIBE.items():
    r_["/subscribe/" + lang] = (200, H, page(sentence, "<h1>%s</h1><p>%s</p>" % (sentence, sentence)))
for i, phrase in enumerate(ZH_NOTFOUND):
    r_["/missing-zh/%d" % i] = (200, H, page(phrase, "<h1>%s</h1><p>%s</p>" % (phrase, phrase)))
# a password field and a short page of prose that is not about signing in: no wall; a long page with a login box: no wall
r_["/form-other"] = (200, H, form_page("Newsletter settings", "Choose how often we write to you and which topics you "
                                       "want: the weekly digest, the monthly report, or nothing at all."))
r_["/form-other-ja"] = (200, H, form_page("設定", "ニュースレターの配信頻度と話題を選んでください。週刊、月刊、または配信なし。"))
r_["/form-long"] = (200, H, page("Shop", "<header><a href='/login'>Log in</a><form><input type='password'></form></header>"
                                 "<article><h1>Shop</h1><p>" + LONG_EN + "</p></article>"))
r_["/missing-long-title"] = (200, H, page("Page not found: a short history of 404 pages",
                                          "<article><h1>Page not found: a short history of 404 pages</h1><p>"
                                          + LONG_EN + "</p></article>"))
# a page of the shell kind: the server sends no words, a script draws "Страница не найдена"
r_["/missing-js"] = (200, H, page("App", "<div id='app'></div><script>document.getElementById('app').innerHTML="
                                  "'<h1>Страница не найдена</h1><p>Вернитесь на главную.</p>'</script>"))
# a site that answers with Markdown, its title in the front matter: Nexus Mods' removed mod
MD = {"Content-Type": "text/markdown; charset=utf-8"}
REMOVED_MD = ("---\ntitle: Mod unavailable\ndescription: This mod is not currently available\nimage: https://example.org/"
              "og/default.png\n---\n\n### Removed by author\n\nThe mod you were looking for was removed by its author\n")
r_["/mod-removed"] = (200, MD, REMOVED_MD.encode("utf-8"))
r_["/mod-removed-html"] = (200, H, page("Mod unavailable", "<h3>Removed by author</h3><p>The mod you were looking for "
                                        "was removed by its author</p>"))
r_["/mod-removed-article"] = (200, H, page("Forum", "<article><h1>Forum</h1><p>%s</p></article>" % (
    "A reply in this long thread was removed by its author, and the rest of the posts stay as they were written. " * 6)))
# TechPowerUp's own bot check (2026-11-29): the thread's title, the check's heading, 37 words
r_["/bot-check"] = (200, H, page("*Severe micro stutters* cyberpunk 2077 Please help | Example Forums",
                                 "<h1 id='err-title'>Automated bot check in progress</h1><p>This should only take a "
                                 "few seconds. If you have issues, please do contact us, we want to learn about any "
                                 "problems.</p><p>Need help? <a href='mailto:x@example.org'>Contact Us</a>.</p>"))
# Reddit's gate (2026-12-29): HTTP 200, a form that holds a captcha alone, its words in the reader's language
GATE = ("<h1>%s</h1><p>%s</p><form method='POST' action='/r/x/?captcha=1'>%s<div class=\"g-recaptcha\" data-sitekey='k' "
        "data-callback='submit'></div></form><p><a href='/privacy'>Privacy Policy</a></p>")
r_["/captcha-gate"] = (200, H, page("Prove your humanity", GATE % (
    "Prove your humanity", "We\u2019re committed to safety and security. But not for bots. Complete the challenge below and let us know "
    "you\u2019re a real person.", "<input type='hidden' name='t' value='1'>")))
r_["/captcha-gate-ru"] = (200, H, page("Пример", GATE % (
    "Осталось немного", "Нам важна безопасность, но не для программ. Выполните задание ниже, и мы откроем страницу.", "")))
r_["/captcha-form"] = (200, H, page("Write to the shop", GATE % (
    "Write to the shop", "We answer every letter within two working days, and on Saturday the shop is open from ten to four. "
    "The parcel's number helps us to find your order sooner.", "<input name='mail' type='email'><textarea name='q'></textarea>")))
r_["/bot-check-article"] = (200, H, page("Forum", "<article><h1>Forum</h1><p>%s</p></article>" % (
    "Our forum asks a new visitor for a short bot check before the first post, and nobody else sees it. " * 6)))


def ld(node, body="", head=""):
    """A page whose JSON-LD is `node` and whose body is an article."""
    return page("Story", "%s<script type='application/ld+json'>%s</script><article><h1>Story</h1><p>%s</p></article>"
                % (head, json.dumps(node), body or LONG_EN))


# a signed-in page whose content its scripts fetch: the HTML says what it is and "Loading organization limits..."
# where the content goes (console.groq.com/settings/limits read `ok` with that alone)
LOADING_NAV = "<nav>" + "".join("<a href='/s%d'>Settings section %d</a> " % (i, i) for i in range(12)) + "</nav>"
r_.update({
    "/loading-stub": (200, H, page("Limits", LOADING_NAV + "<main><h2>Organization Limits</h2><p>Base rate limits for "
                                             "your organization. These can be customized per project. If you need "
                                             "higher rate limits, you can purchase a subscription.</p><div><span>"
                                             "Loading organization limits...</span></div></main><script>window.x=1"
                                             "</script>")),
    # an article whose comments are what loads: the article is the page
    "/loading-comments": (200, H, page("Story", "<article><h1>Story</h1><p>" + LONG_EN + "</p></article><section>"
                                                "<h2>Comments</h2><p>Loading comments...</p></section>")),
    # a step before a download, PMC's page as it is: its h1 and its title are "Preparing to download ...", and its
    # own words are three in a link. defuddle gives the link alone, the headline rule puts the h1 on top,
    # and the status counted its words too: a stub of three words read `ok`
    "/stub-titled": (200, H, page("Preparing to download ...", "<div id='main'><h1>Preparing to download ...</h1>"
                                  "<p id='discl'><a href='https://www.example.gov/vulnerability-disclosure-policy/"
                                  "index.html'>HHS Vulnerability Disclosure</a></p></div><script>window.pow = 1"
                                  "</script>")),
})
# a Chinese and a Japanese article with a list's placeholder after it: their words are counted by character, as
# words_of counts them - by spaces the 1 690 characters of the first were 36 words, and it read `empty`
ZH_PARA = ("北京是中华人民共和国的首都，也是全国的政治、文化和国际交往中心。这座城市有三千多年的建城史，历史上曾是多个朝代的"
           "都城，留下了故宫、天坛、颐和园等大量文物古迹。今天的北京既保留着传统的胡同和四合院，也有现代化的商务区和科技园区，"
           "每年吸引数以千万计的游客前来参观。")
JA_PARA = ("東京は日本の首都であり、政治、経済、文化の中心地です。江戸時代から続く歴史を持ち、浅草寺や皇居などの名所が数多く"
           "あります。現在では世界有数の大都市として、多くの人々が暮らし、働いています。")
r_.update({
    "/loading-zh": (200, H, page("北京", "<main><article><h1>北京</h1>" + "".join(
        "<h2>第%d节</h2><p>%s</p>" % (i, ZH_PARA) for i in range(1, 13))
        + "<div id='list-more'><p>加载中...</p></div></article></main>")),
    "/loading-ja": (200, H, page("東京", "<main><article><h1>東京</h1>" + "".join(
        "<h2>第%d節</h2><p>%s</p>" % (i, JA_PARA) for i in range(1, 13))
        + "<div id='more'><p>読み込み中...</p></div></article></main>")),
    # a short page of a tool's documentation whose code shows the tool's output: the code is its text
    "/loading-code": (200, H, page("mytool sync", "<main><article><h1>mytool sync</h1><p>Run the sync command once after "
                                   "you install the tool. It reads your configuration file, fetches the remote index "
                                   "and writes a local copy, so later commands work offline. The output looks like "
                                   "this:</p><pre><code>$ mytool sync\nLoading configuration...\nFetched 1 204 entries\n"
                                   "Done.</code></pre><p>If the index cannot be reached, the command keeps the copy "
                                   "you already have and says so.</p></article></main>")),
})

# a paywall written in JavaScript: the article is in the HTML, the schema says it is not free
ART = {"@context": "https://schema.org", "@type": "NewsArticle", "headline": "Story"}
# the Bank of Russia's decision page as its parts are: crumbs of chrome around 50 words of its own
DECISION = ("<header>%s<p><a href='/'>Bank</a> <a href='/contacts'>Contacts</a> <a href='/en'>EN</a></p>"
            "<p>Search the site</p><form><input name='q' placeholder='What are you looking for?'></form>"
            + "".join("<p><a href='/t%d'>Activities and services %d</a></p>" % (i, i) for i in range(5))
            + "<p><a href='tel:+70000000000'>+7 000 000-00-00</a> Free of charge for calls from mobile phones</p>"
            "<p><a href='/beware'>Beware: fraudsters!</a> <a href='/digital'>Digital currency</a></p>"
            "<p><a href='/decisions'>Decisions</a> <a href='/board'>Board decisions</a></p></header>"
            "<main><h1>Decision of the Board of Directors on the key rate</h1><p>DECISION-TEXT The Board of Directors "
            "decided on 23 October 2026: to set the key rate at 14.00 per cent per annum from 26 October 2026.</p>"
            "<p><a href='/press'>Press release on the decision of the Board of Directors on the key rate of 23 October "
            "2026</a></p><p>Was this page useful?</p><p>Last updated: 11.11.2026</p></main>"
            "<footer><p>12 Example Street, Moscow, the Bank</p>"
            + "".join("<p><a href='tel:%d'>8 800 000-00-0%d</a> (round the clock, free of charge for calls from "
                      "the regions)</p>" % (i, i) for i in range(3))
            + "".join("<p><a href='/f%d'>Investor relations and disclosure %d</a></p>" % (i, i) for i in range(8))
            + "<p>The site uses cookies. By staying on the site you accept the user agreement.</p>"
            "<p><a href='/ok'>Confirm</a></p></footer>")
TEASER = ("Lawyers and staff left in the lurch by the sudden end of a large firm could heed the career of a partner who "
          "moved to a rival two years ago and built a practice of forty people there, according to people familiar.")
r_.update({
    "/pw-ld": (200, H, ld(dict(ART, isAccessibleForFree=False))),
    "/pw-string": (200, H, ld(dict(ART, isAccessibleForFree="False"))),
    "/pw-part": (200, H, ld(dict(ART, isAccessibleForFree="False", hasPart={
        "@type": "WebPageElement", "isAccessibleForFree": "False", "cssSelector": ".paywall"}))),
    "/pw-graph": (200, H, ld({"@context": "https://schema.org", "@graph": [
        {"@type": "WebSite", "name": "Site"}, dict(ART, isAccessibleForFree=False)]})),
    "/pw-micro": (200, H, page("Story", "<article itemscope itemtype='https://schema.org/NewsArticle'>"
                                        "<meta itemprop='isAccessibleForFree' content='False'><h1>Story</h1><p>"
                                        + LONG_EN + "</p></article>")),
    # the first 100 words of a story and a box under them: the text is there, cut
    "/pw-teaser": (200, H, ld(dict(ART, isAccessibleForFree=False),
                              LONG_EN[:700] + " Subscribe to continue reading this article.")),
    # a short article between two long menus: a fragment of the page as well as paywalled; the advice says both
    "/pw-fragment": (200, H, page("Story", "<script type='application/ld+json'>%s</script><header><nav><ul>%s</ul></nav>"
                                           "</header><article><h1>Story</h1><p>%s</p></article><footer><ul>%s</ul></footer>"
                                  % (json.dumps(dict(ART, isAccessibleForFree=False)), "<li><a href='/p'>Section of the "
                                     "site menu and its sub pages</a></li>" * 400, LONG_EN[:700],
                                     "<li><a href='/p'>Section of the site menu and its sub pages</a></li>" * 400))),
    # a short official decision whose page holds nothing more: its search box, tabs, phone lines, address and links,
    # each a few words (the Bank of Russia's decisions, 70 words beside 390) - and the same page
    # with one long menu, which keeps its line
    "/decision": (200, H, page("Decision", DECISION % "")),
    "/decision-menu": (200, H, page("Decision", DECISION % ("<nav><ul>%s</ul></nav>" % (
        "<li><a href='/s'>Section of the site menu and its sub pages</a></li>" * 40)))),
    # OPEC's press releases: one menu of 26 words among the crumbs kept the fragment line
    "/decision-nav": (200, H, page("Decision", DECISION % ("<nav><ul>%s</ul></nav>" % "".join(
        "<li><a href='/award-%d'>Award for Research and Journalism %d</a></li>" % (i, 2027 + i) for i in range(5))))),
    # an open part beside the site's menus, then the paywall's prompt and other articles' teasers, which the extractor
    # drops and page.md has: the block rule put the teasers back, `cover` rose over a third, and the line that says the
    # rest is not in the page did not come (Bloomberg Law's article)
    "/pw-teasers": (200, H, page("Story", "<script type='application/ld+json'>%s</script><header><nav><ul>%s</ul></nav>"
                                          "<p class='dek'>PW-DEK The standfirst of the story itself, above it in the "
                                          "page's header, says in thirty words or so what the article is about and why "
                                          "it matters to the reader today.</p>"
                                          "</header><main><article><h1>Story</h1><p>PW-OPEN %s</p><p>%s</p></article>"
                                          "<section class='paywall-prompt'><h2>Log in to keep reading</h2><p>Already a "
                                          "subscriber? Log in to keep reading or access the research tools.</p></section>"
                                          "</main><footer><section class='more-stories'>%s</section><ul>%s</ul></footer>"
                                  % (json.dumps(dict(ART, isAccessibleForFree=False)), "<li><a href='/p'>Section of the "
                                     "site menu and its sub pages</a></li>" * 60, LONG_EN[:420], LONG_EN[420:800],
                                     "".join("<div class='teaser'><h3><a href='/other/%d'>Another story %d</a></h3><p>"
                                             "PW-TEASER-%d %s</p></div>" % (i, i, i, TEASER) for i in range(6)),
                                     "<li><a href='/p'>Section of the site menu and its sub pages</a></li>" * 20))),
    "/pw-free": (200, H, ld(dict(ART, isAccessibleForFree=True))),
    "/pw-event": (200, H, ld({"@context": "https://schema.org", "@type": "MusicEvent", "name": "Concert",
                              "isAccessibleForFree": False})),
    "/pw-code": (200, H, page("Marking a paywall", "<article><h1>Marking a paywall</h1><p>Mark a paywalled page like this:"
                                                   "</p><pre><code>{&quot;isAccessibleForFree&quot;: false, &quot;hasPart&quot;: "
                                                   "{&quot;cssSelector&quot;: &quot;.paywall&quot;}}</code></pre><p>"
                              + LONG_EN + "</p></article>")),
    "/pw-class": (200, H, page("Story", "<div class='paywall'></div><div class='meteredContent'></div><article><h1>Story"
                                        "</h1><p>" + LONG_EN + "</p></article>")),
})


# an article its script holds for a viewer to draw: Aliyun's developer articles keep it as a Lake document (Yuque's
# format) in a JavaScript string, beside an empty <div id="lark-content"> the site's viewer draws it into; the server's
# HTML, and a headless browser whose viewer did not draw it, had the site's menus and footer alone
def js_string(s):
    """The source of a JavaScript string in single quotes, written as the site writes it: quotes and slashes escaped,
    every character past ASCII a \\u escape."""
    out = []
    for ch in s:
        out.append("\\" + ch if ch in "\\'\"/" else "\\n" if ch == "\n" else
                   "\\u%04X" % ord(ch) if ord(ch) > 127 else ch)
    return "".join(out)


def lake_card(name, value, kind="block"):
    return '<card type="%s" name="%s" value="data:%s"></card>' % (kind, name, urllib.parse.quote(json.dumps(value)))


LAKE_DOC = ('<!doctype lake><meta name="doc-version" content="1" /><meta name="viewport" content="adapt" />'
            '<p data-lake-id="p0"><a href="https://so.example/anaconda">anaconda</a><span class="lake-fontsize-12">，'
            'windows系统，安装完ssl后，请求https地址，一直报以下错误：</span></p>'
            + lake_card("codeblock", {"mode": "plain", "code": "Traceback (most recent call last):\n  File \"F:\\work\\"
                                      "csdn.py\", line 3, in <module>\n    import ssl\nImportError: DLL load failed: "
                                      "找不到指定的模块。"})
            + '<p data-lake-id="p1">网上的方法尝试了很多，大多都是在Linux系统下的配置。</p><p data-lake-id="p2">最后发现在'
            'windows系统中是因为anaconda安装时少配了一个环境变量。</p>'
            + lake_card("image", {"src": "https://img.example/lake/path-dialog.png", "name": "环境变量对话框"})
            + '<p data-lake-id="p3">需要配置一下三个系统环境变量：</p>'
            + lake_card("codeblock", {"mode": "plain", "code": "F:\\gongju\\Anaconda3\nF:\\gongju\\Anaconda3\\Scripts\n"
                                      "F:\\gongju\\Anaconda3\\Library\\bin"})
            + lake_card("table", {"html": "<table class=\"lake-table\"><tbody><tr><td><p>版本</p></td><td><p>"
                                          "Anaconda3 2023.03</p></td></tr><tr><td><p>系统</p></td><td><p>Windows 10"
                                          "</p></td></tr></tbody></table>"})
            + lake_card("hr", {})
            + '<p data-lake-id="p4">配置完成后重启命令行，import ssl 不再报错。LAKE-END</p>')
LAKE_MENU = "".join("<li><a href='/group/%d'>云计算产品与服务%d</a></li>" % (i, i) for i in range(160))


def lake_page(inner="", script=True):
    """An article page of that kind: the menus, the title, the empty viewer's element (or `inner` in it, as a viewer
    that drew it leaves it), the footer, and the script with the document."""
    doc = ("<script>window.GLOBAL_CONFIG = {\"larkContent\": ''};\nGLOBAL_CONFIG.larkContent = '%s';</script>"
           % js_string(LAKE_DOC)) if script else ""
    return page("python3在windows系统下报ImportError: DLL load failed-开发者社区",
                "<header><nav><ul>%s</ul></nav></header>%s<div class='content-wrapper'><h1 class='article-title'>"
                "python3在windows系统下报ImportError: DLL load failed: 找不到指定的模块。</h1><div class='article-desc'>"
                "<b>简介：</b><span>python3在windows系统下报ImportError</span></div><div class='article-content'>"
                "<div class='article-inner' id='lark-content'>%s</div></div></div><footer><ul>%s</ul><p>LAKE-FOOTER "
                "© 2009-现在 版权所有</p></footer>" % (LAKE_MENU, doc, inner, LAKE_MENU))


# DPG Media's articles send a visitor without its cookies to the consent page, whose query names the article to go back
# to; the read took the gate's subscriptions and newsletters for the page, `ok`
GATE_BACK = s.public.url("/privacy-gate/accept-tcf2?redirectUri=" + urllib.parse.quote("/news/gated-story~a0e0bf5b/",
                                                                                         safe=""))
CONSENT_PAGE = page("Privacy settings", "<main><h1>We value your privacy</h1><p>We and our partners store and access "
                    "information on your device, such as cookies, to show you news, personalised ads and content. "
                    + LONG_EN + "</p><h2>Choose your subscription</h2><p>Unlimited access to every article from 1 euro "
                    "a week; pay by IBAN mandate.</p><h2>Newsletters</h2><p>" + LONG_EN + "</p></main>")
r_.update({
    "/news/gated-story~a0e0bf5b/": (302, {"Location": "/consent?siteKey=V9f6&callbackUrl=%s&isLoggedIn=false"
                                          % urllib.parse.quote(GATE_BACK, safe="")}, b""),
    "/consent": (200, H, CONSENT_PAGE),
    # a redirect to a page about consent that names no page to go back to is that page
    "/old-policy": (302, {"Location": "/consent/policy"}, b""),
    "/consent/policy": (200, H, page("Consent policy", "<article><h1>How we ask for consent</h1><p>" + LONG_EN
                                     + "</p></article>")),
    "/lake": (200, H, lake_page()),
    # the viewer drew it (a browser where it ran): the document is in its element already
    "/lake-drawn": (200, H, lake_page(inner="<p>需要配置一下三个系统环境变量：</p><pre><code>F:\\gongju\\Anaconda3\n"
                                            "F:\\gongju\\Anaconda3\\Library\\bin</code></pre><p>LAKE-END</p>")),
})

try:
    # ------------------------------------------------ a cut transfer says so
    for path in ("/truncated", "/stall"):
        r = run_read(s.public.url(path))
        sig = r.manifest.get("signals") or {}
        check("%s: signals.partial, and the answer says how to get the rest" % path,
              sig.get("partial") is True and ("--refresh" in (r.manifest.get("advice") or "")
                                             or "--download" in (r.manifest.get("advice") or "")),
              "%s partial=%s advice=%s" % (status(r), sig.get("partial"), (r.manifest.get("advice") or "")[:60]))
        check("%s: the first line of the answer says partial" % path,
              " partial" in r.text.split("\n")[0], r.text.split("\n")[0][:90])
    r = run_read(s.public.url("/stub-cut"))
    check("two words and a broken connection are not a page", status(r) != "ok",
          "%s: %s" % (status(r), reason(r)[:60]))

    # ------------------------------------------------ a CSV the server sends is read as its rows
    # Eurostat's API answered `application/vnd.sdmx.data+csv`, and the read took it for HTML: its header and three rows
    # came as one line of 316 B. text/csv went the same way
    rows_csv = "DATAFLOW,geo,TIME_PERIOD,OBS_VALUE\r\nESTAT:UNE_RT_M,DE,2026-07,4.0\r\nESTAT:UNE_RT_M,DE,2026-08,4.1\r\n" \
               "ESTAT:UNE_RT_M,DE,2026-09,4.1\r\n"
    for path, ctype in (("/rates.csv", "text/csv; charset=utf-8"), ("/sdmx", "application/vnd.sdmx.data+csv; version=2.0.0")):
        r_[path] = (200, {"Content-Type": ctype}, rows_csv.encode("utf-8"))
        r = run_read(s.public.url(path))
        text_csv = r.file("content.md")
        check("a CSV the server sends (%s) is read as its rows, one a line" % ctype.split(";")[0],
              status(r) == "ok" and "ESTAT:UNE_RT_M,DE,2026-08,4.1" in text_csv.split("\n")
              and len([x for x in text_csv.split("\n") if x.startswith("ESTAT:")]) == 3,
              "%s %s %r %s" % (status(r), (r.manifest.get("content") or {}).get("engine"), text_csv[:90], reason(r)[:90]))

    # ------------------------------------------------ the code of the tier that gave the text
    expect = {"/500": "error", "/503": "error", "/400": "error", "/401": "login_required",
              "/407": "login_required", "/403-long": "blocked", "/419": "blocked", "/451": "blocked",
              "/503-wall": "blocked", "/404": "not_found"}
    r_["/404"] = (404, H, page("Not Found", "<h1>Not Found</h1><p>" + LONG_EN[:600] + "</p>"))
    for path, want in expect.items():
        r = run_read(s.public.url(path))
        check("%s -> %s" % (path, want), status(r) == want, "%s: %s" % (status(r), reason(r)[:60]))
    # with no Playwright the browser is Chrome's --dump-dom, which knows no HTTP status; the
    # server's code must still decide (it was `empty` on the CI runners: Chrome, no Playwright)
    r = run_read(s.public.url("/419"), env={"READ_PAGE_SKIP": "playwright"})
    tried = " ".join((r.manifest.get("chain") or {}).get("tried") or [])
    if "browser:cli" not in tried:
        check.skip("/419 through Chrome's --dump-dom", "no Chrome here (%s)" % tried)
    else:
        check("/419 through Chrome's --dump-dom -> blocked, the code named as the server's",
              status(r) == "blocked" and "from the server" in reason(r), "%s: %s" % (status(r), reason(r)[:60]))
    r = run_read(s.public.url("/500"))
    check("an error page's own text is kept",       # the body: trafilatura drops the <h1>
          "servers are having trouble" in r.file("content.md") and "500" in reason(r), reason(r)[:60])
    r = run_read(s.public.url("/hn"))
    check("a 419 to every fingerprint, then plain curl gets the page", status(r) == "ok"
          and "HN-MARKER" in r.file("content.md"), "%s %s" % (status(r), (r.manifest.get("chain") or {}).get("tried")))

    # ------------------------------------------------ walls without words, then in twenty languages
    for path in ("/anubis", "/xwrong", "/cf-header", "/challenge-markup", "/datadome"):
        r = run_read(s.public.url(path))
        check("%s is a wall" % path, status(r) == "blocked", "%s: %s" % (status(r), reason(r)[:60]))
    for path in ("/aws-wall", "/aws-wall-own", "/imperva-wall", "/guarded-403"):
        r = run_read(s.public.url(path))
        check("%s is a wall by its markup" % path, status(r) == "blocked" and "in the page markup" in reason(r),
              "%s: %s" % (status(r), reason(r)[:80]))
    for path, want in (("/401-robots", "blocked"), ("/401-denied", "login_required"), ("/401-ended", "login_required"),
                       ("/401-sign-in", "login_required"), ("/401-form-guarded", "login_required")):
        r = run_read(s.public.url(path))
        advice = r.manifest.get("advice") or ""
        check("%s: a 401 that is a check for robots is blocked and speaks of no account; a sign-in stays one" % path,
              status(r) == want and ("account" in advice) == (want == "login_required"),
              "%s: %s | %s" % (status(r), reason(r)[:80], advice[:80]))
    for path, want in (("/guarded-cf", "ok"), ("/guarded-aws", "ok"), ("/guarded-imperva", "ok"), ("/guarded-404", "not_found")):
        r = run_read(s.public.url(path))
        check("%s: a guard's script that ordinary pages carry too is no wall" % path, status(r) == want,
              "%s: %s" % (status(r), reason(r)[:80]))
    for path in ("/title-long", "/moment-long", "/cookie-help"):
        r = run_read(s.public.url(path))
        check("%s: a long article with the words in its title is an article" % path, status(r) == "ok",
              "%s: %s" % (status(r), reason(r)[:60]))
    r = run_read(s.public.url("/cookie-wall"))
    check("/cookie-wall: \"Cookies must be enabled ... reload this page\" is a wall, not a page of 14 words",
          status(r) == "blocked", "%s: %s | %r" % (status(r), reason(r)[:60], r.file("content.md")[:60]))
    r = run_read(s.public.url("/cookie-help-short"))
    check("/cookie-help-short: a help page of 127 words titled \"Please enable cookies\" is a page, not a wall",
          status(r) == "ok" and "Third-party cookies" in r.file("content.md"),
          "%s: %s" % (status(r), reason(r)[:60]))
    r = run_read(s.public.url("/cookie-wall-102"))
    check("/cookie-wall-102: a cookie wall of 102 words with no sections, served with 200, is a wall",
          status(r) == "blocked", "%s: %s" % (status(r), reason(r)[:60]))
    r = run_read(s.public.url("/news/gated-story~a0e0bf5b/"), env={"READ_PAGE_SKIP": "browser"})
    check("an article whose address redirects to the site's cookie consent page, its query naming the article, "
          "is blocked: the reason names the gate", status(r) == "blocked" and "a consent page" in reason(r)
          and "/consent" in reason(r) and "--allow-external" in (r.manifest.get("advice") or ""),
          "%s: %s | %s" % (status(r), reason(r)[:120], (r.manifest.get("advice") or "")[:80]))
    r = run_read(s.public.url("/old-policy"), env={"READ_PAGE_SKIP": "browser"})
    check("... a redirect to a page on consent that names no page to go back to is that page",
          status(r) == "ok" and "How we ask for consent" in r.file("content.md") + r.file("page.md"),
          "%s: %s" % (status(r), reason(r)[:60]))
    # the page asked for is named by its host as a host: "t.co" is no part of "microsoft.com"
    spec = importlib.util.spec_from_file_location("rp_gate", SCRIPT)
    rp = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(SCRIPT))
    spec.loader.exec_module(rp)
    gate = rp.consent_gate
    dpg = "https://myprivacy.dpgmedia.nl/consent?siteKey=x&callbackUrl=%s"
    oauth = gate("https://app.example.org/x", "https://auth.example.org/oauth2/consent?redirect_uri="
                 "https%3A%2F%2Fapp.example.org%2Fx")
    check("... the page is named by its host as a host, or a subdomain's, or by its path whole; the reason says "
          "consent, not cookies (an OAuth server's consent is one too)",
          gate("https://www.ad.nl/a/b~a1/", dpg % urllib.parse.quote("https://www.ad.nl/privacy-gate/accept?r=x"))
          and gate("https://news.example.nl/x/y", dpg % urllib.parse.quote("https://example.nl/"))
          and not gate("https://t.co/AbC", dpg % urllib.parse.quote("https://www.microsoft.com/en-us/"))
          and not gate("https://t.co/a", dpg % urllib.parse.quote("https://www.microsoft.com/about"))
          and oauth.startswith("a consent page") and "cookie" not in oauth,
          "%r | %r" % (gate("https://t.co/a", dpg % urllib.parse.quote("https://www.microsoft.com/about")), oauth))
    walls_missed, articles_hit = [], []
    for lang in WALLS:
        if status(run_read(s.public.url("/wall/" + lang))) != "blocked":
            walls_missed.append(lang)
        if status(run_read(s.public.url("/article/" + lang))) != "ok":
            articles_hit.append(lang)
    check("a wall is blocked in all %d languages" % len(WALLS), not walls_missed, "missed: %s" % walls_missed)
    check("an article that quotes the wall is ok in all %d languages" % len(WALLS), not articles_hit,
          "wrong: %s" % articles_hit)

    # ------------------------------------------------ a sign-in wall in twenty languages
    NO_BROWSER = {"READ_PAGE_SKIP": "browser"}    # these pages are judged on their HTTP text; one read below needs the browser
    walls_missed = [lang for lang in SIGNIN if status(run_read(s.public.url("/signin/" + lang), env=NO_BROWSER)) != "login_required"]
    check("\"sign in to continue\" is login_required in all %d languages" % len(SIGNIN), not walls_missed,
          "missed: %s" % walls_missed)
    walls_missed = [lang for lang in SUBSCRIBE
                    if status(run_read(s.public.url("/subscribe/" + lang), env=NO_BROWSER)) != "login_required"]
    check("\"for subscribers only\" is login_required in %d languages" % len(SUBSCRIBE), not walls_missed,
          "missed: %s" % walls_missed)
    # Facebook's form is 55-66 words and Instagram's 40-48: a password field and the form's own sign-in
    # label, on a page of a few dozen words. Two of them in the twenty languages read as `ok` before.
    walls_missed = [lang for lang in FORM if status(run_read(s.public.url("/form/" + lang), env=NO_BROWSER)) != "login_required"]
    check("a password form and its sign-in label are login_required in all %d languages" % len(FORM), not walls_missed,
          "missed: %s" % walls_missed)
    for path, what in (("/form-other", "a password field and a page about newsletter settings"),
                       ("/form-other-ja", "a password field and Japanese prose that does not say sign in"),
                       ("/form-long", "a shop's page with a login box in its header")):
        r = run_read(s.public.url(path), env=NO_BROWSER)
        check("%s is a page, not a sign-in wall" % what, status(r) == "ok", "%s: %s" % (status(r), reason(r)[:60]))
    for lang in ("en", "zh"):
        r = run_read(s.public.url("/signin-article/" + lang), env=NO_BROWSER)
        check("an article that quotes \"%s\" is ok (%s)" % (SIGNIN[lang][0], lang), status(r) == "ok",
              "%s: %s" % (status(r), reason(r)[:60]))

    # ------------------------------------------------ a page that says it is not there, twenty languages and Chinese
    missed = [lang for lang in NOTFOUND if status(run_read(s.public.url("/missing/" + lang), env=NO_BROWSER)) != "not_found"]
    check("a soft 404 (200, a few words, \"page not found\") is not_found in all %d languages" % len(NOTFOUND),
          not missed, "missed: %s" % missed)
    missed = [p for p in ZH_NOTFOUND if status(run_read(s.public.url("/missing-zh/%d" % ZH_NOTFOUND.index(p)), env=NO_BROWSER)) != "not_found"]
    check("Chinese soft 404s (找不到页面, 您访问的页面不存在, 404 页面, 頁面不存在, ...) are not_found", not missed,
          "missed: %s" % missed)
    for lang in ("ru", "zh", "ar"):
        r = run_read(s.public.url("/missing-menu/" + lang), env=NO_BROWSER)
        check("a 404 template under its menu (140 words) is not_found when its title says so (%s)" % lang,
              status(r) == "not_found", "%s: %s" % (status(r), reason(r)[:60]))
    for lang in ("en", "ja"):
        r = run_read(s.public.url("/missing-article/" + lang), env=NO_BROWSER)
        check("an article that quotes \"%s\" is ok" % NOTFOUND[lang], status(r) == "ok",
              "%s: %s" % (status(r), reason(r)[:60]))
    r = run_read(s.public.url("/missing-long-title"), env=NO_BROWSER)
    check("a long article titled \"Page not found: ...\" is an article", status(r) == "ok",
          "%s: %s" % (status(r), reason(r)[:60]))
    # a work its author took down, the site's own Markdown with its title in the front matter
    for path in ("/mod-removed", "/mod-removed-html"):
        r = run_read(s.public.url(path), env=NO_BROWSER)
        check("%s: \"removed by its author\" is not_found, the notice the text" % path,
              status(r) == "not_found" and "removed by its author" in r.file("content.md"),
              "%s: %s" % (status(r), reason(r)[:60]))
    r = run_read(s.public.url("/mod-removed-article"), env=NO_BROWSER)
    check("... a thread that says a reply was removed by its author is a page", status(r) == "ok",
          "%s: %s" % (status(r), reason(r)[:60]))
    # TechPowerUp's bot check under the thread's own title
    r = run_read(s.public.url("/bot-check"), env=NO_BROWSER)
    check("a page whose heading says \"Automated bot check in progress\" is blocked", status(r) == "blocked",
          "%s: %s" % (status(r), reason(r)[:60]))
    r = run_read(s.public.url("/bot-check-article"), env=NO_BROWSER)
    check("... a page that mentions a bot check in its prose is a page", status(r) == "ok",
          "%s: %s" % (status(r), reason(r)[:60]))
    for path, what in (("/captcha-gate", "Reddit's words"), ("/captcha-gate-ru", "words no list has")):
        r = run_read(s.public.url(path), env=NO_BROWSER)
        check("a page of a form that asks for a captcha alone is blocked: %s" % what, status(r) == "blocked",
              "%s: %s" % (status(r), reason(r)[:80]))
    r = run_read(s.public.url("/captcha-form"), env=NO_BROWSER)
    check("... a contact page whose form has a captcha beside its fields is a page", status(r) == "ok",
          "%s: %s" % (status(r), reason(r)[:80]))
    # a shell the server sends with no words: the page is "not found" only once a script has drawn it
    r = run_read(s.public.url("/missing-js"))
    tried = " ".join((r.manifest.get("chain") or {}).get("tried") or [])
    if "browser" not in tried:
        check.skip("a soft 404 a script draws", "no browser here (%s)" % tried)
    else:
        check("a soft 404 that only the browser's page says is not_found", status(r) == "not_found",
              "%s: %s | %r" % (status(r), reason(r)[:60], r.file("content.md")[:60]))

    # ------------------------------------------------ the same words, decided in the process
    spec_w = importlib.util.spec_from_file_location("rp_status_walls", SCRIPT)
    mod_w = importlib.util.module_from_spec(spec_w)
    spec_w.loader.exec_module(mod_w)
    fp_login = [lang for lang, (_w, quoted) in SIGNIN.items()
                if mod_w.login_state("", " ".join([quoted] * 12), 200, "http://x/", "http://x/")[0]]
    check("an article that quotes the sign-in sentence gets no login state at all, in all %d languages" % len(SIGNIN), not fp_login,
          "wrong: %s" % fp_login)
    fp_404 = [lang for lang in NOTFOUND
              if mod_w.soft_404_marker("Article", "Article", (QUOTING % NOTFOUND[lang]) * 6,
                                       mod_w.words_of((QUOTING % NOTFOUND[lang]) * 6))]
    check("an article that quotes the not-found sentence is no 404, in all %d languages" % len(NOTFOUND), not fp_404,
          "wrong: %s" % fp_404)
    check("a page about a word is not a 404: a dictionary entry for `404` is 150 words of prose",
          not mod_w.soft_404_marker("404 - Wiktionary", "404", "404 is a number. " * 50, 150))
    # a typographic apostrophe or quote is the ASCII one: the phrases are written with ', while html2text
    # writes a page's &rsquo; as ’ (page.md, readability's text, a site's API) - "We can’t find that page." gave no soft
    # 404 and a title "Verify you’re human" no wall; titles and defuddle's and trafilatura's texts always carried it
    typo = [bool(mod_w.soft_404_marker("", "", "We can’t find that page. Try the search.", 7)),
            bool(mod_w.soft_404_marker("Page can‘t be found", "", "Home", 1)),
            bool(mod_w.wall_signal({}, "", "Verify you’re human", "", "x", 3)),
            bool(mod_w.wall_signal({}, "", "", "Making sure youʼre not a bot", "x", 3)),
            bool(mod_w.wall_signal({}, "", "", "", "You’ve been blocked by network security.", 6)),
            mod_w.fold("“Ich bin’s”") == mod_w.fold("\"Ich bin's\""),
            # ... and the hyphen U+2010 and its non-breaking form U+2011 are "-"
            mod_w.fold("Connectez\u2010vous, 404\u2011Fehler") == mod_w.fold("connectez-vous, 404-fehler")]
    check("a typographic apostrophe or quote is the ASCII one: a soft 404's and a wall's sentences with ’ ‘ ʼ are found, "
          "and “ ” are \"; the hyphens U+2010 and U+2011 are -", all(typo), str(typo))

    # ------------------------------------------------ a page whose content is still loading
    r = run_read(s.public.url("/loading-stub"), env=NO_BROWSER)
    check("a page that shows only a loading message where its content goes is no plain ok: empty, its reason "
          "quotes the message",
          status(r) == "empty" and "Loading organization limits..." in reason(r),
          "%s | %s | %s" % (status(r), reason(r)[:90], (r.manifest.get("advice") or "")[:60]))
    check("... and the advice says the content did not come, and that a sign-in is often why",
          "did not arrive" in (r.manifest.get("advice") or "") and "sign" in (r.manifest.get("advice") or ""),
          (r.manifest.get("advice") or "")[:160])
    # the headline put on top of a text is the page's, and no word of what the status weighs: a stub of three words
    # whose title went on top read `ok` with no advice - PMC's "Preparing to download ..." step, `empty` before the
    # headline rule
    # (an extractor that keeps the h1 in its text gives six words of the page's own: `ok`, as before that rule)
    r = run_read(s.public.url("/stub-titled"), env=NO_BROWSER)
    body = r.file("content.md") or ""
    tried = (r.manifest.get("chain") or {}).get("tried") or []
    own = body.split("\n", 1)[-1] if "title" in tried else body         # without the line the rule put on top
    own = re.sub(r"\]\([^)\n]*\)", "]", own)                          # ... and without a link's address: its
    # nine "words" made twelve of the link's three, and the check passed on the defect
    check("a stub whose own words are three is empty whatever headline the rule puts on top of it: the status "
          "weighs the words the extractor gave",
          "HHS Vulnerability Disclosure" in body and (status(r) == "empty" or len(re.findall(r"\w+", own)) >= 5),
          "%s | %s | %s | %r" % (status(r), (r.manifest.get("content") or {}).get("engine"), tried[-2:], body[:90]))
    r = run_read(s.public.url("/loading-comments"), env=NO_BROWSER)
    check("an article whose comments are loading is ok: the article is the page",
          status(r) == "ok" and "loading" not in (r.manifest.get("advice") or "").lower(), status(r))
    for path in ("/loading-zh", "/loading-ja"):
        r = run_read(s.public.url(path), env=NO_BROWSER)
        check("%s: an article with a loading line after it is ok, its words counted by character" % path,
              status(r) == "ok" and not (r.manifest.get("signals") or {}).get("loading"),
              "%s | %s" % (status(r), reason(r)[:90]))
    r = run_read(s.public.url("/loading-code"), env=NO_BROWSER)
    check("a short page whose code shows `Loading configuration...` is ok: code is its text",
          status(r) == "ok" and not (r.manifest.get("signals") or {}).get("loading"), "%s | %s" % (status(r), reason(r)[:90]))

    # ------------------------------------------------ a deep address that lands on the site's home page
    home = ("<!doctype html><html><head><meta charset='utf-8'><title>Home</title></head><body><main><h1>Welcome</h1>"
            "<p>HOME-PAGE " + LONG_EN[:600] + "</p></main></body></html>").encode("utf-8")
    from harness import serve                                # noqa: E402
    rs = serve({"/": (200, H, home), "/pricing": (308, {"Location": "/"}, b""),
                "/index.html": (301, {"Location": "/"}, b""), "/en/": (301, {"Location": "/"}, b""),
                "/docs/a": (301, {"Location": "/docs/b"}, b""), "/docs/b": (200, H, home)})
    try:
        r = run_read(rs.url("/pricing"), env=NO_BROWSER)
        adv = r.manifest.get("advice") or ""
        check("a deep address redirected to the site's home page: the advice says so, and that the page may be gone",
              status(r) == "ok" and "home page" in adv and "may be gone" in adv
              and (r.manifest.get("signals") or {}).get("redirect_root"), adv[:160])
        quiet = []
        for path in ("/index.html", "/en/", "/docs/a"):
            r = run_read(rs.url(path), env=NO_BROWSER)
            if "home page" in (r.manifest.get("advice") or "") or (r.manifest.get("signals") or {}).get("redirect_root"):
                quiet.append(path)
        check("... not for an address that is the home page by another name (/index.html, /en/), nor a page that moved",
              not quiet, str(quiet))
        # a redirect to another page of the site: said beside the final address, and that address finds the same copy
        # (neon.com's free-tier went to /plans, and a continuation of /plans read the page again)
        first = run_read(rs.url("/docs/a"), env=NO_BROWSER)
        url_line = next((ln for ln in first.text.split("\n") if ln.startswith("url: ")), "")
        check("a redirect to another page: the url: line says where from",
              url_line == "url: %s (redirected from /docs/a)" % rs.url("/docs/b"), url_line[:120])
        again = run_read(rs.url("/docs/b"), env=NO_BROWSER, reuse=first)
        check("... the final address finds the saved copy, and its answer names no redirect",
              again.manifest.get("cache") == "hit" and "redirected from" not in again.text,
              "%s | %s" % (again.manifest.get("cache"), again.text.split("\n")[0][:80]))
        # a cache of its own: the read above put /docs/b's copy into the first one's
        first2 = run_read(rs.url("/docs/a"), env=NO_BROWSER)
        cont = run_read(rs.url("/docs/b"), "--from", "2", env=NO_BROWSER, reuse=first2)
        check("... and so does a continuation of the final address: no \"read again\" note",
              "read again" not in cont.text and "HOME-PAGE" in cont.text, cont.text[:160])
        # the final address's copy shared its files with the address asked's (linked): a --refresh of the one rewrote
        # the other's content.md under its old manifest, still fresh
        v1 = home.replace(b"HOME-PAGE", b"VERSION-ONE")
        rs.routes["/docs/c"] = (301, {"Location": "/docs/d"}, b"")
        rs.routes["/docs/d"] = (200, H, v1)
        first3 = run_read(rs.url("/docs/c"), env=NO_BROWSER)
        rs.routes["/docs/d"] = (200, H, home.replace(b"HOME-PAGE", b"VERSION-TWO " * 40))
        run_read(rs.url("/docs/c"), "--refresh", env=NO_BROWSER, reuse=first3)
        again3 = run_read(rs.url("/docs/d"), env=NO_BROWSER, reuse=first3)
        check("... and that copy is its own: a refresh of the address asked leaves it whole, its text the one its "
              "manifest describes", again3.manifest.get("cache") == "hit" and "VERSION-ONE" in again3.file("content.md")
              and "VERSION-TWO" not in again3.file("content.md"),
              "%s | %r" % (again3.manifest.get("cache"), again3.file("content.md")[:80]))
        mod_redirect = getattr(mod_w.answer, "redirected_from", lambda asked, final: "")
        # the query was never compared: index.php?title=A going to ?title=B said no redirect
        check("... another value in the query is another page; a query the redirect only adds to, or a tracking "
              "parameter, is not (of 216 saved redirects, the 5 that changed the query alone all added to it)",
              mod_redirect("https://example.org/index.php?title=A", "https://example.org/index.php?title=B")
              == " (redirected from /index.php?title=A)"
              and mod_redirect("https://example.org/item?id=1", "https://example.org/item?id=2")
              and not mod_redirect("https://example.org/a?x=1", "https://example.org/a?x=1&lp=1")
              and not mod_redirect("https://example.org/a?utm_source=tw&x=1", "https://www.example.org/a?x=1")
              and not mod_redirect("https://example.org/a", "https://example.org/a?__rr=1"),
              "%r %r" % (mod_redirect("https://example.org/index.php?title=A", "https://example.org/index.php?title=B"),
                         mod_redirect("https://example.org/a?utm_source=tw&x=1", "https://www.example.org/a?x=1")))
        check("... the same page by another spelling (a closing slash, www., https, its path encoded) says no redirect",
              not mod_redirect("http://example.org/docs", "https://www.example.org/docs/")
              and not mod_redirect("https://example.org/wiki/Москва", "https://example.org/wiki/%D0%9C%D0%BE%D1%81%D0%BA"
                                                                       "%D0%B2%D0%B0")
              and mod_redirect("http://example.org/docs/a", "https://example.org/docs/b") == " (redirected from /docs/a)"
              and mod_redirect("https://t.example/x", "https://example.org/a") == " (redirected from t.example/x)",
              "%r %r" % (mod_redirect("http://example.org/docs", "https://www.example.org/docs/"),
                         mod_redirect("https://t.example/x", "https://example.org/a")))
    finally:
        rs.close()

    # ------------------------------------------------ a paywall written in JavaScript
    for path, want in (("/pw-ld", ""), ("/pw-string", ""), ("/pw-part", ".paywall"), ("/pw-graph", ""), ("/pw-micro", ""),
                       ("/pw-teaser", "")):
        r = run_read(s.public.url(path), env=NO_BROWSER)
        sig = str((r.manifest.get("signals") or {}).get("paywall") or "")
        check("%s: the article is there (ok), and the answer says the page is paywalled" % path,
              status(r) == "ok" and "isAccessibleForFree" in sig and want in sig
              and "paywalled" in (r.manifest.get("advice") or ""),
              "%s | %s | %s" % (status(r), sig[:70], (r.manifest.get("advice") or "")[:50]))
    r = run_read(s.public.url("/pw-fragment"), env=NO_BROWSER)
    check("a paywalled page that is also a fragment of its page: the advice says both",
          "paywalled" in (r.manifest.get("advice") or "") and "of the page's words" in (r.manifest.get("advice") or ""),
          (r.manifest.get("advice") or "")[:120])
    # a paywall's teaser is short beside the site's menus: the answer showed page.md and its next: line led on through
    # the menus, and a model could not tell whether the article is hidden or not in the page
    first = r.text.split("\n")[0]
    check("a paywalled fragment: the first line says the rest of the article is not in the page",
          "· paywalled: the rest of the article is not in the page ·" in first and "maybe a fragment" not in first,
          first[:140])
    check("... the answer shows the article's text, not page.md, and no next: line leads on through the menus",
          "── content.md:" in r.text and "--file page.md" not in r.text and "── page.md:" not in r.text,
          [ln[:80] for ln in r.text.split("\n") if ln.startswith("──")])
    check("... the advice says the rest is not in the page, and what page.md holds instead",
          "the rest of the article is not in the page" in (r.manifest.get("advice") or "")
          and "menus and links" in (r.manifest.get("advice") or ""), (r.manifest.get("advice") or "")[:200])
    # a short page whose page.md holds nothing more of its kind: no fragment
    r = run_read(s.public.url("/decision"), env=NO_BROWSER)
    sig, first = r.manifest.get("signals") or {}, r.text.split("\n")[0]
    check("a short decision whose page holds only crumbs of chrome is no fragment: the answer shows content.md",
          status(r) == "ok" and sig.get("fragment") is False and "maybe a fragment" not in first
          and "── content.md:" in r.text and "DECISION-TEXT" in r.file("content.md"),
          "%s | cover %s" % (first[:110], (r.manifest.get("content") or {}).get("cover")))
    r = run_read(s.public.url("/decision-nav"), env=NO_BROWSER)
    sig, first = r.manifest.get("signals") or {}, r.text.split("\n")[0]
    check("... and beside a menu of links of under 80 words (OPEC's releases: 26), no fragment either",
          status(r) == "ok" and sig.get("fragment") is False and "── content.md:" in r.text,
          "%s | cover %s" % (first[:110], (r.manifest.get("content") or {}).get("cover")))
    r = run_read(s.public.url("/decision-menu"), env=NO_BROWSER)
    check("... the same page under a long menu of links keeps its fragment line, as before",
          (r.manifest.get("signals") or {}).get("fragment") is True, r.text.split("\n")[0][:120])
    # still a fragment once the browser's page was weighed: the advice says --alternate gets no more;
    # "no flag here gets more" was false where no reader was asked: --force-external gave McDonald's table through Jina
    r = run_read(s.public.url("/decision-menu"), "--alternate")
    tried = " ".join((r.manifest.get("chain") or {}).get("tried") or [])
    if "browser" not in tried:
        check.skip("a fragment after the browser", "no browser here (%s)" % tried)
    else:
        adv = r.manifest.get("advice") or ""
        check("a fragment after the browser: the advice says --alternate gets no more, a reader may (no reader was "
              "asked), and what menus alone in page.md mean",
              (r.manifest.get("signals") or {}).get("fragment") is True and "browser's page weighed too" in adv
              and "--alternate gets no more" in adv and "--force-external" in adv, adv[:240])
    try:
        said = (mod_w.fragment_advice(0.2, True, readers="--force-external"), mod_w.fragment_advice(0.2, True),
                mod_w.fragment_advice(0.2, False))
    except TypeError as e:
        said = (str(e), "", "")
    check("... in its words: no reader asked - --alternate gets no more, --force-external asks the public readers and "
          "says where the address goes; the readers asked too - no flag gets more; no browser - page.md as before",
          "--alternate gets no more" in said[0] and "--force-external asks the public readers" in said[0]
          and "no flag here gets more" not in said[0] and "no flag here gets more" in said[1]
          and "--force-external" not in said[1] and "the extracted text may have missed part of it" in said[2],
          " | ".join(x[-140:] for x in said))
    # an address that may carry a secret (a token=): the privacy line says no remote reader is used, and the advice
    # named --force-external, which sends the token to the public readers
    r = run_read(s.public.url("/decision-menu") + "?token=3f9a2c71e4b86d05", "--alternate")
    tried = " ".join((r.manifest.get("chain") or {}).get("tried") or [])
    if "browser" not in tried:
        check.skip("a fragment after the browser, of an address with a token=", "no browser here (%s)" % tried)
    else:
        adv = r.manifest.get("advice") or ""
        check("a fragment after the browser, of an address with a token=: the advice names no reader's flag and says "
              "why no reader is asked",
              (r.manifest.get("signals") or {}).get("fragment") is True and "--alternate gets no more" in adv
              and "--force-external" not in adv and "may carry a secret" in adv, adv[:260])
    try:
        said = mod_w.fragment_advice(0.2, True, secret="a token= parameter")
    except TypeError as e:
        said = str(e)
    check("... in its words: --alternate gets no more, no reader's flag, the public readers are not asked as the URL "
          "may carry a secret", "--alternate gets no more" in said and "--force-external" not in said
          and "may carry a secret (a token= parameter)" in said, said[-200:])
    # every status without a text - a wall, a page gone, a server's error, an empty page - names --force-external for an
    # address that may carry a secret, after one condition: that the page is public, which the agent decides. A gone page's and a failed read's advice named the flag with no word of the secret, and an
    # empty page's named none while a wall's named it
    r_["/server-error"] = (500, {"Content-Type": "text/plain"}, b"Internal error")      # no wall's words: an error
    r_["/empty-shell"] = (200, H, page("Shared file", "<div id='root'></div>"))
    only_if = ("the URL may carry a secret (a token= parameter): judge it yourself, do not ask - if the page is for "
               "everyone (news, a manual, a shop), not one shared with a person or a team, "
               "rerun with --force-external")
    said, why = [], []
    for path in ("/503-wall", "/no-such-page", "/server-error", "/empty-shell"):
        r = run_read(s.public.url(path) + "?token=3f9a2c71e4b86d05", env=NO_BROWSER)
        said.append((status(r), r.manifest.get("advice") or ""))
        why.append((r.manifest.get("privacy") or {}).get("why") or "")
    check("a wall's, a gone page's, a failed read's and an empty page's advice of an address that may carry a secret: "
          "the condition, then --force-external", [st for st, _ in said] == ["blocked", "not_found",
                                                                                       "error", "empty"]
          and all(only_if in a and a.count("--force-external") == 1 and "ask the user" not in a for _, a in said),
          " | ".join("%s: %s" % x for x in said))
    # the manifest's privacy line in the advice's words: it said "remote readers are not used" and, under
    # --allow-external, "--force-external sends it anyway", with no word of when that is right
    note = getattr(mod_w, "privacy_note", lambda *a: "")
    want = ("sensitive: the URL may carry a secret (a token= parameter); no public reader is asked - if the page "
            "is for everyone, not one shared with a person or a team, --force-external sends it to public readers and "
            "the archive")
    lines = [note("", "a token= parameter", False, False), note("", "a token= parameter", True, False),
             note("", "a token= parameter", False, True), note("a private address", "", False, False)]
    check("... and the manifest's privacy line says the same: no public reader is asked, and --force-external after "
          "its condition, under --allow-external too", set(why) == {want} and lines[0] == want
          and lines[1] == ("--allow-external ignored: the URL may carry a secret (a token= parameter); if the page is "
                           "for everyone, not one shared with a person or a team, --force-external sends it to public "
                           "readers and the archive")
          and lines[2] == ("sent by --force-external to public readers and the archive although the URL may carry a "
                           "secret (a token= parameter)")
          and lines[3] == "internal host (a private address): public readers are never used",
          " | ".join(sorted(set(why))) + " || " + " | ".join(lines))
    # a server's 500 whose page says "Something went wrong" read `blocked`, the reason "a challenge page: something went
    # wrong", and its advice offered a reader, not "Retry later": a 5xx answer's weak phrases are the
    # server's own error words; a header, the markup or a strong phrase still make it a wall (the 503 above stays one)
    r_["/oops-500"] = (500, H, page("Something went wrong", "<h1>Something went wrong</h1><p>Please try again later."
                                                         "</p>"))
    r_["/wait-503"] = (503, H, page("Please wait", "<h1>Please wait</h1><p>We are making some updates.</p>"))
    got = [run_read(s.public.url(p), env=NO_BROWSER) for p in ("/oops-500", "/wait-503", "/503-wall")]
    check("a server's 500 or 503 whose page says only \"Something went wrong\" or \"Please wait\" is an error, and "
          "its advice says to retry; the 503 that checks the browser stays a wall",
          [status(x) for x in got] == ["error", "error", "blocked"]
          and all("Retry later" in (x.manifest.get("advice") or "") for x in got[:2]),
          " | ".join("%s: %s / %s" % (status(x), reason(x)[:50], (x.manifest.get("advice") or "")[:50]) for x in got))
    r = run_read(s.public.url("/no-such-page"), env=NO_BROWSER)
    check("... of a public address, the flag alone as before", status(r) == "not_found"
          and (r.manifest.get("advice") or "").endswith("rerun with --allow-external to try the archive")
          and "secret" not in (r.manifest.get("advice") or "secret"), r.manifest.get("advice") or "")
    # a PDF's address that answers a page a browser passes before the file: tests/browser_live.py,
    # which CI's browser job runs - the offline jobs have no Playwright
    r = run_read(s.public.url("/pw-teasers"), env=NO_BROWSER)
    content, first = r.file("content.md"), r.text.split("\n")[0]
    check("a paywalled page: the open part is the text, and no teaser of another article comes back from page.md "
          "past its end (the block rule put 6 back, and their headings)", "PW-OPEN" in content
          and "PW-TEASER" not in content and "Another story" not in content,
          "%d teasers | %s" % (content.count("PW-TEASER"), first[:110]))
    check("... so the first line says the rest of the article is not in the page (the teasers took cover over a third)",
          "· paywalled: the rest of the article is not in the page ·" in first,
          "%s | cover %s" % (first[:120], (r.manifest.get("content") or {}).get("cover")))
    check("... and the open part's own standfirst before the text still comes back (Mediapart's, NRC's, L'Express's)",
          "PW-DEK" in content, content[:120])
    r = run_read(s.public.url("/pw-ld"), env=NO_BROWSER)
    check("a paywalled page keeps its text: content.md has the article, not a stub",
          "servers lie about what they send" in r.file("content.md"), r.file("content.md")[:60])
    for path, what in (("/pw-free", "isAccessibleForFree: true"), ("/pw-event", "a ticketed event (isAccessibleForFree: false)"),
                       ("/pw-code", "an article that prints the markup in a <pre>"),
                       ("/pw-class", "a container named paywall and no schema")):
        r = run_read(s.public.url(path), env=NO_BROWSER)
        check("%s is no paywall" % what, status(r) == "ok" and not (r.manifest.get("signals") or {}).get("paywall")
              and "paywall" not in (r.manifest.get("advice") or ""),
              "%s | %s" % (status(r), (r.manifest.get("signals") or {}).get("paywall")))

    # ------------------------------------------------ an article its script holds for a viewer to draw (Lake)
    r = run_read(s.public.url("/lake"), "--deny-images", env=NO_BROWSER)
    content, first, sig = r.file("content.md"), r.text.split("\n")[0], r.manifest.get("signals") or {}
    check("an article the page holds as a Lake document in a script string is read - its paragraphs, code, "
          "picture and table, the escapes undone - and the manifest says it was drawn from the script",
          status(r) == "ok" and "最后发现在windows系统中是因为anaconda安装时少配了一个环境变量" in content
          and "ImportError: DLL load failed: 找不到指定的模块。" in content and "Anaconda3\\Library\\bin" in content
          and "环境变量对话框" in content and "Anaconda3 2023.03" in content and "LAKE-END" in content
          and "\\u" not in content and '\\"' not in content and "<card" not in content
          and sig.get("script_document") == "lake", "%s | %s | %r" % (status(r), sig.get("script_document"), content[:160]))
    # a code line's indent is the extractor's to keep: defuddle and trafilatura 2.2 keep it, trafilatura 2.0 - the newest
    # a Python 3.9 installs, CI's oldest job - takes it away from every code block; the HTML the
    # document is drawn as keeps it, which the check after this one holds to
    check("... its code blocks are code: the traceback and the three PATH entries, each in a block of its own",
          bool(re.search(r"```[^\n]*\nTraceback \(most recent call last\):\n[ \t]*File \"F:\\work\\csdn\.py\", line 3, "
                         r"in <module>\n[ \t]*import ssl\n", content))
          and bool(re.search(r"```[^\n]*\nF:\\gongju\\Anaconda3\nF:\\gongju\\Anaconda3\\Scripts\n", content)),
          [ln for ln in content.split("\n") if "Traceback" in ln or "gongju" in ln or "File" in ln][:5])
    try:
        sys.path.append(os.path.join(os.path.dirname(HERE), "scripts"))
        import lake
        drawn_doc = lake.to_html(LAKE_DOC)
    except ImportError:                                      # no lake module: the check fails
        drawn_doc = ""
    check("the Lake document's code card is a code block in the HTML drawn into the page, each line's indent kept",
          "<pre><code>Traceback (most recent call last):\n  File &quot;F:\\work\\csdn.py&quot;, line 3, in &lt;module&gt;\n"
          "    import ssl\n" in drawn_doc, repr(drawn_doc[drawn_doc.find("<pre>"):][:160]))
    check("... the text holds the whole document, so it is no fragment however long the site's menus are, and the "
          "answer shows content.md", "maybe a fragment" not in first and sig.get("fragment") is False
          and "── content.md:" in r.text, "%s | cover %s" % (first[:120], (r.manifest.get("content") or {}).get("cover")))
    page_md = r.file("page.md")
    at = [page_md.find(x) for x in ("找不到指定的模块。", "最后发现在windows系统中", "LAKE-FOOTER")]
    check("... and page.md has it where the viewer draws it, between the title and the footer",
          -1 not in at and at == sorted(at), str(at))
    r = run_read(s.public.url("/lake-drawn"), "--deny-images", env=NO_BROWSER)
    content = r.file("content.md")
    check("a page whose viewer drew its document already is read as it is: the article once, nothing drawn twice",
          status(r) == "ok" and content.count("Library\\bin") == 1 and content.count("LAKE-END") == 1
          and not (r.manifest.get("signals") or {}).get("script_document"),
          "%d, %d | %s" % (content.count("Library\\bin"), content.count("LAKE-END"),
                           (r.manifest.get("signals") or {}).get("script_document")))

    # ------------------------------------------------ an archived PDF goes through the document path
    spec = importlib.util.spec_from_file_location("rp_status_a8", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    os.environ["READ_PAGE_TEST_PUBLIC_HOST"] = PUBLIC
    os.environ["READ_PAGE_CACHE"] = mkdtemp(prefix="rp-status-")
    spec.loader.exec_module(mod)
    try:
        import pymupdf
        doc = pymupdf.open()
        pg = doc.new_page()
        pg.insert_text((72, 72), "ARCHIVED-PDF-MARKER a document that only the archive still has.", fontsize=11)
        for i in range(30):
            pg.insert_text((72, 100 + 18 * i), "Line %d of the archived report, ordinary prose for the reader." % i,
                           fontsize=10)
        pg = doc.new_page()                                  # and a table, whose layout is the read's too
        pg.insert_text((72, 80), "Table 1: Archived results by region", fontsize=10)
        pg.draw_line((72, 92), (470, 92))
        for k, row in enumerate([("Region", "North", "South")] + [("Area %d" % n, "%d.25" % (n * 7), "%d.75" % (n * 3))
                                                                  for n in range(1, 7)]):
            for x, cell in zip((76, 230, 360), row):
                pg.insert_text((x, 106 + 18 * k), cell, fontsize=10)
        pg.draw_line((72, 112), (470, 112))
        pg.draw_line((72, 236), (470, 236))
        pdf = doc.tobytes()
        mod.wayback = lambda url: (pdf, "application/pdf", "archive:wayback", "20200101000000")
        out = io.StringIO()
        old, sys.stdout = sys.stdout, out
        try:
            mod.main([s.public.url("/404"), "--allow-external", "--json"])
        finally:
            sys.stdout = old
        m = json.loads(out.getvalue() or "{}")
        text = open(os.path.join(m.get("dir") or "", "content.md"), encoding="utf-8").read() if m.get("dir") else ""
        check("an archived PDF is read as a PDF, not decoded as HTML",
              "ARCHIVED-PDF-MARKER" in text and "%PDF" not in text, "%s %s" % (m.get("status"), text[:60]))
        tab = (m.get("signals") or {}).get("tables") or {}
        if importlib.util.find_spec("pymupdf4llm") and importlib.util.find_spec("onnxruntime"):
            check("an archived PDF's tables are the read's: laid out, and in the manifest",
                  tab.get("pages") == "2" and any(ln.startswith("|") and "Area 1" in ln and "7.25" in ln and "3.75" in ln
                                                  for ln in text.splitlines()), "%s %r" % (tab, text[-300:]))
        else:
            check.skip("an archived PDF's tables", "no layout model in the suite's Python")
    except ImportError:
        check.skip("an archived PDF", "pymupdf is not installed here")

    # ------------------------------------------------ an archived page that comes gzipped
    # Wayback's id_ hands the payload as the site sent it; urllib unpacks nothing, and Crunchbase's
    # copy was decoded as KOI8-R: 199 KB of mojibake answered as `ok`
    import gzip as _gzip
    from harness import serve as _serve
    arch_page = ("<!doctype html><html><head><meta charset='utf-8'><title>Archived</title></head><body><article>"
                 "<h1>Archived</h1>" + "<p>ARCHIVE-GZ-MARKER Эту страницу хранит только архив, и она пришла сжатой.</p>" * 30
                 + "</article></body></html>").encode("utf-8")

    def cdx(h):
        import urllib.parse as _up
        want = _up.parse_qs(_up.urlsplit(h.path).query).get("url", [""])[0]
        body = ("20200101000000 %s\n" % want).encode("utf-8")
        h.send_response(200)
        h.send_header("Content-Type", "text/plain")
        h.send_header("Content-Length", str(len(body)))
        h.end_headers()
        h.wfile.write(body)
    snap = "/web/20200101000000id_/https://example.com/"
    arch = _serve({"/cdx/search/cdx": cdx,
                   snap + "gz-header": (200, {"Content-Type": "text/html", "Content-Encoding": "gzip"}, _gzip.compress(arch_page)),
                   snap + "gz-bare": (200, {"Content-Type": "text/html"}, _gzip.compress(arch_page)),
                   snap + "br": (200, {"Content-Type": "text/html", "Content-Encoding": "br"}, os.urandom(3000))})
    spec_gz = importlib.util.spec_from_file_location("rp_status_gz", SCRIPT)
    mod_gz = importlib.util.module_from_spec(spec_gz)          # the check above replaced its module's wayback()
    spec_gz.loader.exec_module(mod_gz)
    try:
        mod_gz.WAYBACK_URL = arch.url("")
        mod_gz.budget.start(mod_gz.budget.SECONDS)
        got = {k: mod_gz.archived_text("https://example.com/" + k, mod_gz.caps(), mkdtemp(prefix="rp-gz-"))
               for k in ("gz-header", "gz-bare", "br")}
        ok_gz = all("ARCHIVE-GZ-MARKER" in (got[k][0] or "") and "Эту страницу хранит" in got[k][0]
                    for k in ("gz-header", "gz-bare"))
        check("an archived page sent gzipped, with the header or without it, is read as its text",
              ok_gz, "; ".join("%s: %r" % (k, (got[k][0] or got[k][5])[:60]) for k in ("gz-header", "gz-bare")))
        check("one that cannot be unpacked is no text, with the reason, not mojibake",
              not got["br"][0] and "unpack" in (got["br"][5] or ""), repr(got["br"][5])[:100])
    finally:
        arch.close()

    # ------------------------------------------------ too big is a status, not a crash
    mod.MAX_DOWNLOAD = 1000
    out = io.StringIO()
    old, sys.stdout = sys.stdout, out
    try:
        mod.main([s.public.url("/gallery"), "--json", "--refresh"])
    finally:
        sys.stdout = old
    m = json.loads(out.getvalue() or "{}")
    limit = str((m.get("signals") or {}).get("limit") or "")
    check("a body over the cap is too_large, with the cap named",
          m.get("status") == "too_large" and "cap" in limit, "%s: %s" % (m.get("status"), limit[:70]))

    # ------------------------------------------------ no data: payload anywhere
    for flags in ((), ("--deny-images",)):
        r = run_read(s.public.url("/inline"), *flags)
        blob = r.text + "".join(r.file(n) for n in ("content.md", "page.md", "manifest.json"))
        run = max([len(x) for x in re.findall(r"[A-Za-z0-9+/=]{100,}", blob)] or [0])
        check("%s: no base64 payload in the answer, the text or the manifest" % (" ".join(flags) or "pictures on"),
              run < 300 and "INLINE-MARKER" in r.file("content.md"), "longest base64-like run %d" % run)

    # ------------------------------------------------ a failure is not kept for 15 minutes
    for path in ("/flip-drop", "/flip-503", "/flip-429"):
        r_[path].failing = True
        first = run_read(s.public.url(path))
        r_[path].failing = False
        again = run_read(s.public.url(path), reuse=first)
        check("%s: the failure is not served from the cache" % path,
              status(first) != "ok" and status(again) == "ok" and "FLIP-OK" in again.file("content.md"),
              "%s then %s (%s)" % (status(first), status(again), again.manifest.get("cache")))
    first = run_read(s.public.url("/404"))
    again = run_read(s.public.url("/404"), reuse=first)
    check("not_found is a real answer and is kept", again.manifest.get("cache") == "hit", str(again.manifest.get("cache")))

    # ------------------------------------------------ advice never repeats the flag just given
    r = run_read(s.public.url("/wall/en") + "?token=abc123", "--allow-external")
    check("a refused --allow-external is not advised again", "--allow-external" not in (r.manifest.get("advice") or "")
          and "--force-external" in (r.manifest.get("advice") or ""), (r.manifest.get("advice") or "")[:80])

    # ------------------------------------------------ a read the harness has to stop leaves its threads' stacks
    # Once in CI a read of /decision-menu?token=... with --alternate did not end in the harness's 240 s, and the log
    # said nothing of where it sat. A stub read that never ends, its stderr in the read's
    # stderr.log as while a page is read: both its threads must be in the report
    stub = os.path.join(mkdtemp(prefix="rp-stub-"), "stuck_read.py")
    with open(stub, "w", encoding="utf-8") as f:
        f.write("import sys, threading\nsys.path.insert(0, %r)\nimport readpage\n"
                "readpage.stacks_later()            # what main() does first\n"
                "readpage.quiet_stderr()            # stderr into the read's stderr.log\n"
                "def helper_waits():\n    threading.Event().wait()\n"
                "threading.Thread(target=helper_waits, name='stub-helper', daemon=True).start()\n"
                "def stuck_here():\n    threading.Event().wait()\n"
                "stuck_here()\n" % os.path.dirname(SCRIPT))
    stacks, said = "", "the stub ended"
    try:
        run_read("http://127.0.0.1:9/never", timeout=8, script=stub)
    except subprocess.TimeoutExpired as e:
        stacks, said = getattr(e, "stacks", "") or "", str(e)
    except TypeError as e:
        said = "run_read: %s" % e
    check("a read the harness has to stop leaves every thread's stack in its report",
          "stuck_here" in stacks and "helper_waits" in stacks and "stuck_here" in said,
          (stacks or said)[-240:].replace("\n", " | "))
    # a read that has ended while a process it started holds its output open: the harness says so, and waits for
    # that process no longer than its own bounds (it waited until the process ended)
    stub2 = os.path.join(os.path.dirname(stub), "leaves_a_child.py")
    with open(stub2, "w", encoding="utf-8") as f:
        f.write("import subprocess, sys\n"
                "subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)'], stdin=subprocess.DEVNULL, "
                "stdout=sys.stdout, stderr=sys.stderr)\n")
    t_stub, said2 = time.time(), "the stub's read ended"
    try:
        run_read("http://127.0.0.1:9/never", timeout=5, script=stub2)
    except subprocess.TimeoutExpired as e:
        said2 = str(e)
    except TypeError as e:
        said2 = "run_read: %s" % e
    took2 = time.time() - t_stub
    check("a read that ended with a process of it holding its output: the harness says so and does not wait for it",
          "had ended" in said2 and took2 < 25, "%.0f s: %s" % (took2, said2[-160:]))
finally:
    s.stop()

sys.exit(check.done())
