"""Two blog themes: an events site and a quiet notebook, both run on a blog platform.

The events theme writes a header box, two menu rows, one banner, a sidebar of
widgets (a month calendar, a tag cloud) and a footer of widget columns. The
notebook theme is plain: a title and a tagline, one menu, the sidebar's search,
recent entries, archives and categories, and a short footer. Drawn from the
seed, the site and the page (never the step); none of it is a record.
"""

from __future__ import annotations

import calendar
import datetime as dt

from .. import data as D
from .. import images
from ..html import el, esc, void
from . import frame as F
from . import layers as L
from .text import FOOTER_NOTE, WEEKDAYS

SKELETONS = ("wp-events", "wp-notebook")

_EVENTS_EN = {
    "tagline": "What's on in Riverton, every night of the week",
    "sub": ["Tonight", "This weekend", "Free events", "Family days", "Outdoors", "Late night"],
    "banner": "The winter season is on sale",
    "banner_cta": "See the programme",
    "calendar": "Calendar",
    "prev": "Previous month",
    "next": "Next month",
    "tagcloud": "Tags",
    "venues": "Venues",
    "kinds": "Categories",
    "pages": "About this site",
    "page_names": ["About us", "Submit an event", "Advertise", "Accessibility", "Contact", "Newsletter"],
    "follow": "Follow",
    "theme": "Theme: Lantern",
    "months": D.MONTHS_EN,
}
_EVENTS_DE = {
    **_EVENTS_EN,
    "tagline": "Was in Riverton los ist, jeden Abend der Woche",
    "sub": ["Heute Abend", "Dieses Wochenende", "Kostenlos", "Für Familien", "Draußen", "Spät abends"],
    "banner": "Die Wintersaison ist im Vorverkauf",
    "banner_cta": "Zum Programm",
    "calendar": "Kalender",
    "prev": "Voriger Monat",
    "next": "Nächster Monat",
    "tagcloud": "Schlagwörter",
    "venues": "Spielorte",
    "kinds": "Kategorien",
    "pages": "Über diese Seite",
    "page_names": ["Über uns", "Termin melden", "Werbung", "Barrierefreiheit", "Kontakt", "Newsletter"],
    "follow": "Folgen",
    "months": D.MONTHS_DE,
}
_NOTES_EN = {
    "home": "Home",
    "topics": "Topics",
    "archive": "Archive",
    "about": "About",
    "search": "Search",
    "recent": "Recent entries",
    "archives": "Archives",
    "pick_month": "Select Month",
    "kinds": "Categories",
    "meta": "Meta",
    "meta_links": [("Log in", "/wp-login"), ("Entries feed", "/feed"), ("Comments feed", "/comments/feed")],
    "powered": "Kept by hand since 2009",
    "months": D.MONTHS_EN,
    "comments_title": "{n} thoughts on this page",
    "says": "says:",
    "recent_comments": "Recent comments",
    "on": "on",
    "tags": "Tags",
    "blogroll": "Blogroll",
    "reply": "Reply",
    "leave": "Leave a Reply",
    "reply_note": "Your email address will not be published. Required fields are marked *",
    "comment": "Comment *",
    "author": "Name *",
    "email": "Email *",
    "url": "Website",
    "remember": "Save my name, email, and website in this browser for the next time I comment.",
    "post_comment": "Post Comment",
}
_NOTES_DE = {
    **_NOTES_EN,
    "home": "Start",
    "topics": "Themen",
    "archive": "Archiv",
    "about": "Über",
    "search": "Suche",
    "recent": "Neueste Einträge",
    "archives": "Archiv",
    "pick_month": "Monat auswählen",
    "kinds": "Kategorien",
    "meta": "Meta",
    "meta_links": [
        ("Anmelden", "/wp-login"),
        ("Feed der Einträge", "/feed"),
        ("Feed der Kommentare", "/comments/feed"),
    ],
    "powered": "Von Hand gepflegt seit 2009",
    "months": D.MONTHS_DE,
    "comments_title": "{n} Gedanken zu dieser Seite",
    "says": "sagt:",
    "recent_comments": "Neueste Kommentare",
    "on": "bei",
    "tags": "Schlagwörter",
    "blogroll": "Blogroll",
    "reply": "Antworten",
    "leave": "Schreibe einen Kommentar",
    "reply_note": "Deine E-Mail-Adresse wird nicht veröffentlicht. Erforderliche Felder sind mit * markiert",
    "comment": "Kommentar *",
    "author": "Name *",
    "email": "E-Mail *",
    "url": "Website",
    "remember": "Meinen Namen, meine E-Mail-Adresse und meine Website in diesem Browser speichern.",
    "post_comment": "Kommentar abschicken",
}

