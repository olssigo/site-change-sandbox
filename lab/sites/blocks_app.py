"""App-like sites: a community forum and a marketplace, both built mobile first.

The forum keeps a thin bar on top, its boards in a panel that waits at the end of
the page, the list in one dense column and a tab bar at the bottom. The
marketplace stacks a promotion strip, a busy header, a category menu down the
left, banners and a flash sale above the list, and a footer of services. Drawn
from the seed, the site and the page (the flash-sale clock also from the step);
none of it is a record.
"""

from __future__ import annotations

from .. import data as D
from .. import images
from ..html import el, esc, void
from . import frame as F
from . import layers as L
from .text import FOOTER_NOTE

SKELETONS = ("community", "marketplace")

_FORUM = {
    "new_topic": "Neues Thema",
    "alerts": "Benachrichtigungen",
    "profile": "Mein Profil",
    "boards": "Alle Foren",
    "boards_note": "Foren und Unterforen",
    "tabs": [
        ("Start", "/", "i-home"),
        ("Suche", "/search", "i-search"),
        ("Neu", "/new", "i-plus"),
        ("Nachrichten", "/messages", "i-chat"),
        ("Profil", "/me", "i-user"),
    ],
    "mark_read": "Alle als gelesen markieren",
    "order": "Sortieren",
    "orders": ["Letzte Antwort", "Neueste Themen", "Meiste Antworten", "Meiste Aufrufe"],
    "stats": "Statistik",
    "stat_names": ["Themen", "Beiträge", "Mitglieder"],
    "newest": "Neuestes Mitglied",
    "online": "Wer ist online?",
    "online_note": "{n} Mitglieder und {g} Gäste sind gerade online",
    "rules": "Bitte beachte die Forenregeln, bevor du ein neues Thema eröffnest.",
    "groups": ["Administratoren", "Moderatoren", "Stammgäste", "Mitglieder", "Neulinge"],
    "legend": "Legende",
    "birthdays": "Heute haben Geburtstag",
    "index": "Forenübersicht",
    "topics": "Themen",
    "posts": "Beiträge",
    "last_post": "Letzter Beitrag",
    "by": "von",
    "jump": "Gehe zu",
    "jump_go": "Los",
    "board_notes": [
        "Alles rund um {x}",
        "Eure Fragen zu {x}",
        "Hier wird über {x} geplaudert",
        "Tipps und Tricks: {x}",
        "Zeigt her, was ihr habt: {x}",
    ],
    "board_kinds": [
        "Fragen",
        "Tipps",
        "Erfahrungen",
        "Vorstellung",
        "Marktplatz",
        "Archiv",
        "Plauderecke",
        "Projekte",
        "Hilfe",
    ],
}
_MARKET = {
    "promo": "ดาวน์โหลดแอปวันนี้ รับส่วนลด 100 บาท",
    "promo_cta": "รับโค้ด",
    "top_links": [
        ("ขายสินค้ากับเรา", "/seller"),
        ("ดาวน์โหลดแอป", "/app"),
        ("ช่วยเหลือ", "/help"),
        ("เข้าสู่ระบบ", "/login"),
        ("สมัครสมาชิก", "/join"),
    ],
    "cats": "หมวดหมู่ทั้งหมด",
    "flash": "แฟลชเซลล์",
    "ends_in": "สิ้นสุดใน",
    "see_all": "ดูทั้งหมด",
    "sold": "ขายแล้ว",
    "discover": "สินค้าแนะนำประจำวัน",
    "more": "ดูเพิ่มเติม",
    "sold_n": "ขายแล้ว {n} ชิ้น",
    "tabs": [
        ("หน้าแรก", "/", "i-home"),
        ("หมวดหมู่", "/c", "i-grid"),
        ("ไลฟ์", "/live", "i-play"),
        ("แจ้งเตือน", "/alerts", "i-bell"),
        ("ฉัน", "/me", "i-user"),
    ],
    "care": "บริการลูกค้า",
    "care_links": ["ศูนย์ช่วยเหลือ", "วิธีการสั่งซื้อ", "การคืนสินค้า", "ติดตามคำสั่งซื้อ", "ติดต่อเรา", "นโยบายการรับประกัน"],
    "pay": "ช่องทางชำระเงิน",
    "pays": ["บัตรเครดิต", "โอนผ่านธนาคาร", "เก็บเงินปลายทาง", "วอลเล็ต", "ผ่อนชำระ", "คิวอาร์โค้ด"],
    "ship": "บริการจัดส่ง",
    "ships": ["ส่งด่วน", "ส่งไว", "ส่งถึงบ้าน", "จุดรับสินค้า"],
    "app": "ดาวน์โหลดแอป",
    "follow": "ติดตามเรา",
    "sub": "{x}ยอดนิยม",
}

