"""Layers a page carries but keeps closed until the reader asks: a privacy centre with its list of ad partners,
a cookie declaration, and the menu a phone opens.

Real pages carry these out of sight (they are a big part of why a real page has thousands of elements); here
they sit at the end of the body, hidden, and a button or link opens them. Nothing in them is a record: the
names are made up and the links go to pages of their own.
"""

from __future__ import annotations

from .. import data as D
from ..html import el, esc, void
from . import frame as F

_PRIVACY = {
    "en": {
        "title": "Privacy settings",
        "intro": "We and our partners store and read information on your device to show ads, measure them and "
        "improve this site. Pick what you allow; you can change it at any time from the link at the foot of each page.",
        "purposes": "Purposes",
        "partners": "Partners ({n})",
        "partners_note": "Each partner asks for one or more of the purposes above.",
        "policy": "Privacy policy",
        "interest": "Legitimate interest",
        "accept": "Accept all",
        "reject": "Reject all",
        "save": "Save my choices",
        "close": "Close",
        "names": [
            "Keep and read data on your device",
            "Show plain ads",
            "Build an ad profile",
            "Show ads picked for you",
            "Build a content profile",
            "Show content picked for you",
            "Measure how ads do",
            "Measure how content does",
            "Learn about readers from figures",
            "Build and improve services",
        ],
        "whys": [
            "Small files and ids that let a site recognise this browser.",
            "Ads chosen from the page you are on and rough location only.",
            "What you read and click may be used to build a profile.",
            "Ads chosen from a profile built about you.",
            "What you read may be used to suggest more of it.",
            "Stories and videos chosen from a profile built about you.",
            "Counting views and clicks to report how ads did.",
            "Counting reads to report how pages did.",
            "Putting reports together from many readers.",
            "Using what was learned to fix and add features.",
        ],
    },
    "de": {
        "title": "Datenschutz-Einstellungen",
        "intro": "Wir und unsere Partner speichern und lesen Informationen auf Ihrem Gerät, um Werbung zu zeigen, "
        "zu messen und diese Seite zu verbessern. Wählen Sie, was Sie erlauben; ändern können Sie es jederzeit über "
        "den Link am Fuß jeder Seite.",
        "purposes": "Zwecke",
        "partners": "Partner ({n})",
        "partners_note": "Jeder Partner fragt nach einem oder mehreren der Zwecke oben.",
        "policy": "Datenschutzerklärung",
        "interest": "Berechtigtes Interesse",
        "accept": "Alle akzeptieren",
        "reject": "Alle ablehnen",
        "save": "Auswahl speichern",
        "close": "Schließen",
        "names": [
            "Daten auf dem Gerät speichern und lesen",
            "Einfache Werbung zeigen",
            "Werbeprofil erstellen",
            "Ausgewählte Werbung zeigen",
            "Inhaltsprofil erstellen",
            "Ausgewählte Inhalte zeigen",
            "Werbeerfolg messen",
            "Inhalte messen",
            "Leser über Statistiken verstehen",
            "Dienste entwickeln und verbessern",
        ],
        "whys": [
            "Kleine Dateien und Kennungen, an denen eine Seite diesen Browser erkennt.",
            "Werbung nur nach der Seite und dem ungefähren Ort.",
            "Was Sie lesen und anklicken, kann ein Profil ergeben.",
            "Werbung nach einem Profil über Sie.",
            "Was Sie lesen, kann weitere Vorschläge ergeben.",
            "Artikel und Videos nach einem Profil über Sie.",
            "Aufrufe und Klicks zählen, um über Werbung zu berichten.",
            "Lesevorgänge zählen, um über Seiten zu berichten.",
            "Berichte aus vielen Lesern zusammenstellen.",
            "Das Gelernte nutzen, um Funktionen zu verbessern.",
        ],
    },
    "vi": {
        "title": "Cài đặt quyền riêng tư",
        "intro": "Chúng tôi và các đối tác lưu và đọc thông tin trên thiết bị của bạn để hiển thị quảng cáo, đo lường "
        "và cải thiện trang. Hãy chọn những gì bạn cho phép; bạn có thể đổi lại bất cứ lúc nào ở cuối mỗi trang.",
        "purposes": "Mục đích",
        "partners": "Đối tác ({n})",
        "partners_note": "Mỗi đối tác yêu cầu một hoặc nhiều mục đích ở trên.",
        "policy": "Chính sách bảo mật",
        "interest": "Lợi ích hợp pháp",
        "accept": "Chấp nhận tất cả",
        "reject": "Từ chối tất cả",
        "save": "Lưu lựa chọn",
        "close": "Đóng",
        "names": [
            "Lưu và đọc dữ liệu trên thiết bị",
            "Hiển thị quảng cáo cơ bản",
            "Tạo hồ sơ quảng cáo",
            "Hiển thị quảng cáo phù hợp",
            "Tạo hồ sơ nội dung",
            "Hiển thị nội dung phù hợp",
            "Đo hiệu quả quảng cáo",
            "Đo hiệu quả nội dung",
            "Hiểu người xem qua số liệu",
            "Phát triển và cải thiện dịch vụ",
        ],
        "whys": [
            "Tệp nhỏ và mã giúp trang nhận ra trình duyệt này.",
            "Quảng cáo chỉ dựa trên trang đang xem và vị trí gần đúng.",
            "Những gì bạn xem và bấm có thể tạo thành hồ sơ.",
            "Quảng cáo chọn theo hồ sơ về bạn.",
            "Những gì bạn xem có thể dùng để gợi ý thêm.",
            "Tin và video chọn theo hồ sơ về bạn.",
            "Đếm lượt xem và lượt bấm để báo cáo quảng cáo.",
            "Đếm lượt đọc để báo cáo các trang.",
            "Tổng hợp báo cáo từ nhiều người xem.",
            "Dùng điều đã học để sửa và thêm tính năng.",
        ],
    },
    "th": {
        "title": "ตั้งค่าความเป็นส่วนตัว",
        "intro": "เราและพาร์ทเนอร์จัดเก็บและอ่านข้อมูลบนอุปกรณ์ของคุณเพื่อแสดงโฆษณา วัดผล และปรับปรุงเว็บไซต์ "
        "เลือกสิ่งที่คุณอนุญาตได้ และเปลี่ยนได้ทุกเมื่อจากลิงก์ท้ายหน้า",
        "purposes": "วัตถุประสงค์",
        "partners": "พาร์ทเนอร์ ({n})",
        "partners_note": "พาร์ทเนอร์แต่ละรายขอวัตถุประสงค์ข้างต้นอย่างน้อยหนึ่งข้อ",
        "policy": "นโยบายความเป็นส่วนตัว",
        "interest": "ประโยชน์โดยชอบด้วยกฎหมาย",
        "accept": "ยอมรับทั้งหมด",
        "reject": "ปฏิเสธทั้งหมด",
        "save": "บันทึกการเลือก",
        "close": "ปิด",
        "names": [
            "จัดเก็บและอ่านข้อมูลบนอุปกรณ์",
            "แสดงโฆษณาพื้นฐาน",
            "สร้างโปรไฟล์โฆษณา",
            "แสดงโฆษณาที่เลือกให้คุณ",
            "สร้างโปรไฟล์เนื้อหา",
            "แสดงเนื้อหาที่เลือกให้คุณ",
            "วัดผลโฆษณา",
            "วัดผลเนื้อหา",
            "เข้าใจผู้ชมจากสถิติ",
            "พัฒนาและปรับปรุงบริการ",
        ],
        "whys": [
            "ไฟล์เล็กและรหัสที่ทำให้เว็บไซต์จำเบราว์เซอร์นี้ได้",
            "โฆษณาตามหน้าที่ดูและตำแหน่งโดยประมาณเท่านั้น",
            "สิ่งที่คุณดูและคลิกอาจนำไปสร้างโปรไฟล์",
            "โฆษณาที่เลือกจากโปรไฟล์ของคุณ",
            "สิ่งที่คุณดูอาจใช้แนะนำเนื้อหาเพิ่ม",
            "บทความและวิดีโอที่เลือกจากโปรไฟล์ของคุณ",
            "นับการดูและการคลิกเพื่อรายงานผลโฆษณา",
            "นับการอ่านเพื่อรายงานผลของหน้า",
            "รวบรวมรายงานจากผู้ชมจำนวนมาก",
            "นำสิ่งที่เรียนรู้มาแก้ไขและเพิ่มฟีเจอร์",
        ],
    },
}

