"""A newsroom's own blocks: a one-row header, a menu with a few dropdowns, a trending bar, the
top-stories package, the side column of a news site and a footer that lists every section.

Drawn from the seed, the site and the page (never the step); none of it is a record.
"""

from __future__ import annotations

from .. import data as D
from .. import images
from ..html import el, esc, void
from . import frame as F
from . import layers as L
from .text import FOOTER_NOTE

SKELETONS = ("broadsheet",)

WORDS = {
    "news": {
        "subscribe": "Subscribe",
        "subscribe_note": "From $1 a week",
        "trending": "Trending",
        "top": "Top stories",
        "more": "More",
        "popular": "Most popular",
        "briefing": "The morning briefing",
        "briefing_text": "The day's stories, before breakfast.",
        "sign_up": "Sign up",
        "ad": "Advertisement",
        "puzzles": "Puzzles and games",
        "puzzle_names": ["Crossword", "Mini crossword", "Sudoku", "Word ladder"],
        "updated": "Updated",
        "tagline": "Riverton's newspaper since 1921",
        "sections": "Sections",
    },
    "news@de": {
        "subscribe": "Abonnieren",
        "subscribe_note": "Ab 1 $ pro Woche",
        "trending": "Im Trend",
        "top": "Top-Meldungen",
        "more": "Mehr",
        "popular": "Meistgelesen",
        "briefing": "Das Morgen-Briefing",
        "briefing_text": "Die Nachrichten des Tages, vor dem Frühstück.",
        "sign_up": "Anmelden",
        "ad": "Anzeige",
        "puzzles": "Rätsel und Spiele",
        "puzzle_names": ["Kreuzworträtsel", "Mini-Rätsel", "Sudoku", "Wortleiter"],
        "updated": "Aktualisiert",
        "tagline": "Rivertons Zeitung seit 1921",
        "sections": "Ressorts",
    },
}


def words(v) -> dict:
    return WORDS.get(f"{v.site.name}@{v.lang}") or WORDS[v.site.name]


def _today(v) -> str:
    return D.fmt_date(v.today, v.lang, 1)


def header_bar(v, sk, m, with_side) -> str:
    """Menu button, the nameplate, today's date and the reader's links, in one row."""
    c, t, w = v.c, v.ft, words(v)
    toggle = el(
        "button",
        c("nav-toggle"),
        F.use(c, "i-menu") + el("span", c("toggle-text"), esc(w["sections"])),
        type="button",
        aria_controls="phone-menu",
        aria_expanded="false",
    )
    plate = el(
        "a",
        c("plate"),
        images.logo_svg(v.site.brand, v.site.name, v.look.logo_color),
        href="/",
        aria_label=v.site.brand,
    )
    search = el(
        "form",
        c("head-search"),
        void("input", c("head-q"), type="search", name="q", placeholder=t["search_hint"], aria_label=t["search"]),
        action="/search",
        role="search",
    )
    acts = el(
        "p",
        c("head-acts"),
        el("a", c("sub-btn"), esc(w["subscribe"]), href="/subscribe")
        + el("span", c("sub-note"), esc(w["subscribe_note"]))
        + el("a", c("head-login"), esc(t["sign_in"]), href="/login"),
    )
    date = el("time", c("head-date"), esc(_today(v)), datetime=v.today.isoformat())
    return el(
        F.landmark(v, "header"),
        c("site-head"),
        el("div", c("shell-row", "head-row"), toggle + date + plate + search + acts),
    )


def menu_dropdowns(v, sk, m, with_side) -> str:
    """The sections in one row; the first three open a short list of their topics."""
    c, w = v.c, words(v)
    r = D.rng(v.seed, v.site.name, "menu")
    items = []
    for i, cat in enumerate(v.look.categories):
        link = el("a", c("nav-link"), esc(cat), href=f"/section/{F.slug(cat)}")
        if i < 3:
            drop = "".join(
                el("li", None, el("a", c("drop-link"), esc(x), href=f"/section/{F.slug(cat)}/{F.slug(x)}"))
                for x in r.sample(v.look.words, 9)
            )
            link += el("ul", c("nav-drop"), drop)
        items.append(el("li", c("nav-item", "has-drop" if i < 3 else None), link))
    return el(
        F.landmark(v, "nav"),
        c("sections-nav"),
        el("ul", c("shell-row", "nav-list"), "".join(items)),
        id="main-menu",
        aria_label=w["sections"],
    )