WORDS = {"forum": _FORUM, "market": _MARKET}


def words(v) -> dict:
    return WORDS.get(f"{v.site.name}@{v.lang}") or WORDS[v.site.name]


def _logo(v, cls: str, color=None) -> str:
    return el(
        "a",
        v.c(cls),
        images.logo_svg(v.site.brand, v.site.name, color or v.look.logo_color),
        href="/",
        aria_label=v.site.brand,
    )


def _tab_bar(v) -> str:
    c, w = v.c, words(v)
    links = "".join(
        el("a", c("tb-link", "is-on" if i == 0 else None), F.use(c, icon) + el("span", None, esc(name)), href=href)
        for i, (name, href, icon) in enumerate(w["tabs"])
    )
    return el("div", c("tab-bar"), links, id="tab-bar", role="navigation", aria_label=v.ft["menu"])


def tab_bar(v, sk, m, with_side) -> str:
    return _tab_bar(v)


# --- the forum ----------------------------------------------------------------------------------


def appbar(v, sk, m, with_side) -> str:
    """The thin bar: the boards button, the logo, search, a new topic, alerts, the reader's picture."""
    c, t, w = v.c, v.ft, words(v)
    r = D.rng(v.seed, v.site.name, "appbar")
    me = D.token(v.seed, v.site.name, "me", length=8)
    search = el(
        "form",
        c("ab-search"),
        F.use(c, "i-search")
        + void("input", None, type="search", name="q", placeholder=t["search_hint"], aria_label=t["search"]),
        action="/search",
        role="search",
    )
    return el(
        "div",
        c("appbar"),
        el(
            "div",
            c("ab-row"),
            el(
                "button",
                c("ab-btn"),
                F.use(c, "i-menu") + el("span", c("sr-only"), esc(w["boards"])),
                type="button",
                aria_controls="drawer",
                aria_expanded="false",
            )
            + _logo(v, "ab-logo")
            + search
            + el("a", c("ab-new"), F.use(c, "i-plus") + el("span", None, esc(w["new_topic"])), href="/new")
            + el(
                "a",
                c("ab-btn"),
                F.use(c, "i-bell")
                + el("span", c("ab-dot"), str(r.randint(1, 9)))
                + el("span", c("sr-only"), esc(w["alerts"])),
                href="/alerts",
            )
            + el(
                "a",
                c("ab-me"),
                void("img", None, src=f"/static/avatar/{me}.svg", alt=w["profile"], width="32", height="32"),
                href="/me",
            ),
        ),
    )


def forum_tools(v, total) -> str:
    c, w = v.c, words(v)
    order = el(
        "select",
        None,
        "".join(el("option", None, esc(x), value=str(i)) for i, x in enumerate(w["orders"])),
        name="sort",
        aria_label=w["order"],
    )
    return el(
        "div",
        c("ft"),
        el("a", c("ft-new"), F.use(c, "i-plus") + esc(w["new_topic"]), href="/new")
        + el("button", c("ft-read"), F.use(c, "i-check") + esc(w["mark_read"]), type="button")
        + order
        + el("p", c("ft-rules"), esc(w["rules"])),
    )


def forum_stats(v, m) -> str:
    """The board's numbers and who is around (made-up names that never post in the list)."""
    c, w = v.c, words(v)
    r = D.rng(v.seed, v.site.name, "stats")
    nums = "".join(
        el(
            "div",
            c("fs-num"),
            el("dt", None, esc(name)) + el("dd", None, D.fmt_int(r.randint(10_000, 900_000), v.lang)),
        )
        for name in w["stat_names"]
    )
    newest = f"{D.made_up_word(r).lower()}{r.randint(100, 999)}"
    nums += el(
        "div",
        c("fs-num"),
        el("dt", None, esc(w["newest"])) + el("dd", None, el("a", None, esc(newest), href=f"/u/{newest}")),
    )
    # A busy board names everyone who is around, coloured by their group.
    people = [f"{D.made_up_word(r).lower()}{r.randint(100, 999)}" for _ in range(r.randint(150, 190))]
    groups = w["groups"]
    online = ", ".join(
        el("a", c("fs-user", f"fs-g{min(r.randint(0, 40), len(groups) - 1)}"), esc(p), href=f"/u/{p}") for p in people
    )
    legend = " · ".join(el("span", c("fs-user", f"fs-g{i}"), esc(g)) for i, g in enumerate(groups))
    born = [(f"{D.made_up_word(r).lower()}{r.randint(100, 999)}", r.randint(19, 71)) for _ in range(r.randint(4, 9))]
    birthdays = ", ".join(el("a", None, esc(n), href=f"/u/{n}") + f" ({age})" for n, age in born)
    return el(
        "div",
        c("fstats"),
        el("h2", None, esc(w["stats"]))
        + el("dl", c("fs-nums"), nums)
        + el("h2", None, esc(w["online"]))
        + el("p", c("fs-note"), esc(w["online_note"].format(n=len(people), g=r.randint(40, 400))))
        + el("p", c("fs-people"), online)
        + el("p", c("fs-legend"), el("b", None, esc(w["legend"]) + ":") + " " + legend)
        + el("h2", None, esc(w["birthdays"]))
        + el("p", c("fs-people"), birthdays),
    )