_PARTNER_ENDS = ["Media", "Ads", "Analytics", "Data", "Exchange", "Labs", "Digital", "Audience", "Metrics", "Group"]


def _words(table: dict, v) -> dict:
    return table.get(v.lang) or table["en"]


def privacy_centre(v, partners: int) -> str:
    """A privacy centre with its purposes and a long list of ad partners (each with its own switch)."""
    c, w = v.c, _words(_PRIVACY, v)
    r = D.rng(v.seed, v.site.name, "partners")
    purposes = "".join(
        el(
            "li",
            c("pc-purpose"),
            el(
                "div",
                c("pc-purpose-text"),
                el("h4", None, esc(name)) + el("p", None, esc(why)),
            )
            + el(
                "label",
                c("pc-switch"),
                void("input", None, type="checkbox", name=f"purpose-{i + 1}", role="switch")
                + el("span", c("sr-only"), esc(name)),
            ),
        )
        for i, (name, why) in enumerate(zip(w["names"], w["whys"], strict=True))
    )
    seen: set = set()
    rows = []
    while len(rows) < partners:
        name = f"{D.made_up_word(r)} {r.choice(_PARTNER_ENDS)}"
        if name in seen:
            continue
        seen.add(name)
        key = F.slug(name)
        rows.append(
            el(
                "li",
                c("pc-partner"),
                el(
                    "label",
                    None,
                    void("input", None, type="checkbox", name=f"partner-{key}") + el("span", None, esc(name)),
                )
                + el("a", c("pc-policy"), esc(w["policy"]), href=f"/privacy/partners/{key}"),
            )
        )
    body = el("section", c("pc-sec"), el("h3", None, esc(w["purposes"])) + el("ul", c("pc-purposes"), purposes)) + el(
        "section",
        c("pc-sec"),
        el("h3", None, esc(w["partners"].format(n=partners)))
        + el("p", None, esc(w["partners_note"]))
        + el("ul", c("pc-partners"), "".join(rows)),
    )
    foot = (
        el("button", c("btn", "btn-line"), esc(w["reject"]), type="button", data_consent="needed")
        + el("button", c("btn", "btn-line"), esc(w["save"]), type="button", data_consent="some")
        + el("button", c("btn"), esc(w["accept"]), type="button", data_consent="all")
    )
    close = el(
        "button",
        c("pc-close"),
        F.use(c, "i-close") + el("span", c("sr-only"), esc(w["close"])),
        type="button",
        aria_controls="privacy-centre",
    )
    panel = el(
        "div",
        c("pc-panel"),
        el("div", c("pc-head"), el("h2", None, esc(w["title"])) + close + el("p", None, esc(w["intro"])))
        + el("div", c("pc-body"), body)
        + el("div", c("pc-foot"), foot),
    )
    return el(
        "div",
        c("pc"),
        panel,
        id="privacy-centre",
        role="dialog",
        aria_modal="true",
        aria_label=w["title"],
        hidden="hidden",
        data_layer="",
    )