WORDS = {"events": _EVENTS_EN, "events@de": _EVENTS_DE, "control": _NOTES_EN, "control@de": _NOTES_DE}


def words(v) -> dict:
    return WORDS.get(f"{v.site.name}@{v.lang}") or WORDS[v.site.name]


def _months_back(v, n: int) -> list:
    """The last ``n`` months, newest first: (year, month)."""
    y, m = v.today.year, v.today.month
    out = []
    for _ in range(n):
        out.append((y, m))
        y, m = (y, m - 1) if m > 1 else (y - 1, 12)
    return out


def _widget(v, title: str, body: str, cls: str = "widget") -> str:
    return el("section", v.c(cls), el("h2", v.c("widget-title"), esc(title)) + body)


# --- the events theme ------------------------------------------------------------------------


def site_header(v, sk, m, with_side) -> str:
    """The theme's header: the site's name and tagline beside the primary menu (three items open a list)."""
    c, t, w = v.c, v.ft, words(v)
    r = D.rng(v.seed, v.site.name, "menu")
    items = []
    for i, cat in enumerate(v.look.categories[:7]):
        opens = i in (0, 2, 4)  # three items open a list: their link carries the theme's dropdown arrow
        link = el("a", None, esc(cat) + (F.use(c, "i-chevron") if opens else ""), href=f"/category/{F.slug(cat)}")
        if i in (0, 2, 4):
            link += el(
                "ul",
                c("sub-menu"),
                "".join(
                    el("li", c("menu-item"), el("a", None, esc(x), href=f"/category/{F.slug(cat)}/{F.slug(x)}"))
                    for x in r.sample(v.look.words, 8)
                ),
            )
        items.append(el("li", c("menu-item", "menu-item-has-children" if i in (0, 2, 4) else None), link))
    nav = el(
        "div",
        c("main-navigation"),
        el(
            "button",
            c("menu-toggle"),
            F.use(c, "i-menu") + esc(t["menu"]),
            type="button",
            aria_controls="main-menu",
            aria_expanded="false",
        )
        + el("ul", c("menu", "nav-menu"), "".join(items), id="main-menu"),
        id="site-navigation",
    )
    search = el(
        "form",
        c("header-search"),
        void("input", None, type="search", name="s", placeholder=t["search_hint"], aria_label=t["search"]),
        action="/",
        role="search",
    )
    brand = el(
        "div",
        c("site-branding"),
        el(
            "a",
            c("custom-logo-link"),
            images.logo_svg(v.site.brand, v.site.name, v.look.logo_color),
            href="/",
            aria_label=v.site.brand,
        )
        + el("p", c("site-description"), esc(w["tagline"])),
    )
    return el(
        F.landmark(v, "header"), c("site-header"), el("div", c("header-inner"), brand + nav + search), id="masthead"
    )


def sub_menu_row(v, sk, m, with_side) -> str:
    c, w = v.c, words(v)
    links = "".join(el("li", None, el("a", None, esc(x), href=f"/when/{F.slug(x)}")) for x in w["sub"])
    return el("div", c("secondary-navigation"), el("ul", c("header-inner", "secondary-menu"), links))


def banner(v, sk, m, with_side) -> str:
    c, w = v.c, words(v)
    img = void("img", None, src=f"/static/banner/{v.site.name}wide_1200x300.svg", alt="", width="1200", height="300")
    return el(
        "div",
        c("header-inner", "header-banner"),
        el(
            "a",
            c("banner-link"),
            img + el("span", c("banner-text"), esc(w["banner"]) + el("b", None, esc(w["banner_cta"]))),
            href="/season",
        ),
    )