def _boards(v, r) -> list:
    """(category, [(board, href)]) for every category: the same boards the drawer and the index show."""
    w = words(v)
    return [
        (cat, [(f"{cat}: {kind}", f"/forum/{F.slug(cat)}/{F.slug(kind)}") for kind in r.sample(w["board_kinds"], 5)])
        for cat in v.look.categories
    ]


def forum_index(v, m) -> str:
    """The board index under the list: each board with its note, its numbers and who wrote last."""
    c, w = v.c, words(v)
    r = D.rng(v.seed, v.site.name, "index")
    cats = []
    for cat, boards in _boards(v, D.rng(v.seed, v.site.name, "boards")):
        rows = []
        for name, href in boards:
            kind = name.split(": ", 1)[1]
            who = f"{D.made_up_word(r).lower()}{r.randint(100, 999)}"
            day = r.randint(1, 21)
            rows.append(
                el(
                    "div",
                    c("fi-row"),
                    el("span", c("fi-icon"), F.use(c, "i-chat"))
                    + el(
                        "div",
                        c("fi-name"),
                        el("a", None, esc(name), href=href)
                        + el("small", None, esc(r.choice(w["board_notes"]).format(x=kind))),
                    )
                    + el(
                        "div",
                        c("fi-nums"),
                        el("span", None, f"{D.fmt_int(r.randint(40, 9000), v.lang)} {esc(w['topics'])}")
                        + el("span", None, f"{D.fmt_int(r.randint(400, 90000), v.lang)} {esc(w['posts'])}"),
                    )
                    + el(
                        "div",
                        c("fi-last"),
                        el("a", None, esc(D.made_up_word(r)), href=f"{href}#last")
                        + " "
                        + esc(w["by"])
                        + " "
                        + el("a", c("fs-user"), esc(who), href=f"/u/{who}")
                        + el("time", None, f"{day:02d}.12.2026", datetime=f"2026-12-{day:02d}"),
                    ),
                )
            )
        cats.append(
            el(
                "div",
                c("fi-cat"),
                el("div", c("fi-cat-head"), el("a", None, esc(cat), href=f"/forum/{F.slug(cat)}")) + "".join(rows),
            )
        )
    groups = "".join(
        el(
            "optgroup",
            None,
            "".join(el("option", None, esc(name), value=href) for name, href in boards),
            label=cat,
        )
        for cat, boards in _boards(v, D.rng(v.seed, v.site.name, "boards"))
    )
    jump = el(
        "form",
        c("fi-jump"),
        el("label", None, esc(w["jump"]), for_="jump")
        + el("select", None, groups, id="jump", name="f")
        + el("button", None, esc(w["jump_go"]), type="submit"),
        action="/jump",
    )
    return el("div", c("findex"), el("h2", None, esc(w["index"])) + "".join(cats) + jump)


def boards_drawer(v, sk, m, with_side) -> str:
    """Every board under its category, in a panel the bar's button opens (it waits at the end of the page)."""
    c, w = v.c, words(v)
    cats = "".join(
        el(
            "li",
            c("bd-cat"),
            el("a", c("bd-head"), esc(cat), href=f"/forum/{F.slug(cat)}")
            + el(
                "ul",
                c("bd-boards"),
                "".join(el("li", None, el("a", None, esc(name), href=href)) for name, href in boards),
            ),
        )
        for cat, boards in _boards(v, D.rng(v.seed, v.site.name, "boards"))
    )
    return el(
        "div",
        c("drawer"),
        el("p", c("bd-title"), esc(w["boards"]) + el("small", None, esc(w["boards_note"])))
        + el("div", c("bd-nav"), el("ul", c("bd-list"), cats), id="main-menu"),
        id="drawer",
        hidden="hidden",
        data_layer="",
    )