def trending_bar(v, sk, m, with_side) -> str:
    c, w = v.c, words(v)
    r = D.rng(v.seed, v.site.name, "trend-bar")
    links = "".join(el("a", c("trend-link"), esc(x), href=f"/topic/{F.slug(x)}") for x in r.sample(v.look.words, 5))
    return el("div", c("trend-bar"), el("p", c("shell-row", "trend-row"), el("b", None, esc(w["trending"])) + links))


def package(v, sk, m, with_side) -> str:
    """The front of the section: one lead story with its photo, four more beside it (stories, not records)."""
    c, w = v.c, words(v)
    (rid, href, item), *rest = F.lookalikes(v, "package", 5)
    src = images.photo_url("sized", D.token(v.seed, "photo", rid, length=8), 800, 450)
    lead = el(
        "article",
        c("pkg-lead"),
        el(
            "figure",
            c("pkg-fig"),
            el("a", None, void("img", None, src=src, alt="", width="800", height="450"), href=href, tabindex="-1")
            + el("figcaption", c("pkg-cap"), esc(item["price"])),
        )
        + el("h2", c("pkg-title"), el("a", None, esc(item["title"]), href=href)),
    )
    stack = "".join(
        el(
            "article",
            c("pkg-item"),
            el("h3", c("pkg-small"), el("a", None, esc(it["title"]), href=h))
            + el("p", c("pkg-meta"), esc(it["price"])),
        )
        for _, h, it in rest
    )
    return el(
        "section",
        c("shell-row", "package"),
        el("h2", c("pkg-head"), esc(w["top"])) + lead + el("div", c("pkg-stack"), stack),
        aria_label=w["top"],
    )


def popular(v, m) -> str:
    c, w = v.c, words(v)
    items = "".join(
        el("li", c("pop-item"), el("a", c("pop-link"), esc(item["title"]), href=href))
        for _, href, item in F.lookalikes(v, "popular-side", 8)
    )
    return el("section", c("box"), el("h2", c("box-title"), esc(w["popular"])) + el("ol", c("pop-list"), items))


def signup(v, m) -> str:
    c, t, w = v.c, v.ft, words(v)
    form = el(
        "form",
        c("brief-form"),
        void("input", c("brief-input"), type="email", name="email", placeholder=t["email"], aria_label=t["email"])
        + el("button", c("brief-btn"), esc(w["sign_up"]), type="submit"),
        action="/newsletters/briefing",
        method="post",
    )
    return el(
        "section",
        c("box", "box-brief"),
        el("h2", c("box-title"), esc(w["briefing"])) + el("p", None, esc(w["briefing_text"])) + form,
    )


def ad_tall(v, m) -> str:
    c, w = v.c, words(v)
    img = void("img", None, src=f"/static/banner/{v.site.name}ad_300x600.svg", alt="", width="300", height="600")
    return el(
        "div",
        c("ad-tall"),
        el("p", c("ad-tag"), esc(w["ad"])) + el("a", None, img, href="/ads/house", rel="sponsored"),
    )


def puzzles(v, m) -> str:
    c, w = v.c, words(v)
    icons = ("i-grid", "i-plus", "i-list", "i-tag")
    links = "".join(
        el("li", None, el("a", c("game"), F.use(c, icon) + esc(name), href=f"/games/{F.slug(name)}"))
        for icon, name in zip(icons, w["puzzle_names"], strict=True)
    )
    return el("section", c("box"), el("h2", c("box-title"), esc(w["puzzles"])) + el("ul", c("games"), links))