def privacy_link(v) -> str:
    """The button at the foot of the page that opens the privacy centre."""
    w = _words(_PRIVACY, v)
    return el("button", v.c("pc-open"), esc(w["title"]), type="button", aria_controls="privacy-centre")


_COOKIES = {
    "en": {
        "title": "Cookie declaration",
        "intro": "This site uses cookies. Below is every cookie it sets, who sets it, why and for how long.",
        "kinds": [
            ("Necessary", "Needed for the site to work: pages, forms and your choices here."),
            ("Preferences", "Remember how you like the site, such as your language."),
            ("Statistics", "Count visits and clicks so the site can be improved."),
            ("Marketing", "Follow visits across sites to show ads."),
        ],
        "cols": ("Name", "Provider", "Purpose", "Expiry"),
        "whys": [
            "Keeps you signed in between pages.",
            "Stores your cookie choices.",
            "Spreads load across servers.",
            "Remembers your language.",
            "Remembers the last page you read.",
            "Counts unique visitors.",
            "Tells one visit from the next.",
            "Records which links were clicked.",
            "Recognises the browser across sites.",
            "Shows ads you have not seen yet.",
        ],
        "expiry": ["Session", "1 day", "30 days", "6 months", "1 year", "2 years"],
        "close": "Close",
        "open": "Cookie declaration",
    },
    "de": {
        "title": "Cookie-Erklärung",
        "intro": "Diese Seite verwendet Cookies. Unten steht jedes Cookie, wer es setzt, wozu und wie lange.",
        "kinds": [
            ("Notwendig", "Für den Betrieb nötig: Seiten, Formulare und Ihre Auswahl hier."),
            ("Präferenzen", "Merken sich, wie Sie die Seite mögen, etwa die Sprache."),
            ("Statistiken", "Zählen Besuche und Klicks, damit die Seite besser wird."),
            ("Marketing", "Verfolgen Besuche über Seiten hinweg, um Werbung zu zeigen."),
        ],
        "cols": ("Name", "Anbieter", "Zweck", "Ablauf"),
        "whys": [
            "Hält Sie zwischen Seiten angemeldet.",
            "Speichert Ihre Cookie-Auswahl.",
            "Verteilt die Last auf Server.",
            "Merkt sich Ihre Sprache.",
            "Merkt sich die zuletzt gelesene Seite.",
            "Zählt einzelne Besucher.",
            "Unterscheidet einen Besuch vom nächsten.",
            "Hält fest, welche Links geklickt wurden.",
            "Erkennt den Browser über Seiten hinweg.",
            "Zeigt Werbung, die Sie noch nicht gesehen haben.",
        ],
        "expiry": ["Sitzung", "1 Tag", "30 Tage", "6 Monate", "1 Jahr", "2 Jahre"],
        "close": "Schließen",
        "open": "Cookie-Erklärung",
    },
}