def forum_footer(v, sk, m, with_side) -> str:
    c, t = v.c, v.ft
    groups = "".join(
        el(
            "ul",
            c("ff-list"),
            el("li", c("ff-head"), esc(title))
            + "".join(el("li", None, el("a", None, esc(x), href=f"/info/{F.slug(x)}")) for x in links),
        )
        for title, links in t["foot_groups"]
    )
    legal = el(
        "p",
        c("ff-legal"),
        esc(t["rights"].format(brand=v.site.brand))
        + " · "
        + L.privacy_page_link(v)
        + " · "
        + el("span", c("lab-note"), FOOTER_NOTE + " · " + esc(v.site.tagline)),
    )
    return el("div", c("forum-foot"), el("div", c("ff-row"), groups) + legal, id="footer")


# --- the marketplace ---------------------------------------------------------------------------


def promo_strip(v, sk, m, with_side) -> str:
    c, w = v.c, words(v)
    return el(
        "a",
        c("mk-promo"),
        F.use(c, "i-phone") + el("span", None, esc(w["promo"])) + el("b", None, esc(w["promo_cta"])),
        href="/app",
    )


def market_header(v, sk, m, with_side) -> str:
    """Seller and help links, then the logo, the search with today's hot words, and the cart."""
    c, t, w = v.c, v.ft, words(v)
    r = D.rng(v.seed, v.site.name, "hot")
    top = el("div", c("mk-links"), "".join(el("a", None, esc(n), href=h) for n, h in w["top_links"]))
    hot = el(
        "div",
        c("mk-hot"),
        "".join(el("a", None, esc(x), href=f"/search?q={F.slug(x)}") for x in r.sample(v.look.words, 8)),
    )
    search = el(
        "div",
        c("mk-find"),
        el(
            "form",
            c("mk-search"),
            void("input", None, type="search", name="q", placeholder=t["search_hint"], aria_label=t["search"])
            + el("button", None, F.use(c, "i-search") + el("span", c("sr-only"), esc(t["search"])), type="submit"),
            action="/search",
            role="search",
        )
        + hot,
    )
    cart = el(
        "a",
        c("mk-cart"),
        F.use(c, "i-cart") + el("span", c("mk-badge"), str(r.randint(1, 9))) + el("span", c("sr-only"), esc(t["cart"])),
        href="/cart",
    )
    return el(
        "div",
        c("mk-head"),
        el("div", c("mk-wrap"), top + el("div", c("mk-main"), _logo(v, "mk-logo", "#fff") + search + cart)),
        id="header",
    )


def market_categories(v, m) -> str:
    """The categories down the left, each opening a panel of what it holds (the site's main menu)."""
    c, w = v.c, words(v)
    r = D.rng(v.seed, v.site.name, "cats")
    icons = ("i-tag", "i-home", "i-phone", "i-heart", "i-play", "i-user", "i-cart", "i-star")
    items = "".join(
        el(
            "li",
            c("mc-item"),
            el("a", c("mc-link"), F.use(c, icon) + esc(cat), href=f"/c/{F.slug(cat)}")
            + el(
                "div",
                c("mc-fly"),
                el(
                    "ul",
                    None,
                    "".join(
                        el("li", None, el("a", None, esc(w["sub"].format(x=x)), href=f"/c/{F.slug(cat)}/{F.slug(x)}"))
                        for x in r.sample(v.look.words, 8)
                    ),
                ),
            ),
        )
        for icon, cat in zip(icons, v.look.categories, strict=True)
    )
    return el(
        "div",
        c("mk-cats"),
        el("p", c("mc-title"), F.use(c, "i-menu") + esc(w["cats"])) + el("ul", c("mc-list"), items),
        id="main-menu",
    )


def market_category_bar(v, m) -> str:
    """The categories as a bar across the top of the page, each dropping a panel of what it holds."""
    return market_categories(v, m).replace(f'class="{v.c("mk-cats")}"', f'class="{v.c("mk-cats", "mk-bar")}"', 1)


def market_banner(v, m) -> str:
    if v.page.key not in v.look.hero_pages:
        return ""
    return F.hero(v)


def flash_left(v) -> str:
    """The flash sale's clock: it runs with the experiment, one minute a step."""
    start = 2 * 3600 + int(D.token(v.seed, v.site.name, "flash"), 16) % 3600
    left = max(0, start - 60 * getattr(v, "step", 0))
    return f"{left // 3600:02d}:{left % 3600 // 60:02d}:{left % 60:02d}"