def calendar_widget(v, m) -> str:
    """This month's calendar, the theme's way: a table with a caption and links on days with events."""
    c, w = v.c, words(v)
    y, mo = v.today.year, v.today.month
    days = WEEKDAYS.get(v.lang) or WEEKDAYS["en"]
    head = el("tr", None, "".join(el("th", None, esc(d), scope="col", title=d) for d in days))
    r = D.rng(v.seed, v.site.name, "calendar")
    busy = set(r.sample(range(1, 29), 9))
    rows = ""
    for week in calendar.Calendar().monthdayscalendar(y, mo):
        cells = ""
        for d in week:
            if d == 0:
                cells += el("td", c("pad"), "")
            elif d in busy:
                cells += el(
                    "td",
                    None,
                    el("a", None, str(d), href=f"/{y}/{mo:02d}/{d:02d}"),
                    id="today" if d == v.today.day else None,
                )
            else:
                cells += el("td", None, str(d), id="today" if d == v.today.day else None)
        rows += el("tr", None, cells)
    prev = dt.date(y, mo, 1) - dt.timedelta(days=1)
    nav = el(
        F.landmark(v, "nav"),
        c("wp-calendar-nav"),
        el(
            "a",
            None,
            "« " + esc(w["months"][prev.month - 1]),
            href=f"/{prev.year}/{prev.month:02d}/",
            aria_label=w["prev"],
        ),
        aria_label=w["calendar"],
    )
    table = el(
        "table",
        c("wp-calendar-table"),
        el("caption", None, esc(f"{w['months'][mo - 1]} {y}")) + el("thead", None, head) + el("tbody", None, rows),
    )
    return _widget(v, w["calendar"], el("div", c("calendar-wrap"), table + nav))


def tag_cloud(v, m) -> str:
    c, w = v.c, words(v)
    r = D.rng(v.seed, v.site.name, "tags")
    tags = "".join(
        el(
            "a",
            c("tag-cloud-link"),
            esc(x.lower()),
            href=f"/tag/{F.slug(x)}",
            style=f"font-size:{r.choice((11, 13, 15, 18, 22))}px",
        )
        for x in r.sample(v.look.words, 16)
    )
    return _widget(v, w["tagcloud"], el("div", c("tagcloud"), tags))


def events_footer(v, sk, m, with_side) -> str:
    """Widget columns (venues, categories, pages, social), then one line of site info."""
    c, w = v.c, words(v)

    def links(items, prefix):
        return el(
            "ul", None, "".join(el("li", None, el("a", None, esc(x), href=f"/{prefix}/{F.slug(x)}")) for x in items)
        )

    social = (
        ("Photos", "i-camera"),
        ("Videos", "i-play"),
        ("Feed", "i-feed"),
        ("Mail", "i-mail"),
        ("Chat", "i-chat"),
        ("Share", "i-share"),
    )
    follow = el(  # the theme's social links menu: an icon each, the name for screen readers
        "ul",
        c("social-links-menu"),
        "".join(
            el(
                "li",
                None,
                el(
                    "a",
                    None,
                    F.use(c, icon) + el("span", c("screen-reader-text"), esc(name)),
                    href=f"/go/{F.slug(name)}",
                ),
            )
            for name, icon in social
        ),
    )
    widgets = (
        _widget(v, w["venues"], links(v.look.brands, "venue"))
        + _widget(v, w["kinds"], links(v.look.categories, "category"))
        + _widget(v, w["pages"], links(w["page_names"], "page"))
        + _widget(v, w["follow"], follow)
    )
    info = el(
        "div",
        c("site-info"),
        esc(v.ft["rights"].format(brand=v.site.brand))
        + el("span", c("sep"), " | ")
        + el("span", c("lab-note"), FOOTER_NOTE + " · " + esc(v.site.tagline))
        + el("span", c("sep"), " | ")
        + esc(w["theme"])
        + el("span", c("sep"), " | ")
        + L.cookie_link(v),
    )
    return el(
        F.landmark(v, "footer"),
        c("site-footer"),
        el("div", c("footer-widgets", "header-inner"), widgets) + el("div", c("header-inner"), info),
        id="colophon",
    )