def cookie_declaration(v, cookies: int) -> str:
    """Every cookie the site sets, by kind, each in a table row (name, who sets it, why, how long)."""
    c, w = v.c, _words(_COOKIES, v)
    r = D.rng(v.seed, v.site.name, "cookies")
    own = v.site.brand
    per = [cookies // 4 + (1 if i < cookies % 4 else 0) for i in range(4)]
    head = el("thead", None, el("tr", None, "".join(el("th", None, esc(x), scope="col") for x in w["cols"])))
    groups = []
    for k, ((kind, about), n) in enumerate(zip(w["kinds"], per, strict=True)):
        rows = []
        for _ in range(n):
            name = f"_{D.made_up_word(r, (1, 2)).lower()}_{r.choice('abcdefghk')}{r.randint(1, 99)}"
            who = own if k < 2 or r.random() < 0.3 else f"{D.made_up_word(r)} {r.choice(_PARTNER_ENDS)}"
            why = w["whys"][min(len(w["whys"]) - 1, k * 2 + r.randint(0, 2))]
            rows.append(
                el(
                    "tr",
                    None,
                    el("td", None, el("code", None, esc(name)))
                    + el("td", None, esc(who))
                    + el("td", None, esc(why))
                    + el("td", None, esc(r.choice(w["expiry"]))),
                )
            )
        table = el("table", c("cd-table"), head + el("tbody", None, "".join(rows)))
        summary = el("summary", None, esc(kind) + " " + el("span", c("cd-n"), f"({n})"))
        groups.append(el("details", c("cd-kind"), summary + el("p", None, esc(about)) + table))
    close = el(
        "button",
        c("cd-close"),
        F.use(c, "i-close") + el("span", c("sr-only"), esc(w["close"])),
        type="button",
        aria_controls="cookie-declaration",
    )
    return el(
        "div",
        c("cd"),
        el(
            "div",
            c("cd-panel"),
            el("h2", None, esc(w["title"])) + close + el("p", None, esc(w["intro"])) + "".join(groups),
        ),
        id="cookie-declaration",
        role="dialog",
        aria_label=w["title"],
        hidden="hidden",
        data_layer="",
    )


def privacy_page_link(v) -> str:
    """A plain link to the privacy settings page (a site with no privacy centre of its own)."""
    return el("a", v.c("privacy-link"), esc(_words(_PRIVACY, v)["title"]), href="/privacy")


def cookie_page_link(v) -> str:
    """A plain link to the cookie page (a site with no cookie declaration of its own)."""
    return el("a", v.c("cookie-link"), esc(_words(_COOKIES, v)["open"]), href="/cookies")


def cookie_link(v) -> str:
    w = _words(_COOKIES, v)
    return el("button", v.c("cd-open"), esc(w["open"]), type="button", aria_controls="cookie-declaration")


_PHONE = {
    "en": {"menu": "Menu", "close": "Close", "more": "Show more of {x}", "all": "All of {x}"},
    "de": {"menu": "Menü", "close": "Schließen", "more": "Mehr aus {x}", "all": "Alles aus {x}"},
    "vi": {"menu": "Danh mục", "close": "Đóng", "more": "Xem thêm {x}", "all": "Tất cả {x}"},
    "th": {"menu": "เมนู", "close": "ปิด", "more": "ดูเพิ่มใน {x}", "all": "ทั้งหมดใน {x}"},
    "ja": {"menu": "メニュー", "close": "閉じる", "more": "{x}をもっと見る", "all": "{x}すべて"},
}


def phone_menu(v, sections: list) -> str:
    """The menu a phone opens: every section, each folding out to its pages (``sections``: (name, href, pages)
    with pages as (name, href))."""
    c, w = v.c, _words(_PHONE, v)
    items = []
    for i, (name, href, pages) in enumerate(sections):
        sub_id = f"pm-sub-{i + 1}"
        subs = el("li", None, el("a", c("pmn-all"), esc(w["all"].format(x=name)), href=href)) + "".join(
            el("li", None, el("a", None, esc(x), href=h)) for x, h in pages
        )
        toggle = el(
            "button",
            c("pmn-more"),
            F.use(c, "i-chevron") + el("span", c("sr-only"), esc(w["more"].format(x=name))),
            type="button",
            aria_controls=sub_id,
            aria_expanded="false",
        )
        items.append(
            el(
                "li",
                c("pmn-item"),
                el("a", c("pmn-link"), esc(name), href=href)
                + toggle
                + el("ul", c("pmn-sub"), subs, id=sub_id, hidden="hidden", data_layer=""),
            )
        )
    close = el(
        "button",
        c("pmn-close"),
        F.use(c, "i-close") + el("span", c("sr-only"), esc(w["close"])),
        type="button",
        aria_controls="phone-menu",
    )
    return el(
        F.landmark(v, "nav"),
        c("pmn"),
        el("div", c("pmn-head"), el("strong", None, esc(w["menu"])) + close) + el("ul", c("pmn-list"), "".join(items)),
        id="phone-menu",
        aria_label=w["menu"],
        hidden="hidden",
        data_layer="",
    )


def sections_of(v, per: int, prefix: str = "") -> list:
    """The site's sections, each with ``per`` pages made from the site's words (for the phone menu)."""
    r = D.rng(v.seed, v.site.name, "phone-menu")
    out = []
    for cat in v.look.categories:
        base = f"{prefix}/{F.slug(cat)}"
        pages = [(x, f"{base}/{F.slug(x)}") for x in r.sample(v.look.words, min(per, len(v.look.words)))]
        out.append((cat, base, pages))
    return out


# How many ad partners a site's privacy centre lists and how many cookies its declaration lists.
# Only the news site has a privacy centre with ad partners, and only the events site a cookie declaration.
PARTNERS = {"news": 200}
COOKIES = {"events": 160}
# Where a site's sections live (the phone menu links under it; only the news site has one).
SECTION_ROOT = {"news": "/section"}

BLOCKS = {
    ("layer", "privacy"): lambda v, sk, m, with_side: privacy_centre(v, PARTNERS[v.site.name]),
    ("layer", "cookies"): lambda v, sk, m, with_side: cookie_declaration(v, COOKIES[v.site.name]),
    ("layer", "sections"): lambda v, sk, m, with_side: phone_menu(v, sections_of(v, 10, SECTION_ROOT[v.site.name])),
}
SIDE: dict = {}
MAIN: dict = {}
ABOVE: dict = {}
SKELETONS: tuple = ()  # its rules go to every new skeleton (render adds them)

CSS = """
.{pc},.{cd}{position:fixed;inset:0;z-index:90;background:rgba(15,23,42,.55);display:grid;place-items:center;
  padding:1rem}
.{pc}[hidden],.{cd}[hidden],.{pmn}[hidden]{display:none}
.{pc-panel},.{cd-panel}{background:#fff;color:var(--ink);width:min(760px,100%);max-height:88vh;overflow:auto;
  border-radius:var(--radius);box-shadow:var(--shadow-lg)}
.{pc-head},.{pc-foot}{padding:1rem 1.25rem;position:relative}
.{pc-head} h2,.{cd-panel} h2{margin:0 2rem .5rem 0;font-size:20px}
.{pc-head} p{margin:0;font-size:14px;color:var(--muted)}
.{pc-close},.{cd-close},.{pmn-close}{position:absolute;top:.8rem;right:.8rem;border:0;background:none;
  cursor:pointer;color:inherit}
.{pc-body}{padding:0 1.25rem}
.{pc-sec} h3{font-size:15px;margin:1rem 0 .5rem}
.{pc-purposes},.{pc-partners}{list-style:none;margin:0;padding:0}
.{pc-purpose}{display:flex;justify-content:space-between;gap:1rem;padding:.6rem 0;border-top:1px solid var(--line)}
.{pc-purpose} h4{margin:0;font-size:14px}
.{pc-purpose} p{margin:.2rem 0 0;font-size:13px;color:var(--muted)}
.{pc-partners}{columns:2 260px;column-gap:1.5rem}
.{pc-partner}{display:flex;justify-content:space-between;gap:.5rem;padding:.3rem 0;font-size:13px;
  break-inside:avoid}
.{pc-policy}{color:var(--muted);font-size:12px}
.{pc-foot}{display:flex;flex-wrap:wrap;justify-content:flex-end;gap:.5rem;border-top:1px solid var(--line);
  position:sticky;bottom:0;background:#fff}
.{pc-open},.{cd-open}{border:0;background:none;padding:0;color:inherit;text-decoration:underline;cursor:pointer;
  font:inherit}
.{cd-panel}{padding:1.25rem;position:relative}
.{cd-kind}{border-top:1px solid var(--line);padding:.6rem 0}
.{cd-kind} summary{cursor:pointer;font-weight:700}
.{cd-n}{color:var(--muted);font-weight:400}
.{cd-table}{width:100%;border-collapse:collapse;font-size:13px;margin-top:.4rem}
.{cd-table} th,.{cd-table} td{text-align:left;padding:.35rem .4rem;border-bottom:1px solid var(--line);
  vertical-align:top}
.{pmn}{position:fixed;inset:0 auto 0 0;width:min(340px,88vw);z-index:85;background:#fff;color:var(--ink);
  overflow:auto;box-shadow:var(--shadow-lg)}
.{pmn-head}{display:flex;align-items:center;justify-content:space-between;padding:1rem;
  border-bottom:1px solid var(--line);position:relative}
.{pmn-list},.{pmn-sub}{list-style:none;margin:0;padding:0}
.{pmn-item}{display:grid;grid-template-columns:1fr auto;border-bottom:1px solid var(--line)}
.{pmn-link}{padding:.75rem 1rem;color:inherit;text-decoration:none;font-weight:600}
.{pmn-more}{border:0;background:none;padding:0 1rem;cursor:pointer;color:inherit}
.{pmn-sub}{grid-column:1/-1;padding:0 0 .5rem 1.5rem}
.{pmn-sub} a{display:block;padding:.35rem 0;color:inherit;text-decoration:none;font-size:14px}
@media (max-width:640px){
.{pc-partners}{columns:1}
.{cd-table} th:nth-child(3),.{cd-table} td:nth-child(3){display:none}
}
"""