def flash_strip(v, m) -> str:
    """The flash sale above the list: its clock and a row of deals (not records)."""
    if v.page.key not in v.look.hero_pages:
        return ""
    c, w = v.c, words(v)
    tiles = ""
    for rid, href, item in F.lookalikes(v, "flash", 6):
        src = images.photo_url("sized", D.token(v.seed, "photo", rid, length=8), 200, 200)
        sold = int(rid[:2], 16) * 100 // 255
        tiles += el(
            "a",
            c("fl-tile"),
            void("img", None, src=src, alt="", width="200", height="200", loading="lazy")
            + el("span", c("fl-price"), esc(item["price"]))
            + el("span", c("fl-bar"), el("span", None, esc(f"{w['sold']} {sold}%"), style=f"width:{max(sold, 18)}%")),
            href=href,
        )
    head = el(
        "div",
        c("fl-head"),
        el("h2", None, F.use(c, "i-clock") + esc(w["flash"]))
        + el("span", c("fl-ends"), esc(w["ends_in"]) + " " + el("span", c("fl-clock"), flash_left(v), role="timer"))
        + el("a", None, esc(w["see_all"]), href="/flash-sale"),
    )
    return el("section", c("fl"), head + el("div", c("fl-row"), tiles), id="flash-sale", aria_label=w["flash"])


def market_discover(v, m) -> str:
    """The endless grid of picks under the page (each tile a picture, a name, a price and how many sold); like the
    other look-alike lists it stays off pages that list nothing (it could not keep clear of their titles)."""
    if not m.rails:
        return ""
    c, w = v.c, words(v)
    tiles = ""
    for rid, href, item in F.lookalikes(v, "discover", 48):
        src = images.photo_url("sized", D.token(v.seed, "photo", rid, length=8), 240, 240)
        sold = D.fmt_int(int(rid[:4], 16) % 9000 + 12, "th")
        tiles += el(
            "a",
            c("dc-tile"),
            el("div", c("dc-pic"), void("img", None, src=src, alt="", width="240", height="240", loading="lazy"))
            + el(
                "div",
                c("dc-body"),
                el("p", c("dc-name"), esc(item["title"]))
                + el(
                    "div",
                    c("dc-row"),
                    el("span", c("dc-price"), esc(item["price"]))
                    + el("span", c("dc-sold"), esc(w["sold_n"].format(n=sold))),
                ),
            ),
            href=href,
        )
    return el(
        "section",
        c("dc"),
        el("h2", c("dc-head"), esc(w["discover"]))
        + el("div", c("dc-grid"), tiles)
        + el("a", c("dc-more"), esc(w["more"]), href="/daily-discover"),
        aria_label=w["discover"],
    )


def market_footer(v, sk, m, with_side) -> str:
    c, t, w = v.c, v.ft, words(v)
    care = el(
        "ul",
        None,
        "".join(el("li", None, el("a", None, esc(x), href=f"/help/{i}")) for i, x in enumerate(w["care_links"])),
    )
    pays = el("ul", c("mf-chips"), "".join(el("li", None, el("span", None, esc(x))) for x in w["pays"]))
    ships = el("ul", c("mf-chips"), "".join(el("li", None, el("span", None, esc(x))) for x in w["ships"]))
    social = el(
        "ul",
        c("mf-social"),
        "".join(
            el("li", None, el("a", None, F.use(c, icon) + el("span", c("sr-only"), esc(name)), href=f"/go/{name}"))
            for icon, name in (("i-camera", "photos"), ("i-play", "videos"), ("i-chat", "chat"))
        ),
    )
    app = el("div", c("mf-app"), F._badge(c, t["app_a"], "phone") + F._badge(c, t["app_b"], "tablet"))
    cols = (
        el("div", None, el("h3", None, esc(w["care"])) + care)
        + el("div", None, el("h3", None, esc(w["pay"])) + pays + el("h3", None, esc(w["ship"])) + ships)
        + el("div", None, el("h3", None, esc(w["app"])) + app + el("h3", None, esc(w["follow"])) + social)
    )
    groups = "".join(
        el(
            "div",
            None,
            el("h3", None, esc(title))
            + el("ul", None, "".join(el("li", None, el("a", None, esc(x), href=f"/info/{F.slug(x)}")) for x in links)),
        )
        for title, links in t["foot_groups"]
    )
    legal = (
        el("p", None, esc(t["company"].format(brand=v.site.brand)))
        + el("p", None, esc(t["rights"].format(brand=v.site.brand)) + " · " + L.privacy_page_link(v))
        + el("p", c("lab-note"), FOOTER_NOTE + " · " + esc(v.site.tagline))
    )
    return el(
        "div",
        c("mk-foot"),
        el(
            "div",
            c("mk-wrap"),
            el("div", c("mf-cols"), cols) + el("div", c("mf-cols"), groups) + el("div", c("mf-legal"), legal),
        ),
        id="footer",
    )