# --- the notebook theme ---------------------------------------------------------------------------


def notebook_header(v, sk, m, with_side) -> str:
    """The notebook's name and tagline over one menu (topics and the archive open a list)."""
    c, t, w = v.c, v.ft, words(v)
    r = D.rng(v.seed, v.site.name, "menu")
    from . import PAGES

    pages = [el("li", None, el("a", None, esc(p.heading), href=p.path)) for p in PAGES if p.site == v.site.name]
    topics = "".join(
        el("li", None, el("a", None, esc(x), href=f"/topic/{F.slug(x)}")) for x in r.sample(v.look.words, 12)
    )
    months = "".join(
        el("li", None, el("a", None, esc(f"{w['months'][mo - 1]} {y}"), href=f"/{y}/{mo:02d}/"))
        for y, mo in _months_back(v, 12)
    )
    items = (
        el("li", None, el("a", None, esc(w["home"]), href="/"))
        + "".join(pages)
        + el("li", None, el("a", None, esc(w["topics"]), href="/topics") + el("ul", None, topics))
        + el("li", None, el("a", None, esc(w["archive"]), href="/archive") + el("ul", None, months))
        + el("li", None, el("a", None, esc(w["about"]), href="/about"))
    )
    return el(
        F.landmark(v, "header"),
        c("nb-head"),
        el("p", c("nb-title"), el("a", None, esc(v.site.brand), href="/"))
        + el("p", c("nb-tagline"), esc(v.site.tagline))
        + el(F.landmark(v, "nav"), c("nb-nav"), el("ul", None, items), id="main-menu", aria_label=t["menu"]),
    )


def notebook_search(v, m) -> str:
    c, t, w = v.c, v.ft, words(v)
    form = el(
        "form",
        c("search-form"),
        el(
            "label",
            None,
            el("span", c("sr-only"), esc(w["search"]))
            + void("input", None, type="search", name="s", placeholder=t["search_hint"]),
        )
        + el("button", None, F.use(c, "i-search") + el("span", c("sr-only"), esc(w["search"])), type="submit"),
        action="/",
        role="search",
    )
    return _widget(v, w["search"], form, "nb-widget")


def notebook_recent(v, m) -> str:
    w = words(v)
    items = "".join(
        el("li", None, el("a", None, esc(item["title"]), href=href))
        for _, href, item in F.lookalikes(v, "recent-entries", 5)
    )
    return _widget(v, w["recent"], el("ul", None, items), "nb-widget")


def notebook_recent_comments(v, m) -> str:
    """Who said something lately, and under which entry."""
    w = words(v)
    r = D.rng(v.seed, v.site.name, "recent-comments")
    items = "".join(
        el(
            "li",
            None,
            el("span", v.c("comment-author-link"), esc(D.byline(r)))
            + f" {esc(w['on'])} "
            + el("a", None, esc(item["title"]), href=f"{href}#comments"),
        )
        for _, href, item in F.lookalikes(v, "recent-comments", 5)
    )
    return _widget(v, w["recent_comments"], el("ul", v.c("recentcomments"), items), "nb-widget")


def notebook_tags(v, m) -> str:
    """The tag cloud: every word the notes are filed under, bigger the more it is used."""
    w = words(v)
    r = D.rng(v.seed, v.site.name, "tags")
    tags = sorted(set(r.sample(v.look.words, min(30, len(v.look.words)))))
    cloud = " ".join(
        el(
            "a",
            v.c("tag-cloud-link"),
            esc(t.lower()),
            href=f"/tag/{F.slug(t)}",
            style=f"font-size:{r.choice((11, 12, 13, 15, 18, 22))}px",
        )
        for t in tags
    )
    return _widget(v, w["tags"], el("div", v.c("tagcloud"), cloud), "nb-widget")