def footer_news(v, sk, m, with_side) -> str:
    """Every section and its topics, then the paper's own links and the small print."""
    c, t, w = v.c, v.ft, words(v)
    r = D.rng(v.seed, v.site.name, "foot")
    sections = "".join(
        el(
            "div",
            c("fs-col"),
            el("h3", c("fs-head"), el("a", None, esc(cat), href=f"/section/{F.slug(cat)}"))
            + el(
                "ul",
                c("fs-list"),
                "".join(
                    el("li", None, el("a", None, esc(x), href=f"/section/{F.slug(cat)}/{F.slug(x)}"))
                    for x in r.sample(v.look.words, 7)
                ),
            ),
        )
        for cat in v.look.categories
    )
    groups = "".join(
        el(
            "div",
            c("fg"),
            el("h3", c("fs-head"), esc(title))
            + el(
                "ul",
                c("fg-list"),
                "".join(el("li", None, el("a", None, esc(x), href=f"/info/{F.slug(x)}")) for x in links),
            ),
        )
        for title, links in t["foot_groups"]
    )
    plate = el(
        "div",
        c("foot-plate"),
        el("a", None, images.logo_svg(v.site.brand, v.site.name, "#fff"), href="/", aria_label=v.site.brand)
        + el("p", None, esc(w["tagline"])),
    )
    small = el(
        "div",
        c("small-print"),
        el("p", None, esc(t["company"].format(brand=v.site.brand)))
        + el("p", None, esc(t["rights"].format(brand=v.site.brand)) + " · " + L.privacy_link(v))
        + el("p", c("lab-note"), FOOTER_NOTE + " · " + esc(v.site.tagline)),
    )
    return el(
        F.landmark(v, "footer"),
        c("site-foot"),
        el(
            "div",
            c("shell-row"),
            plate
            + el(F.landmark(v, "nav"), c("foot-sections"), sections, aria_label=w["sections"])
            + el("div", c("foot-groups"), groups)
            + small,
        ),
    )


BLOCKS = {
    ("header", "bar"): header_bar,
    ("menu", "dropdowns"): menu_dropdowns,
    ("trending", "bar"): trending_bar,
    ("hero", "package"): package,
    ("footer", "news"): footer_news,
}
SIDE = {"popular": popular, "signup": signup, "ad-tall": ad_tall, "puzzles": puzzles}
MAIN: dict = {}
ABOVE: dict = {}