BLOCKS = {
    ("appbar", ""): appbar,
    ("drawer", "boards"): boards_drawer,
    ("footer", "forum"): forum_footer,
    ("tabbar", ""): tab_bar,
    ("promo", ""): promo_strip,
    ("header", "market"): market_header,
    ("footer", "market"): market_footer,
}
SIDE = {"categories": market_categories}
MAIN = {
    "forum-stats": forum_stats,
    "forum-index": forum_index,
    "banner": market_banner,
    "flash": flash_strip,
    "category-bar": market_category_bar,
    "discover": market_discover,
}
ABOVE = {"tools": forum_tools}

CSS = """
.{appbar}{position:sticky;top:0;z-index:30;background:var(--head-bg);border-bottom:1px solid var(--line)}
.{ab-row}{display:flex;align-items:center;gap:.6rem;padding:.35rem .8rem;min-height:50px}
.{ab-btn}{position:relative;display:inline-grid;place-items:center;width:36px;height:36px;border:0;border-radius:8px;
  background:transparent;color:var(--ink)}
.{ab-dot}{position:absolute;top:2px;right:2px;min-width:16px;height:16px;border-radius:8px;background:var(--accent);
  color:#fff;font-size:10.5px;line-height:16px;text-align:center}
.{ab-logo} svg{height:26px;width:auto}
.{ab-search}{flex:1;display:flex;align-items:center;gap:.4rem;background:var(--soft);border-radius:8px;
  padding:0 .6rem;max-width:520px;margin-left:auto}
.{ab-search} input{border:0;background:transparent;padding:.45rem 0;flex:1;min-width:0;outline:0}
.{ab-new}{display:inline-flex;gap:.3rem;align-items:center;background:var(--brand);color:#fff;border-radius:8px;
  padding:.4rem .7rem;text-decoration:none;font-size:13.5px;font-weight:600}
.{ab-me} img{border-radius:50%;display:block}
.{ft}{display:flex;flex-wrap:wrap;gap:.5rem;align-items:center;margin:.4rem 0 .8rem}
.{ft-new},.{ft-read}{display:inline-flex;gap:.3rem;align-items:center;border:1px solid var(--line);border-radius:6px;
  background:#fff;padding:.35rem .6rem;font-size:13px;color:var(--ink);text-decoration:none}
.{ft-new}{background:var(--brand);color:#fff;border-color:var(--brand)}
.{ft} select{margin-left:auto;padding:.3rem;font-size:13px}
.{ft-rules}{flex-basis:100%;margin:0;font-size:12.5px;color:var(--muted)}
.{dc}{margin-top:2rem}
.{dc-head}{font-size:15px;margin:0;padding:.8rem;background:#fff;border-bottom:3px solid var(--brand);
  text-align:center;color:var(--brand);text-transform:uppercase}
.{dc-grid}{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:.5rem;margin-top:.5rem}
.{dc-tile}{display:block;background:#fff;color:inherit;text-decoration:none;border:1px solid transparent}
.{dc-tile}:hover{border-color:var(--brand)}
.{dc-pic} img{width:100%;height:auto;display:block}
.{dc-body}{padding:.4rem .5rem .6rem}
.{dc-name}{margin:0 0 .3rem;font-size:12.5px;line-height:1.35;height:2.7em;overflow:hidden}
.{dc-row}{display:flex;justify-content:space-between;align-items:baseline;gap:.3rem}
.{dc-price}{color:var(--brand);font-weight:700;font-size:13px}
.{dc-sold}{font-size:11px;color:var(--muted)}
.{dc-more}{display:block;width:max-content;margin:1rem auto;padding:.5rem 3rem;background:#fff;
  border:1px solid var(--line);color:inherit;text-decoration:none}
@media (max-width:900px){.{dc-grid}{grid-template-columns:repeat(2,minmax(0,1fr))}}
.{fstats}{margin-top:1.5rem;padding:1rem;border:1px solid var(--line);border-radius:8px;background:var(--card-bg);
  font-size:13.5px}
.{fstats} h2{font-size:14px;margin:0 0 .5rem}
.{fs-nums}{display:flex;flex-wrap:wrap;gap:.4rem 1.5rem;margin:0 0 1rem}
.{fs-num}{display:flex;gap:.3rem}
.{fs-num} dt{color:var(--muted)}
.{fs-num} dd{margin:0;font-weight:700}
.{fs-note}{margin:0 0 .3rem;color:var(--muted)}
.{fs-people}{margin:0 0 .6rem;line-height:1.7;font-size:13px}
.{fs-g0}{color:#b91c1c;font-weight:700}
.{fs-g1}{color:#15803d;font-weight:700}
.{fs-g2}{color:#1d4ed8}
.{fs-legend}{margin:0 0 1rem;font-size:12.5px;color:var(--muted)}
.{findex}{margin-top:1.5rem}
.{findex} h2{font-size:15px;margin:0 0 .6rem}
.{fi-cat}{border:1px solid var(--line);border-radius:8px;margin-bottom:.8rem;overflow:hidden;background:var(--card-bg)}
.{fi-cat-head}{background:var(--soft);padding:.5rem .8rem;font-weight:700}
.{fi-row}{display:grid;grid-template-columns:28px minmax(0,1fr) 9rem 12rem;gap:.6rem;align-items:center;
  padding:.55rem .8rem;border-top:1px solid var(--line);font-size:13px}
.{fi-name} small{display:block;color:var(--muted)}
.{fi-nums}{display:grid;color:var(--muted);font-size:12px}
.{fi-last}{font-size:12px;color:var(--muted)}
.{fi-last} time{display:block}
.{fi-jump}{display:flex;gap:.4rem;align-items:center;font-size:13px}
@media (max-width:640px){.{fi-row}{grid-template-columns:28px minmax(0,1fr)}.{fi-nums},.{fi-last}{display:none}}
.{drawer}{position:fixed;inset:0 auto 0 0;width:min(320px,85vw);z-index:60;overflow:auto;background:#fff;
  box-shadow:0 0 0 100vmax rgba(0,0,0,.3);padding:1rem}
.{bd-title}{display:grid;font-weight:700;margin:0 0 .8rem}
.{bd-title} small{font-weight:400;color:var(--muted)}
.{bd-list},.{bd-boards}{list-style:none;margin:0;padding:0}
.{bd-cat}{margin-bottom:.8rem}
.{bd-head}{font-weight:700;color:var(--ink);text-decoration:none}
.{bd-boards}{padding-left:.8rem;display:grid;gap:.2rem;font-size:14px}
.{forum-foot}{margin-top:2rem;padding:1.25rem .8rem 5rem;border-top:1px solid var(--line);font-size:12.5px;
  color:var(--muted)}
.{ff-row}{display:flex;flex-wrap:wrap;gap:1rem 2rem}
.{ff-list}{list-style:none;margin:0;padding:0;display:grid;gap:.15rem}
.{ff-head}{font-weight:700;color:var(--ink)}
.{forum-foot} a{color:inherit}
.{tab-bar}{position:fixed;left:0;right:0;bottom:0;z-index:40;display:grid;grid-template-columns:repeat(5,1fr);
  background:#fff;border-top:1px solid var(--line);padding:.25rem 0 calc(.25rem + env(safe-area-inset-bottom))}
.{tb-link}{display:grid;justify-items:center;gap:1px;font-size:11px;color:var(--muted);text-decoration:none}
.{tb-link}.{is-on}{color:var(--brand)}
.{mk-promo}{display:flex;justify-content:center;align-items:center;gap:.6rem;background:var(--accent);color:#fff;
  padding:.45rem;font-size:13.5px;text-decoration:none}
.{mk-promo} b{background:#fff;color:var(--accent);border-radius:999px;padding:0 .6rem}
.{mk-head}{background:var(--head-bg);color:#fff}
.{mk-wrap}{max-width:1200px;margin:0 auto;padding:0 1rem}
.{mk-links}{display:flex;justify-content:flex-end;gap:1rem;font-size:12.5px;padding:.35rem 0}
.{mk-links} a{color:#fff;text-decoration:none;opacity:.9}
.{mk-main}{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:1.5rem;align-items:center;
  padding:.6rem 0 .8rem}
.{mk-logo} svg{height:36px;width:auto}
.{mk-search}{display:flex;background:#fff;border-radius:3px;padding:3px}
.{mk-search} input{flex:1;border:0;padding:.5rem .7rem;min-width:0;outline:0}
.{mk-search} button{border:0;background:var(--accent);color:#fff;border-radius:2px;padding:0 1rem}
.{mk-hot}{display:flex;gap:.8rem;font-size:12px;margin-top:.35rem;overflow:hidden;white-space:nowrap}
.{mk-hot} a{color:#fff;text-decoration:none;opacity:.85}
.{mk-cart}{position:relative;color:#fff}
.{mk-cart} .{icon}{width:28px;height:28px}
.{mk-badge}{position:absolute;top:-6px;right:-8px;background:#fff;color:var(--accent);border-radius:9px;
  font-size:11px;padding:0 5px;font-weight:700}
.{mk-cats}{background:#fff;border-radius:4px;align-self:start;font-size:14px}
.{mc-title}{display:flex;gap:.4rem;align-items:center;margin:0;padding:.7rem .9rem;font-weight:700;
  border-bottom:1px solid var(--line)}
.{mc-list}{list-style:none;margin:0;padding:.3rem 0}
.{mc-item}{position:relative}
.{mc-link}{display:flex;gap:.5rem;align-items:center;padding:.5rem .9rem;color:var(--ink);text-decoration:none}
.{mc-item}:hover>.{mc-link}{color:var(--brand);background:var(--soft)}
.{mc-fly}{display:none;position:absolute;left:100%;top:0;z-index:30;width:420px;background:#fff;
  box-shadow:var(--shadow-lg);padding:1rem}
.{mc-fly} ul{list-style:none;margin:0;padding:0;columns:2}
.{mc-fly} li{margin-bottom:.4rem}
.{mc-item}:hover>.{mc-fly},.{mc-item}:focus-within>.{mc-fly}{display:block}
.{mk-bar}{display:flex;align-items:center;margin:.8rem 0;position:relative}
.{mk-bar} .{mc-title}{border-bottom:0;border-right:1px solid var(--line);white-space:nowrap}
.{mk-bar} .{mc-list}{display:flex;flex-wrap:wrap;padding:0 .3rem}
.{mk-bar} .{mc-item}{position:static}
.{mk-bar} .{mc-fly}{left:0;right:0;top:100%;width:auto}
.{mk-bar} .{mc-fly} ul{columns:4}
.{fl}{background:#fff;border-radius:4px;margin:1rem 0;padding:.8rem 1rem}
.{fl-head}{display:flex;align-items:center;gap:1rem;margin-bottom:.8rem}
.{fl-head} h2{display:flex;gap:.3rem;align-items:center;margin:0;color:var(--accent);font-size:1.15rem}
.{fl-head} a{margin-left:auto;color:var(--accent)}
.{fl-ends}{font-size:13px}
.{fl-clock}{font-variant-numeric:tabular-nums;background:#212529;color:#fff;border-radius:3px;padding:.1rem .35rem}
.{fl-row}{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:.6rem}
.{fl-tile}{display:grid;gap:.3rem;color:var(--ink);text-decoration:none;text-align:center}
.{fl-tile} img{width:100%;height:auto;aspect-ratio:1/1;object-fit:cover}
.{fl-price}{color:var(--accent);font-weight:700}
.{fl-bar}{display:block;background:#ffe3d3;border-radius:9px;height:16px;overflow:hidden;font-size:10.5px;color:#fff}
.{fl-bar} span{display:block;height:100%;background:var(--accent);white-space:nowrap}
.{mk-foot}{background:#fff;border-top:4px solid var(--brand);margin-top:2.5rem;padding:2rem 0 5rem;font-size:13px}
.{mk-foot} ul{list-style:none;margin:0;padding:0}
.{mk-foot} a{color:var(--muted);text-decoration:none}
.{mk-foot} h3{font-size:13px;text-transform:uppercase;margin:0 0 .6rem;color:var(--ink)}
.{mf-cols}{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:1.5rem;padding-bottom:1.5rem;
  margin-bottom:1.5rem;border-bottom:1px solid var(--line)}
.{mf-cols} li{margin-bottom:.35rem}
.{mf-chips}{display:flex;flex-wrap:wrap;gap:.35rem;margin-bottom:1rem}
.{mf-chips} span{display:inline-block;border:1px solid var(--line);border-radius:3px;padding:.2rem .45rem;
  font-size:12px}
.{mf-app}{display:flex;flex-wrap:wrap;gap:.4rem;margin-bottom:1rem}
.{mf-social}{display:flex;gap:.5rem}
.{mf-legal}{color:var(--muted);font-size:12px}
@media (min-width:901px){.{tab-bar}{display:none}}
@media (max-width:900px){
.{ab-search}{display:none}
.{mk-main}{grid-template-columns:auto minmax(0,1fr) auto;gap:.8rem}
.{mk-links}{display:none}
.{mk-hot}{display:none}
.{fl-row}{grid-template-columns:repeat(3,minmax(0,1fr))}
.{mk-cats}{display:none}
.{mk-bar}{display:flex;overflow-x:auto}
.{mk-bar} .{mc-list}{flex-wrap:nowrap}
.{mk-bar} .{mc-link}{white-space:nowrap}
.{mk-bar} .{mc-fly}{display:none!important}
}
@media (max-width:640px){
.{ab-new} span{display:none}
.{mk-logo} svg{height:26px}
}
"""