def notebook_blogroll(v, m) -> str:
    """Other people's notebooks the writer reads (made-up names, no outside addresses)."""
    w = words(v)
    r = D.rng(v.seed, v.site.name, "blogroll")
    items = "".join(
        el(
            "li",
            None,
            el(
                "a",
                None,
                esc(f"{D.made_up_word(r)} {r.choice(('Notes', 'Journal', 'Diary', 'Log'))}"),
                href=f"/links/{i + 1}",
            ),
        )
        for i in range(8)
    )
    return _widget(v, w["blogroll"], el("ul", v.c("xoxo", "blogroll"), items), "nb-widget")


def notebook_archives(v, m) -> str:
    w = words(v)
    r = D.rng(v.seed, v.site.name, "archives")
    # The archives as a drop-down that goes to the month picked (the usual way on a blog with many months).
    options = el("option", None, esc(w["pick_month"]), value="") + "".join(
        el("option", None, esc(f"{w['months'][mo - 1]} {y} ({r.randint(1, 9)})"), value=f"/{y}/{mo:02d}/")
        for y, mo in _months_back(v, 12)
    )
    box = el("label", v.c("sr-only"), esc(w["archives"]), for_="archive-dropdown") + el(
        "select",
        None,
        options,
        id="archive-dropdown",
        name="archive-dropdown",
        onchange="if(this.value)location=this.value",
    )
    return _widget(v, w["archives"], box, "nb-widget")


def notebook_kinds(v, m) -> str:
    w = words(v)
    r = D.rng(v.seed, v.site.name, "kinds")
    items = "".join(
        el("li", None, el("a", None, esc(x), href=f"/category/{F.slug(x)}") + f" ({r.randint(3, 60)})")
        for x in v.look.brands
    )
    icons = {"/feed": "i-feed", "/comments/feed": "i-feed", "/wp-login": "i-user"}
    meta = "".join(
        el("li", None, el("a", None, F.use(v.c, icons.get(h, "i-chevron")) + esc(n), href=h))
        for n, h in w["meta_links"]
    )
    return _widget(v, w["kinds"], el("ul", None, items), "nb-widget") + _widget(
        v, w["meta"], el("ul", None, meta), "nb-widget"
    )


def notebook_comments(v, m) -> str:
    """The talk under a page and the form to join it (made-up names; nothing here is a record)."""
    c, w = v.c, words(v)
    r = D.rng(v.seed, v.site.name, v.page.key, "comments")
    months = _months_back(v, 4)
    count = 0

    def comment(depth: int) -> str:
        """One comment with its avatar, date and reply link; some have replies under them."""
        nonlocal count
        count += 1
        y, mo = r.choice(months)
        day = r.randint(1, 28)
        who = D.byline(r)
        key = D.token(v.seed, v.page.key, "c", str(count), length=10)
        text = " ".join(D.made_up_word(r).lower() for _ in range(r.randint(10, 18))).capitalize() + "."
        when = el("time", None, esc(f"{w['months'][mo - 1]} {day}, {y}"), datetime=f"{y}-{mo:02d}-{day:02d}")
        face = void("img", c("nb-c-face"), src=f"/static/avatar/{key}.svg", alt="", width="40", height="40")
        meta = el(
            "footer",
            c("nb-c-meta"),
            el("div", c("nb-c-author"), face + el("b", None, esc(who)) + " " + el("span", None, esc(w["says"])))
            + el("div", c("nb-c-when"), el("a", None, when, href=f"#comment-{key}")),
        )
        reply = el("a", c("nb-c-reply"), F.use(c, "i-chat") + esc(w["reply"]), href="#respond")
        body = el(
            "article", None, meta + el("div", c("nb-c-text"), el("p", None, esc(text))) + reply, id=f"comment-{key}"
        )
        kids = ""
        if depth < 2 and r.random() < 0.35:
            kids = el("ol", c("nb-c-children"), "".join(comment(depth + 1) for _ in range(r.randint(1, 2))))
        return el("li", c("nb-comment"), body + kids)

    items = [comment(0) for _ in range(r.randint(14, 18))]
    lines = el(
        "p",
        None,
        el("label", None, esc(w["comment"]), for_="comment")
        + el("textarea", None, "", id="comment", name="comment", rows="5"),
    )
    for key, kind in (("author", "text"), ("email", "email"), ("url", "url")):
        lines += el(
            "p", None, el("label", None, esc(w[key]), for_=key) + void("input", None, id=key, name=key, type=kind)
        )
    lines += el(
        "p",
        c("nb-remember"),
        void("input", None, type="checkbox", id="remember", name="remember")
        + el("label", None, esc(w["remember"]), for_="remember"),
    )
    lines += el("p", None, void("input", None, type="submit", value=w["post_comment"]))
    form = el(
        "form",
        c("nb-form"),
        el("p", c("nb-c-note"), esc(w["reply_note"])) + lines,
        action="/wp-comments-post.php",
        method="post",
    )
    respond = el("div", c("nb-respond"), el("h3", None, esc(w["leave"])) + form, id="respond")
    head = el("h2", None, esc(w["comments_title"].format(n=count)))
    return el("div", c("nb-comments"), head + el("ol", c("nb-c-list"), "".join(items)) + respond, id="comments")