CSS = """
.{site-head}{background:#fff;border-bottom:1px solid var(--line)}
.{head-row}{display:grid;grid-template-columns:auto auto 1fr auto auto;align-items:center;gap:1rem;min-height:76px}
.{nav-toggle}{display:inline-flex;gap:.4rem;align-items:center;border:1px solid var(--ink);background:#fff;
  padding:.35rem .7rem;font-size:13px;text-transform:uppercase;letter-spacing:.06em;cursor:pointer}
.{head-date}{font-size:13px;color:var(--muted)}
.{plate}{justify-self:center}
.{plate} svg{height:40px;width:auto}
.{head-search}{display:flex}
.{head-q}{border:1px solid var(--line);padding:.4rem .6rem;width:180px}
.{head-acts}{display:flex;gap:.8rem;align-items:center;margin:0;font-size:13px}
.{sub-btn}{background:var(--brand);color:#fff;padding:.45rem .9rem;text-decoration:none;font-weight:700}
.{sub-note}{color:var(--muted)}
.{sections-nav}{border-top:1px solid var(--ink);border-bottom:3px double var(--ink);background:#fff}
.{nav-list}{display:flex;justify-content:center;gap:.2rem;list-style:none;margin:0;flex-wrap:wrap}
.{nav-item}{position:relative}
.{nav-link}{display:block;padding:.6rem .8rem;color:var(--ink);text-decoration:none;text-transform:uppercase;
  letter-spacing:.06em;font-size:12.5px;font-weight:700}
.{nav-drop}{display:none;position:absolute;top:100%;left:0;z-index:20;background:#fff;border:1px solid var(--line);
  list-style:none;margin:0;padding:.6rem 1rem;min-width:220px;box-shadow:0 8px 20px rgba(0,0,0,.08)}
.{has-drop}:hover>.{nav-drop},.{has-drop}:focus-within>.{nav-drop}{display:grid;gap:.3rem}
.{drop-link}{color:var(--ink);text-decoration:none;font-size:14px}
.{trend-bar}{background:var(--soft);font-size:13.5px}
.{trend-row}{display:flex;gap:1.1rem;align-items:center;margin:0 auto;padding:.5rem 1.25rem;overflow-x:auto;
  white-space:nowrap}
.{trend-link}{color:var(--ink)}
.{package}{display:grid;grid-template-columns:2fr 1fr;gap:1.5rem;margin:1.25rem auto}
.{pkg-head}{grid-column:1/-1;margin:0;font-size:13px;text-transform:uppercase;letter-spacing:.08em;
  border-bottom:2px solid var(--ink);padding-bottom:.3rem}
.{pkg-fig}{margin:0}
.{pkg-fig} img{width:100%;height:auto;aspect-ratio:16/9;object-fit:cover}
.{pkg-cap}{font-size:12.5px;color:var(--muted);margin-top:.3rem}
.{pkg-title}{font-size:1.8rem;line-height:1.2;margin:.4rem 0 0}
.{pkg-title} a,.{pkg-small} a{color:var(--ink);text-decoration:none}
.{pkg-stack}{display:grid;gap:1rem;align-content:start}
.{pkg-item}{border-top:1px solid var(--line);padding-top:.7rem}
.{pkg-small}{margin:0;font-size:1.05rem}
.{pkg-meta}{margin:.3rem 0 0;font-size:12.5px;color:var(--muted)}
.{box}{border-top:3px solid var(--ink);padding-top:.6rem;margin-bottom:1.6rem}
.{box-title}{font-size:14px;text-transform:uppercase;letter-spacing:.08em;margin:0 0 .6rem}
.{pop-list}{margin:0;padding-left:1.4rem;display:grid;gap:.7rem}
.{pop-link}{color:var(--ink);text-decoration:none;font-weight:600}
.{box-brief}{background:var(--soft);padding:1rem}
.{brief-form}{display:flex;gap:.4rem;flex-wrap:wrap}
.{brief-input}{flex:1;min-width:0;padding:.45rem;border:1px solid var(--line)}
.{brief-btn}{background:var(--ink);color:#fff;border:0;padding:.45rem .8rem}
.{ad-tall}{text-align:center;margin-bottom:1.6rem}
.{ad-tag}{font-size:11px;color:var(--muted);margin:0 0 .3rem;text-transform:uppercase}
.{ad-tall} img{margin:0 auto;width:300px;height:auto}
.{games}{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:.5rem}
.{game}{display:flex;gap:.4rem;align-items:center;border:1px solid var(--line);padding:.5rem;color:var(--ink);
  text-decoration:none;font-size:14px}
.{site-foot}{background:var(--foot-bg);color:var(--foot-ink);margin-top:2.5rem;padding:2rem 0;font-size:13.5px}
.{site-foot} a{color:inherit;text-decoration:none}
.{foot-plate} svg{height:34px;width:auto}
.{foot-sections}{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:1.2rem;margin:1.5rem 0;
  padding:1.5rem 0;border-block:1px solid rgba(255,255,255,.2)}
.{fs-head}{font-size:13px;text-transform:uppercase;letter-spacing:.06em;margin:0 0 .4rem}
.{fs-list},.{fg-list}{list-style:none;margin:0;padding:0;display:grid;gap:.25rem}
.{foot-groups}{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:1.2rem}
.{small-print}{margin-top:1.5rem;font-size:12.5px;opacity:.8}
@media (max-width:900px){
.{head-row}{grid-template-columns:auto 1fr auto;min-height:60px}
.{head-date},.{head-search},.{sub-note}{display:none}
.{plate} svg{height:30px}
.{package}{grid-template-columns:1fr}
.{foot-sections}{grid-template-columns:repeat(2,minmax(0,1fr))}
.{foot-groups}{grid-template-columns:repeat(2,minmax(0,1fr))}
}
@media (max-width:640px){
.{toggle-text},.{head-login}{display:none}
.{sections-nav}{display:none}
.{sections-nav}[data-open]{display:block}
.{nav-list}{flex-direction:column}
.{nav-drop}{position:static;display:grid;box-shadow:none;border:0;padding:0 1rem .5rem}
}
"""