def notebook_footer(v, sk, m, with_side) -> str:
    c, t, w = v.c, v.ft, words(v)
    groups = "".join(
        el(
            "ul",
            None,
            el("li", None, el("strong", None, esc(title)))
            + "".join(el("li", None, el("a", None, esc(x), href=f"/{F.slug(x)}")) for x in links),
        )
        for title, links in t["foot_groups"]
    )
    follow = el(
        "p",
        c("nb-follow"),
        "".join(
            el("a", None, F.use(c, icon) + el("span", c("sr-only"), esc(name)), href=href)
            for icon, name, href in (
                ("i-feed", "RSS", "/feed"),
                ("i-mail", "Mail", "/contact"),
                ("i-chat", "Guestbook", "/guestbook"),
                ("i-camera", "Photos", "/photos"),
            )
        ),
    )
    band = el(  # a one-column theme keeps its widgets in a band over the footer
        "div",
        c("nb-band"),
        notebook_search(v, m)
        + notebook_recent(v, m)
        + notebook_recent_comments(v, m)
        + notebook_archives(v, m)
        + notebook_kinds(v, m)
        + notebook_tags(v, m)
        + notebook_blogroll(v, m),
        role="complementary",
    )
    return band + el(
        F.landmark(v, "footer"),
        c("nb-foot"),
        follow
        + el("div", c("nb-foot-links"), groups)
        + el(
            "p",
            None,
            esc(t["rights"].format(brand=v.site.brand))
            + " · "
            + esc(w["powered"])
            + " · "
            + L.cookie_page_link(v)
            + " · "
            + el("span", c("lab-note"), FOOTER_NOTE + " · " + esc(v.site.tagline)),
        ),
    )


BLOCKS = {
    ("header", "site"): site_header,
    ("menu", "secondary"): sub_menu_row,
    ("hero", "banner"): banner,
    ("footer", "widgets"): events_footer,
    ("header", "notebook"): notebook_header,
    ("footer", "notebook"): notebook_footer,
}
SIDE = {
    "calendar": calendar_widget,
    "tagcloud": tag_cloud,
    "nb-search": notebook_search,
    "nb-recent": notebook_recent,
    "nb-archives": notebook_archives,
    "nb-kinds": notebook_kinds,
}
MAIN = {"nb-comments": notebook_comments}
ABOVE: dict = {}

CSS = """
.{site-header}{background:#fff;border-bottom:1px solid var(--line)}
.{header-inner}{max-width:1140px;margin:0 auto;padding:0 1.5rem}
.{site-header} .{header-inner}{display:flex;align-items:center;justify-content:space-between;gap:1.5rem;
  padding-block:1.1rem}
.{custom-logo-link} svg{height:36px;width:auto}
.{header-search} input{border:1px solid var(--line);border-radius:999px;padding:.4rem .8rem;width:170px}
.{site-description}{margin:.2rem 0 0;color:var(--muted);font-size:13.5px}
.{menu-toggle}{display:none}
.{nav-menu}{display:flex;gap:.2rem;list-style:none;margin:0;padding:0}
.{nav-menu}>.{menu-item}{position:relative}
.{nav-menu}>.{menu-item}>a{display:block;padding:.5rem .75rem;color:var(--ink);text-decoration:none;font-weight:600}
.{sub-menu}{display:none;position:absolute;top:100%;left:0;z-index:30;list-style:none;margin:0;padding:.5rem 0;
  background:#fff;box-shadow:var(--shadow-lg);min-width:210px}
.{sub-menu} a{display:block;padding:.35rem 1rem;color:var(--ink);text-decoration:none;font-size:14px}
.{menu-item-has-children}:hover>.{sub-menu},.{menu-item-has-children}:focus-within>.{sub-menu}{display:block}
.{secondary-navigation}{background:var(--brand)}
.{secondary-menu}{display:flex;gap:1.5rem;list-style:none;margin:0 auto;padding-block:.45rem;font-size:13.5px;
  overflow-x:auto;white-space:nowrap}
.{secondary-menu} a{color:#fff;text-decoration:none}
.{header-banner}{margin-top:1.25rem;margin-bottom:1.25rem}
.{banner-link}{position:relative;display:block;color:#fff;text-decoration:none}
.{banner-link} img{width:100%;height:auto;border-radius:var(--radius)}
.{banner-text}{position:absolute;left:2rem;bottom:1.5rem;display:grid;gap:.4rem;font-size:1.6rem;font-weight:800;
  text-shadow:0 1px 4px rgba(0,0,0,.4)}
.{banner-text} b{font-size:14px;background:#fff;color:var(--brand);justify-self:start;padding:.3rem .8rem;
  border-radius:999px;text-shadow:none}
.{widget}{margin-bottom:2rem}
.{widget-title}{font-size:14px;text-transform:uppercase;letter-spacing:.06em;margin:0 0 .75rem;padding-bottom:.4rem;
  border-bottom:2px solid var(--brand)}
.{wp-calendar-table}{width:100%;border-collapse:collapse;text-align:center;font-size:13px}
.{wp-calendar-table} caption{font-weight:700;margin-bottom:.4rem}
.{wp-calendar-table} th,.{wp-calendar-table} td{padding:.3rem 0;border:1px solid var(--line)}
.{wp-calendar-table} td a{font-weight:700;color:var(--brand)}
.{wp-calendar-nav}{margin-top:.4rem;font-size:13px}
.{tagcloud}{display:flex;flex-wrap:wrap;gap:.3rem .6rem;line-height:1.4}
.{tag-cloud-link}{color:var(--ink)}
.{site-footer}{background:var(--foot-bg);color:var(--foot-ink);margin-top:3rem;padding:2rem 0 1rem;font-size:14px}
.{site-footer} a{color:inherit}
.{footer-widgets}{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:2rem;padding-bottom:1.5rem}
.{footer-widgets} ul{list-style:none;margin:0;padding:0;display:grid;gap:.3rem}
.{site-info}{border-top:1px solid rgba(255,255,255,.15);padding-top:1rem;font-size:12.5px;opacity:.85}
.{nb-head}{max-width:880px;margin:0 auto;padding:2rem 1.25rem 1rem;border-bottom:1px solid var(--line)}
.{nb-title}{margin:0;font-size:1.8rem;font-weight:800}
.{nb-title} a{color:var(--ink);text-decoration:none}
.{nb-tagline}{margin:.2rem 0 1rem;color:var(--muted);font-style:italic}
.{nb-nav}>ul{display:flex;flex-wrap:wrap;gap:1rem;list-style:none;margin:0;padding:0}
.{nb-nav}>ul>li{position:relative}
.{nb-nav} ul ul{display:none;position:absolute;top:100%;left:0;z-index:20;list-style:none;margin:0;padding:.5rem .8rem;
  background:#fff;border:1px solid var(--line);min-width:180px}
.{nb-nav}>ul>li:hover>ul,.{nb-nav}>ul>li:focus-within>ul{display:grid;gap:.25rem}
.{nb-widget}{margin-bottom:1.75rem;font-size:14.5px}
.{nb-widget} .{widget-title}{border-bottom:1px solid var(--line);text-transform:none;letter-spacing:0;font-size:1rem}
.{nb-widget} ul{margin:0;padding-left:1.1rem;display:grid;gap:.3rem}
.{search-form}{display:flex;gap:.3rem}
.{search-form} input{flex:1;min-width:0;padding:.4rem;border:1px solid var(--line)}
.{nb-comments}{margin-top:2.5rem;border-top:1px solid var(--line);padding-top:1.5rem}
.{nb-c-list}{list-style:none;margin:0 0 2rem;padding:0;display:grid;gap:1.25rem}
.{nb-c-meta}{font-size:13px;color:var(--muted)}
.{nb-c-meta} b{color:var(--ink);margin-right:.4rem}
.{nb-comment} p{margin:.3rem 0}
.{nb-c-author}{display:flex;align-items:center;gap:.5rem}
.{nb-c-face}{border-radius:50%}
.{nb-c-when} a{color:var(--muted);font-size:12px}
.{nb-c-children}{list-style:none;margin:1rem 0 0 2.5rem;padding:0;display:grid;gap:1rem;
  border-left:2px solid var(--line);padding-left:1rem}
.{tagcloud}{line-height:1.6}
.{tagcloud} a{margin-right:.35rem}
.{recentcomments},.{blogroll}{list-style:none;margin:0;padding:0;font-size:13.5px;display:grid;gap:.3rem}
.{nb-c-reply}{font-size:13px}
.{nb-form} label{display:block;font-size:14px;margin-bottom:.2rem}
.{nb-form} textarea,.{nb-form} input[type=text],.{nb-form} input[type=email],.{nb-form} input[type=url]{width:100%;
  max-width:100%;box-sizing:border-box;border:1px solid var(--line);padding:.5rem;font:inherit}
.{nb-remember}{display:flex;gap:.4rem;align-items:flex-start}
.{nb-remember} label{display:inline;font-size:13px}
.{nb-c-note}{font-size:13px;color:var(--muted)}
.{nb-band}{max-width:880px;margin:2.5rem auto 0;padding:0 1.25rem;display:grid;
  grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:1.5rem;align-items:start}
.{nb-follow}{display:flex;gap:.8rem;margin:0 0 1rem}
.{nb-c-reply} .{icon},.{nb-widget} .{icon}{width:14px;height:14px;margin-right:.25rem}
.{nb-foot}{max-width:880px;margin:2.5rem auto 0;padding:1.25rem;border-top:1px solid var(--line);font-size:13px;
  color:var(--muted)}
.{nb-foot-links}{display:flex;flex-wrap:wrap;gap:1rem 2.5rem;margin-bottom:1rem}
.{nb-foot-links} ul{list-style:none;margin:0;padding:0;display:grid;gap:.2rem}
.{nb-foot} a{color:inherit}
@media (max-width:900px){
.{site-header} .{header-inner}{flex-wrap:wrap}
.{menu-toggle}{display:inline-flex;gap:.3rem;align-items:center;border:1px solid var(--line);background:#fff;
  padding:.4rem .7rem}
.{nav-menu}{display:none;flex-basis:100%;flex-direction:column}
.{nav-menu}[data-open]{display:flex}
.{main-navigation}{flex-basis:100%}
.{social-links-menu}{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:.6rem}
.{social-links-menu} a{display:inline-grid;place-items:center;width:34px;height:34px;border:1px solid var(--line);
  border-radius:50%}
.{screen-reader-text}{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
.{sub-menu}{position:static;display:block;box-shadow:none}
.{footer-widgets}{grid-template-columns:repeat(2,minmax(0,1fr))}
.{banner-text}{font-size:1.1rem;left:1rem;bottom:1rem}
}
"""
