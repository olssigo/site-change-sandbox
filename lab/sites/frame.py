"""The page around the records, the way real sites build it.

A real list sits among a top bar, a header with a search box, a menu several
levels deep, a breadcrumb, banners, a filter sidebar, a sort bar, lists that
look like the records ("customers also viewed"), a newsletter box, a footer of
link groups, a cookie notice and a help button. None of it is a record: it is
never part of the truth, and its titles never repeat a record's.

Everything here is drawn from the seed and the site, not from the step, so the
furniture stays put while the records change.
"""

from __future__ import annotations

import dataclasses
import datetime as dt
import json
import re
from typing import Callable, Optional

from .. import data as D
from .. import images
from ..html import el, esc, html_open, void
from .skeleton import Skeleton, classic, relaunch
from .text import FOOTER_NOTE, FRAME, SITE_FRAME, TITLE_MARK

ALSO_COUNT = 8
RECENT_COUNT = 6
POPULAR_COUNT = 10


@dataclasses.dataclass(frozen=True)
class Look:
    """What makes one site look like itself."""

    palette: dict  # CSS custom properties (colors, radius, shadow, font)
    categories: tuple  # top menu entries
    words: tuple  # nouns for menu links, searches and tags
    brands: tuple  # made-up brands for the filter list
    swatches: tuple  # (name, color) pairs for the color filter
    lookalike: Callable  # (rng, today, taken) -> {"title", "price", "rating"}: an item that is not a record
    hero_pages: tuple = ()  # page keys with a banner carousel
    filter_pages: tuple = ()  # page keys with a filter sidebar
    logo_color: str = "#111827"
    cart: bool = True  # a cart in the header
    primary: Optional[tuple] = ("add_to_cart", "i-cart")  # (text key, icon) of a record's main button
    side: str = "filters"  # beside the records: "filters" or "submenu" (the site's sections)
    price_filter: bool = True
    rating_filter: bool = True
    detail: str = "product"  # a single record's page: "product" (gallery and buy box) or "article"
    extra_css: str = ""  # rules of this site only, written like FRAME_CSS
    ghost: tuple = ("helpful", "share")  # text keys of the small buttons on records without a main button
    rail_photos: bool = True  # look-alike lists with pictures (or plain lists of links)
    skeleton: Optional[Skeleton] = None  # how the site builds its pages (None: the classic template)

    @property
    def frame(self) -> Skeleton:
        return self.skeleton or classic(self.side)


SANS = 'system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",sans-serif'
SERIF = 'Georgia,"Times New Roman",serif'
CJK = 'system-ui,-apple-system,"Hiragino Sans","Apple SD Gothic Neo","Noto Sans CJK JP","Malgun Gothic",sans-serif'


def palette(
    brand: str,
    accent: str,
    *,
    font: str = SANS,
    size: str = "15px",
    ink: str = "#1f2328",
    muted: str = "#667085",
    bg: str = "#f6f7f9",
    soft: str = "#eef2f4",
    line: str = "#e4e7ec",
    radius: int = 12,
    shadow: str = "0 1px 2px rgba(16,24,40,.06)",
    top: tuple = ("#111827", "#e5e7eb"),
    foot: tuple = ("#111827", "#d1d5db"),
    head_bg: str = "#fff",
    menu: tuple = ("#fff", "#1f2328"),
    star: str = "#f59f00",
) -> dict:
    """A site's colors, type and shapes as CSS custom properties (what FRAME_CSS reads)."""
    return {
        "--font": font,
        "--size": size,
        "--ink": ink,
        "--muted": muted,
        "--bg": bg,
        "--card-bg": "#fff",
        "--soft": soft,
        "--line": line,
        "--line-strong": "#cfd4dc",
        "--link": brand,
        "--brand": brand,
        "--accent": accent,
        "--star": star,
        "--radius": f"{radius}px",
        "--radius-lg": f"{radius + 4}px",
        "--btn-radius": f"{max(0, radius - 2)}px",
        "--pill": "999px" if radius >= 8 else f"{radius}px",
        "--shadow": shadow,
        "--shadow-lg": "0 12px 32px rgba(16,24,40,.16)",
        "--top-bg": top[0],
        "--top-ink": top[1],
        "--head-bg": head_bg,
        "--menu-bg": menu[0],
        "--menu-ink": menu[1],
        "--foot-bg": foot[0],
        "--foot-ink": foot[1],
    }


LANGUAGES = (
    ("en", "English"),
    ("de", "Deutsch"),
    ("ko", "한국어"),
    ("ja", "日本語"),
    ("th", "ไทย"),
    ("vi", "Tiếng Việt"),
    ("ar", "العربية"),
)


def text(lang: str, site: str = "") -> dict:
    """The furniture's words: the language's set with the site's own wording on top.

    ``site@lang`` holds a site's wording for a language other than its own (after a language switch).
    """
    own = SITE_FRAME.get(f"{site}@{lang}")
    return {**(FRAME.get(lang) or FRAME["en"]), **(own if own is not None else SITE_FRAME.get(site, {}))}


def skeleton_of(v) -> Skeleton:
    """The skeleton a page is drawn on: the site's own, or the new template after a relaunch (A6)."""
    sk = v.look.frame
    traits = getattr(v, "t", None)
    return relaunch(sk) if traits is not None and traits.relaunch else sk


def landmark(v, semantic: str) -> str:
    """The tag the site writes for a landmark (a site built of divs writes div)."""
    style = skeleton_of(v).tags
    if style == "semantic" or (style == "mixed" and semantic in ("header", "footer", "main")):
        return semantic
    return "div"


def slug(word: str) -> str:
    return "-".join(word.lower().replace("&", "and").split())


def use(c, icon: str, cls: str = "icon") -> str:
    return f'<svg class="{c(cls)}" aria-hidden="true"><use href="#{icon}"></use></svg>'


def stars(c, value: float, small: bool = False) -> str:
    """Five stars, filled to ``value`` out of five (a picture: its number, if any, is drawn next to it)."""
    row = "".join(use(c, "i-star", "star") for _ in range(5))
    width = max(0, min(100, round(value / 5 * 100)))
    return el(
        "span",
        c("stars", "stars-sm" if small else None),
        el("span", c("stars-off"), row) + el("span", c("stars-on"), row, style=f"width:{width}%"),
        aria_hidden="true",
    )


# --- head ---------------------------------------------------------------------------


def head(v, title: str, css: str) -> str:
    brand = v.site.brand
    crumbs = crumb_items(v)
    breadcrumb = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "item": href}
            for i, (name, href) in enumerate(crumbs)
        ],
    }
    website = {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": brand,
        "url": "/",
        "potentialAction": {
            "@type": "SearchAction",
            "target": "/search?q={search_term_string}",
            "query-input": "required name=search_term_string",
        },
    }
    config = {"site": v.site.name, "lang": v.lang, "currency": "auto", "features": {"wishlist": True, "chat": True}}
    banner = images.photo_url("sized", D.token(v.seed, v.site.name, "og", length=8), 1200, 630)
    return (
        '<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>{esc(title)} · {esc(brand)}{TITLE_MARK}</title>"
        f'<meta name="description" content="{esc(v.site.tagline)}. {esc(title)}.">'
        f'<meta property="og:title" content="{esc(title)}"><meta property="og:type" content="website">'
        f'<meta property="og:site_name" content="{esc(brand)}"><meta property="og:image" content="{banner}">'
        f'<meta name="theme-color" content="{v.look.palette.get("--brand", "#111827")}">'
        f'<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="canonical" href="{esc(v.page.path)}">'
        f"<style>{css}</style>"
        f'<script type="application/ld+json">{json.dumps(breadcrumb, ensure_ascii=False)}</script>'
        f'<script type="application/ld+json">{json.dumps(website, ensure_ascii=False)}</script>'
        f'<script id="app-config" type="application/json">{json.dumps(config)}</script>'
        "<script>window.dataLayer=window.dataLayer||[];function track(){dataLayer.push(arguments)}"
        f"track('page_view',{json.dumps({'path': v.page.path})});</script>"
    )


# --- top of the page -------------------------------------------------------------------------


def category_of(v) -> str:
    cats = v.look.categories
    return cats[int(D.token(v.site.name, v.page.key, "cat"), 16) % len(cats)]


def crumb_items(v) -> list:
    t = v.ft
    cat = category_of(v)
    return [(t["home"], "/"), (cat, f"/c/{slug(cat)}"), (v.heading(v.page.heading), v.page.path)]


def topbar(v) -> str:
    c, t = v.c, v.ft
    left = el("span", c("topbar-note"), use(c, "i-pin") + esc(t["ship_to"]))
    langs = el(
        "label",
        c("lang-pick"),
        use(c, "i-globe")
        + el("span", c("sr-only"), esc(t["language"]))
        + el(
            "select",
            c("lang-select"),
            "".join(
                el("option", None, name, value=code, selected=(code == v.lang) or None) for code, name in LANGUAGES
            ),
            name="lang",
        ),
    )
    links = "".join(
        el("li", None, el("a", c("topbar-link"), esc(t[k]), href=href))
        for k, href in (("help", "/help"), ("track", "/orders"), ("sign_in", "/login"), ("register", "/join"))
    )
    inner = left + el("div", c("topbar-right"), langs + el("ul", c("topbar-links"), links))
    return el("div", c("topbar"), el("div", c("shell-row"), inner))


def header(v) -> str:
    c, t = v.c, v.ft
    logo = el(
        "a",
        c("logo"),
        images.logo_svg(v.site.brand, v.site.name, v.look.logo_color),
        href="/",
        aria_label=v.site.brand,
    )
    toggle = el(
        "button",
        c("btn-icon", "menu-toggle"),
        use(c, "i-menu") + el("span", c("sr-only"), esc(t["menu"])),
        type="button",
        aria_controls="main-menu",
        aria_expanded="false",
    )
    search = el(
        "form",
        c("search"),
        el("label", c("sr-only"), esc(t["search"]), for_="q")
        + void("input", c("search-input"), type="search", id="q", name="q", placeholder=t["search_hint"])
        + el("button", c("search-btn"), use(c, "i-search") + el("span", c("sr-only"), esc(t["search"])), type="submit"),
        action="/search",
        role="search",
    )
    r = D.rng(v.seed, v.site.name, "counts")
    actions = "".join(
        el(
            "a",
            c("hdr-action"),
            use(c, icon) + el("span", c("hdr-label"), esc(t[key])) + (el("span", c("dot"), str(n)) if n else ""),
            href=href,
        )
        for key, icon, href, n in (
            ("account", "i-user", "/account", 0),
            ("alerts", "i-bell", "/account/alerts", r.randint(1, 9)),
            ("wishlist", "i-heart", "/wishlist", r.randint(0, 5)),
            ("cart", "i-cart", "/cart", r.randint(1, 4)),
        )
        if key != "cart" or v.look.cart
    )
    return el(
        "header",
        c("header"),
        el("div", c("shell-row", "header-row"), toggle + logo + search + el("nav", c("hdr-actions"), actions)),
    )


def menu(v, panel: bool = False) -> str:
    """The main menu, every section with its links; as a ``panel`` it waits at the end of the page, hidden."""
    c, t = v.c, v.ft
    look = v.look
    r = D.rng(v.seed, v.site.name, "menu")
    tops = []
    for cat in look.categories:
        cols = []
        for heading in (t["popular"], t["new_in"], t["more_in"], t["tags"]):
            words = r.sample(look.words, 8)
            links = "".join(
                el("li", None, el("a", c("mega-link"), esc(w), href=f"/c/{slug(cat)}/{slug(w)}")) for w in words
            )
            cols.append(
                el("div", c("mega-col"), el("p", c("mega-title"), esc(heading)) + el("ul", c("mega-list"), links))
            )
        promo = el(
            "a",
            c("mega-promo"),
            el("span", None, esc(t["see_all"])) + use(c, "i-chevron"),
            href=f"/c/{slug(cat)}",
        )
        mega = el("div", c("mega"), "".join(cols) + promo)
        tops.append(el("li", c("menu-top"), el("a", c("menu-link"), esc(cat), href=f"/c/{slug(cat)}") + mega))
    all_link = el("li", c("menu-top", "menu-all"), el("a", c("menu-link"), use(c, "i-menu") + esc(t["all"]), href="/c"))
    return el(
        "nav",
        c("menu"),
        el("div", c("shell-row"), el("ul", c("menu-list"), all_link + "".join(tops))),
        id="main-menu",
        aria_label=t["menu"],
        hidden="hidden" if panel else None,
        data_layer="" if panel else None,
    )


def notice(v) -> str:
    c, t = v.c, v.ft
    items = el("span", None, use(c, "i-truck") + esc(t["delivery_note"])) + el(
        "span", None, use(c, "i-shield") + esc(t["returns"])
    )
    return el("div", c("notice"), el("div", c("shell-row"), items), role="note")


def crumbs(v) -> str:
    c, t = v.c, v.ft
    items = crumb_items(v)
    lis = []
    for i, (name, href) in enumerate(items):
        last = i == len(items) - 1
        inner = el("span", None, esc(name), aria_current="page") if last else el("a", None, esc(name), href=href)
        lis.append(el("li", c("crumb"), inner))
    return el(landmark(v, "nav"), c("crumbs"), el("ol", c("crumb-list"), "".join(lis)), aria_label=t["crumbs"])


def hero(v) -> str:
    c, t = v.c, v.ft
    slides = []
    for i, (title, body, cta) in enumerate(t["slides"]):
        key = f"{v.site.name}{i}"
        slides.append(
            el(
                "div",
                c("slide"),
                el(
                    "div",
                    c("slide-copy"),
                    el("h2", c("slide-title"), esc(title))
                    + el("p", c("slide-text"), esc(body))
                    + el("a", c("btn", "btn-light"), esc(cta), href=f"/c/{slug(title)}"),
                ),
                style=f"background-image:url(/static/banner/{key}_1200x360.svg)",
                role="group",
                aria_label=f"{t['slide']} {i + 1}",
            )
        )
    dots = "".join(
        el("button", c("dot-btn"), el("span", c("sr-only"), f"{t['slide']} {i + 1}"), type="button", data_go=str(i))
        for i in range(len(slides))
    )
    arrows = el(
        "button",
        c("hero-prev", "btn-icon"),
        use(c, "i-chevron") + el("span", c("sr-only"), esc(t["prev_slide"])),
        type="button",
    ) + el(
        "button",
        c("hero-next", "btn-icon"),
        use(c, "i-chevron") + el("span", c("sr-only"), esc(t["next_slide"])),
        type="button",
    )
    return el(
        "section",
        c("hero"),
        el("div", c("slides"), "".join(slides)) + arrows + el("div", c("dots"), dots),
        aria_roledescription="carousel",
    )


# --- beside the records -------------------------------------------------------------------------


def filters(v) -> str:
    c, t = v.c, v.ft
    look = v.look
    r = D.rng(v.seed, v.page.key, "filters")

    def group(title: str, body: str, open_: bool = True) -> str:
        return el(
            "details",
            c("fgroup"),
            el("summary", c("fgroup-title"), esc(title)) + el("div", c("fgroup-body"), body),
            open=open_ or None,
        )

    def check(name: str, label: str, n: Optional[int]) -> str:
        box = void("input", None, type="checkbox", name=name, value=slug(label))
        count = el("span", c("fcount"), f"({n})") if n is not None else ""
        return el("li", None, el("label", c("fcheck"), box + el("span", None, esc(label)) + count))

    brands = el("ul", c("flist"), "".join(check("brand", b, r.randint(3, 240)) for b in look.brands))
    low, high = r.choice([(0, 50), (10, 100), (20, 200)])
    price = el(
        "div",
        c("frange"),
        el("label", None, el("span", c("sr-only"), esc(t["min"])) + _input(c, "number", "min", str(low)))
        + el("span", None, "–")
        + el("label", None, el("span", c("sr-only"), esc(t["max"])) + _input(c, "number", "max", str(high)))
        + el("button", c("btn", "btn-sm"), esc(t["apply"]), type="submit"),
    )
    rating = el(
        "ul",
        c("flist"),
        "".join(
            el(
                "li",
                None,
                el(
                    "a", c("frating"), stars(c, n, small=True) + el("span", None, esc(t["and_up"])), href=f"?rating={n}"
                ),
            )
            for n in (4, 3, 2, 1)
        ),
    )
    colors = el(
        "ul",
        c("swatches"),
        "".join(
            el(
                "li",
                None,
                el(
                    "button",
                    c("swatch"),
                    el("span", c("sr-only"), esc(name)),
                    type="button",
                    style=f"background:{hex_}",
                    title=name,
                ),
            )
            for name, hex_ in look.swatches
        ),
    )
    avail = el("ul", c("flist"), check("stock", t["in_stock"], None) + check("ship", t["free_ship"], None))
    form = el(
        "form",
        c("filter-form"),
        el(
            "div",
            c("filters-head"),
            el("h2", c("filters-title"), use(c, "i-filter") + esc(t["filters"]))
            + el("a", c("filters-clear"), esc(t["clear"]), href=v.page.path),
        )
        + group(t["brand"], brands)
        + (group(t["price"], price) if look.price_filter else "")
        + (group(t["rating"], rating) if look.rating_filter else "")
        + (group(t["color"], colors, open_=False) if look.swatches else "")
        + group(t["availability"], avail),
        action=v.page.path,
    )
    return el(landmark(v, "aside"), c("filters"), form, aria_label=t["filters"])


def _input(c, type_: str, name: str, value: str) -> str:
    return void("input", c("finput"), type=type_, name=name, value=value, inputmode="numeric")


def toolbar(v, total: int) -> str:
    c, t = v.c, v.ft
    options = "".join(el("option", None, esc(s), value=str(i)) for i, s in enumerate(t["sorts"]))
    views = el(
        "div",
        c("views"),
        el(
            "button",
            c("btn-icon", "is-on"),
            use(c, "i-grid") + el("span", c("sr-only"), esc(t["grid_view"])),
            type="button",
        )
        + el("button", c("btn-icon"), use(c, "i-list") + el("span", c("sr-only"), esc(t["list_view"])), type="button"),
    )
    return el(
        "div",
        c("toolbar"),
        el("p", c("results"), esc(t["results"].format(n=D.fmt_int(total, v.page.lang))))
        + el(
            "label",
            c("sorter"),
            el("span", None, esc(t["sort"])) + el("select", c("sort-select"), options, name="sort"),
        )
        + views,
    )


# --- look-alike lists ---------------------------------------------------------------------------


def lookalikes(v, label: str, n: int) -> list:
    """Items in the site's own shape that are not records (their titles never repeat or contain one)."""
    titles = v.all_titles()
    taken = set(titles)
    r = D.rng(v.seed, v.page.key, label)
    out = []
    for i in range(n):
        item = v.look.lookalike(r, v.today, taken)
        while any(t in item["title"] or item["title"] in t for t in titles):
            item = v.look.lookalike(r, v.today, taken)
        rid = D.token(v.seed, v.page.key, label, i, length=8)
        out.append((rid, v.site.item_href(rid), item))
    return out


def _rail_when(v, rid: str) -> str:
    """The date a dated look-alike shows (an event's day, a story's day): made from its id, never a record's."""
    day = dt.date(2026, 12, 1) + dt.timedelta(days=int(rid[:4], 16) % 45)
    return el("time", v.c("rail-when"), esc(D.fmt_date(day, v.lang)), datetime=day.isoformat())


def _rail_other(v, form: str, label: str, title: str, n: int, with_alt: bool) -> str:
    """A look-alike list in a site's own form: picture cards, plain links, or a strip of small pictures."""
    c = v.c
    items = []
    for rid, href, item in lookalikes(v, label, n):
        key = D.token(v.seed, "photo", rid, length=8)
        alt = item["title"] if with_alt else ""
        if form in ("cards", "cards-dated"):
            src = images.photo_url("sized", key, 400, 300)
            img = void("img", None, src=src, alt=alt, loading="lazy", width="400", height="300")
            when = _rail_when(v, rid) if form == "cards-dated" else ""  # an event's card leads with its day
            items.append(
                el(
                    "article",
                    c("rcard"),
                    el("a", c("rcard-pic"), img, href=href, tabindex="-1")
                    + when
                    + el("h3", c("rcard-title"), el("a", None, esc(item["title"]), href=href))
                    + el("p", c("rcard-meta"), esc(item["price"])),
                )
            )
        elif form == "strip":
            src = images.photo_url("sized", key, 160, 160)
            img = void("img", None, src=src, alt=alt, loading="lazy", width="160", height="160")
            items.append(
                el(
                    "li",
                    None,
                    el(
                        "a",
                        c("rs-link"),
                        img
                        + el("span", c("rs-title"), esc(item["title"]))
                        + el("span", c("rs-price"), esc(item["price"])),
                        href=href,
                    ),
                )
            )
        else:  # links
            items.append(
                el("li", None, el("a", None, esc(item["title"]), href=href) + el("small", None, esc(item["price"])))
            )
    if form in ("cards", "cards-dated"):
        body = el("h2", c("rail-title"), esc(title)) + el("div", c("rcards"), "".join(items))
    elif form == "strip":
        body = el("h3", c("rail-title"), esc(title)) + el("ul", c("rstrip"), "".join(items))
    else:
        body = el("h2", c("rail-title"), esc(title)) + el("ul", c("rlinks"), "".join(items))
    return el("section", c("rail", f"rail-{form}"), body, aria_label=title)


def rail(v, label: str, title: str, n: int, with_alt: bool, with_stars: bool) -> str:
    c = v.c
    form = skeleton_of(v).rail_form
    if form not in ("tiles", "tiles-dated"):
        return _rail_other(v, form, label, title, n, with_alt)
    tiles = []
    for rid, href, item in lookalikes(v, label, n):
        src = images.photo_url("sized", D.token(v.seed, "photo", rid, length=8), 240, 240)
        alt = item["title"] if with_alt else None
        img = void("img", c("tile-img"), src=src, alt=alt, loading="lazy", width="240", height="240")
        if form == "tiles-dated":  # a story tile: its headline and its day, no price or likes
            body = el("a", c("tile-title"), esc(item["title"]), href=href) + _rail_when(v, rid)
            tiles.append(el("div", c("tile"), el("a", c("tile-pic"), img, href=href, tabindex="-1") + body))
            continue
        body = el("a", c("tile-title"), esc(item["title"]), href=href) + el("span", c("tile-price"), esc(item["price"]))
        if with_stars and item.get("rating"):
            body += el("span", c("tile-rating"), stars(c, float(item["rating"]), small=True) + esc(item["rating"]))
        seen = D.fmt_int(int(rid[:4], 16) % 9000 + 40, v.lang)
        liked = int(rid[4:6], 16)
        body += el(
            "span", c("tile-meta"), use(c, "i-eye", "icon-sm") + seen + use(c, "i-heart", "icon-sm") + str(liked)
        )
        if v.look.rail_photos:
            tiles.append(el("div", c("tile"), el("a", c("tile-pic"), img, href=href, tabindex="-1") + body))
        else:
            tiles.append(el("li", c("tile", "tile-row"), body))
    if v.look.rail_photos:
        track = el("div", c("rail-track"), "".join(tiles))
    else:
        track = el("ol", c("rail-list"), "".join(tiles))
    return el(landmark(v, "section"), c("rail"), el("h2", c("rail-title"), esc(title)) + track, aria_label=title)


def related_searches(v, label: str, title: str, n: int) -> str:
    """Searches near the one that found nothing, each with how many it finds."""
    c = v.c
    r = D.rng(v.seed, v.page.key, label)
    words = r.sample(v.look.words, min(n, len(v.look.words)))
    items = "".join(
        el(
            "li",
            None,
            el(
                "a",
                c("chip"),
                esc(w) + el("span", c("chip-count"), D.fmt_int(r.randint(3, 2400), v.lang)),
                href=f"/search?q={slug(w)}",
            ),
        )
        for w in words
    )
    return el("section", c("related"), el("h2", c("rail-title"), esc(title)) + el("ul", c("chips"), items))


def suggestions(v, label: str, title: str, n: int) -> str:
    """What a site shows where an empty list was: full cards of items like the records, none of them a record."""
    c = v.c
    r = D.rng(v.seed, v.page.key, label, "kinds")
    cards = []
    for rid, href, item in lookalikes(v, label, n):
        src = images.photo_url("sized", D.token(v.seed, "photo", rid, length=8), 400, 300)
        img = void("img", None, src=src, alt=item["title"], loading="lazy", width="400", height="300")
        meta = el("span", c("sg-kind"), esc(r.choice(v.look.words))) + _rail_when(v, rid)
        cards.append(
            el(
                "article",
                c("sg-card"),
                el("a", c("sg-pic"), img, href=href, tabindex="-1")
                + el(
                    "div",
                    c("sg-body"),
                    el("h3", c("sg-title"), el("a", None, esc(item["title"]), href=href))
                    + el("p", c("sg-price"), esc(item["price"]))
                    + el("p", c("sg-meta"), meta),
                ),
            )
        )
    body = el("h2", c("rail-title"), esc(title)) + el("div", c("sg-grid"), "".join(cards))
    return el("section", c("rail", "suggestions"), body, aria_label=title)


def rails(v, listing: bool) -> str:
    """Lists of items that look like records but are not: what real pages pad their records with."""
    t = v.ft

    def n(count: int) -> int:
        return count if v.look.rail_photos else count * 3 // 2  # plain lists are compact: more rows fit

    out = rail(v, "also", t["also"], n(ALSO_COUNT), True, True)
    if not listing:
        out = rail(v, "bought", t["bought"], n(4), True, True) + out
    out += rail(v, "popular", t["popular_in"].format(cat=category_of(v)), n(POPULAR_COUNT), True, True)
    return out + rail(v, "recent", t["recent"], n(RECENT_COUNT), False, False)


# --- bottom of the page ---------------------------------------------------------------------------


def trending(v) -> str:
    c, t = v.c, v.ft
    r = D.rng(v.seed, v.site.name, "trending")
    searches = "".join(
        el("li", None, el("a", c("chip"), use(c, "i-search") + esc(w.lower()), href=f"/search?q={slug(w)}"))
        for w in r.sample(v.look.words, 10)
    )
    tags = "".join(
        el("li", None, el("a", c("chip", "chip-soft"), f"#{esc(slug(w))}", href=f"/t/{slug(w)}"))
        for w in r.sample(v.look.words, 14)
    )
    return el(
        "section",
        c("trending"),
        el(
            "div",
            c("shell-row", "trend-row"),
            el("div", None, el("h2", c("rail-title"), esc(t["trending"])) + el("ul", c("chips"), searches))
            + el("div", None, el("h2", c("rail-title"), esc(t["tags"])) + el("ul", c("chips"), tags)),
        ),
    )


def newsletter(v) -> str:
    c, t = v.c, v.ft
    form = el(
        "form",
        c("news-form"),
        el("label", c("sr-only"), esc(t["email"]), for_="news-email")
        + void("input", c("news-input"), type="email", id="news-email", name="email", placeholder=t["email"])
        + el("button", c("btn"), esc(t["subscribe"]), type="submit"),
        action="/newsletter",
        method="post",
    )
    copy = el(
        "div",
        None,
        el("h2", c("news-title"), use(c, "i-mail") + esc(t["news_title"])) + el("p", None, esc(t["news_text"])),
    )
    return el("section", c("newsletter"), el("div", c("shell-row", "news-row"), copy + form))


def _badge(c, label: str, icon: str) -> str:
    svg = (
        '<svg viewBox="0 0 180 44" width="180" height="44" aria-hidden="true">'
        '<rect width="180" height="44" rx="9" fill="#111"/>'
        '<rect x="14" y="10" width="15" height="24" rx="3" fill="none" stroke="#fff" stroke-width="2"/>'
        f'<text x="40" y="27" fill="#fff" font-family="system-ui,sans-serif" font-size="11.5">{esc(label)}</text></svg>'
    )
    return el("a", c("app-badge"), svg + el("span", c("sr-only"), esc(label)), href=f"/app/{icon}")


def footer(v, form: str = "") -> str:
    """The footer; the ``sitemap`` form lists more of every section and adds the archive by month."""
    c, t = v.c, v.ft
    per_section = 16 if form == "sitemap" else 8
    brand = v.site.brand
    cols = "".join(
        el(
            "div",
            c("foot-col"),
            el("h3", c("foot-title"), esc(title))
            + el(
                "ul",
                c("foot-list"),
                "".join(el("li", None, el("a", c("foot-link"), esc(x), href=f"/info/{slug(x)}")) for x in links),
            ),
        )
        for title, links in t["foot_groups"]
    )
    social = "".join(
        el(
            "li",
            None,
            el("a", c("social-link"), use(c, icon) + el("span", c("sr-only"), esc(name)), href=f"/go/{name}"),
        )
        for icon, name in (
            ("i-camera", "photos"),
            ("i-play", "videos"),
            ("i-feed", "feed"),
            ("i-chat", "community"),
            ("i-mail", "mail"),
        )
    )
    side = el(
        "div",
        c("foot-side"),
        el("h3", c("foot-title"), esc(t["app"]))
        + el("div", c("app-badges"), _badge(c, t["app_a"], "phone") + _badge(c, t["app_b"], "tablet"))
        + el("h3", c("foot-title"), esc(t["follow"]))
        + el("ul", c("social"), social),
    )
    legal = el(
        "div",
        c("legal"),
        el("p", None, esc(t["company"].format(brand=brand)))
        + el("p", None, esc(t["rights"].format(brand=brand)))
        + el("p", c("lab-note"), FOOTER_NOTE + " · " + esc(v.site.tagline)),
    )
    r = D.rng(v.seed, v.site.name, "sitemap")
    sitemap = el(
        "nav",
        c("sitemap"),
        el("h2", c("foot-title"), esc(t["sitemap"]))
        + el(
            "div",
            c("sitemap-grid"),
            "".join(
                el(
                    "div",
                    None,
                    el("h3", c("sitemap-head"), el("a", None, esc(cat), href=f"/c/{slug(cat)}"))
                    + el(
                        "ul",
                        c("foot-list"),
                        "".join(
                            el("li", None, el("a", c("foot-link"), esc(w), href=f"/c/{slug(cat)}/{slug(w)}"))
                            for w in r.sample(v.look.words, per_section)
                        ),
                    ),
                )
                for cat in v.look.categories
            ),
        ),
        aria_label=t["sitemap"],
    )
    if form == "sitemap":
        months = D.MONTHS_AR if v.lang == "ar" else D.MONTHS_EN
        this_year = v.today.year if hasattr(v, "today") else 2026
        years = tuple(this_year - k for k in range(6))  # the paper's archive, six years back
        archive = "".join(
            el(
                "div",
                None,
                el("h3", c("sitemap-head"), str(y))
                + el(
                    "ul",
                    c("foot-list", "archive"),
                    "".join(
                        el("li", None, el("a", c("foot-link"), esc(m), href=f"/archive/{y}/{i + 1:02d}"))
                        for i, m in enumerate(months)
                    ),
                ),
            )
            for y in years
        )
        sitemap += el("nav", c("sitemap"), el("div", c("sitemap-grid"), archive), aria_label=t["sitemap"])
    return el(
        "footer",
        c("foot"),
        el("div", c("shell-row"), sitemap)
        + el("div", c("shell-row", "foot-grid"), cols + side)
        + el("div", c("shell-row"), legal),
    )


def cookie(v, form: str = "") -> str:
    c, t = v.c, v.ft
    buttons = (
        el("button", c("btn"), esc(t["cookie_all"]), type="button", data_consent="all")
        + el("button", c("btn", "btn-line"), esc(t["cookie_needed"]), type="button", data_consent="needed")
        + el("a", c("cookie-more"), esc(t["cookie_settings"]), href="/info/cookie-settings")
    )
    return el(
        "div",
        c("cookie", f"cookie-{form}" if form else None),
        el("p", c("cookie-text"), el("strong", None, esc(t["cookie_title"])) + " " + esc(t["cookie"]))
        + el("div", c("cookie-actions"), buttons),
        role="dialog",
        aria_label=t["cookie_title"],
        aria_modal="false",
        id="cookie-bar",
    )


def chat(v) -> str:
    c, t = v.c, v.ft
    return el(
        "a", c("chat"), use(c, "i-chat") + el("span", c("sr-only"), esc(t["chat"])), href="/help/chat", title=t["chat"]
    )


# Scripts the page runs: no request leaves the site.
PAGE_SCRIPT = (
    "(function(){"
    # Images marked data-src get their address once the page (or a part drawn later) is there.
    "function fill(root){root.querySelectorAll('[data-srcset]').forEach(function(i){"
    "i.srcset=i.getAttribute('data-srcset');i.removeAttribute('data-srcset')});"
    "root.querySelectorAll('img[data-src]').forEach(function(i){i.src=i.getAttribute('data-src');"
    "i.removeAttribute('data-src')});root.querySelectorAll('*').forEach(function(e){if(e.shadowRoot)fill(e.shadowRoot)})}"
    "fill(document);new MutationObserver(function(){fill(document)}).observe(document.documentElement,"
    "{childList:true,subtree:true});"
    # The cookie notice goes away when answered.
    "document.querySelectorAll('[data-consent]').forEach(function(b){b.addEventListener('click',function(){"
    "var bar=document.getElementById('cookie-bar');if(bar)bar.remove();document.body.classList.add('no-cookie')})});"
    # The banner carousel moves with its buttons.
    "var s=document.querySelector('[aria-roledescription=carousel]');if(s){var t=s.firstElementChild,n=0,"
    "k=t.children.length,d=getComputedStyle(t).direction=='rtl'?-1:1;"
    "function go(i){n=(i+k)%k;t.scrollTo({left:d*t.clientWidth*n,behavior:'smooth'})}"
    "s.querySelectorAll('[data-go]').forEach(function(b){b.addEventListener('click',function(){go(+b.dataset.go)})});"
    "var p=s.querySelectorAll('button');p[0].addEventListener('click',function(){go(n-1)});"
    "p[1].addEventListener('click',function(){go(n+1)})}"
    # A menu button opens what it controls: the menu on small screens, or a layer kept hidden until then.
    "document.querySelectorAll('button[aria-controls]').forEach(function(m){m.addEventListener('click',function(){"
    "var o=m.getAttribute('aria-expanded')!=='true';m.setAttribute('aria-expanded',o);"
    "var e=document.getElementById(m.getAttribute('aria-controls'));if(!e)return;e.toggleAttribute('data-open',o);"
    "if(e.hasAttribute('data-layer'))e.hidden=!o})})"
    "})();"
)


def submenu(v) -> str:
    """The site's sections beside the records (where a shop would put its filters)."""
    from . import PAGES

    c, t = v.c, v.ft
    links = "".join(
        el(
            "li",
            c("sub-item"),
            el(
                "a",
                c("sub-link"),
                esc(v.heading(p.heading)),
                href=p.path,
                aria_current="page" if p.path == v.page.path else None,
            ),
        )
        for p in PAGES
        if p.site == v.site.name
    )
    extra = "".join(
        el("li", c("sub-item"), el("a", c("sub-link"), esc(w), href=f"/info/{slug(w)}")) for w in t["foot_groups"][0][1]
    )
    return el(
        landmark(v, "aside"),
        c("submenu"),
        el("h2", c("sub-title"), esc(t["filters"])) + el("ul", c("sub-list"), links + extra),
        aria_label=t["filters"],
    )


@dataclasses.dataclass(frozen=True)
class Main:
    """What a page puts in its main area; the skeleton decides the order and the boxes."""

    heading: str
    content: str
    pager: str = ""
    total: Optional[int] = None  # how many results the list says it has (None: not a list)
    rails: bool = True  # look-alike lists come with it (a page that lists nothing has none)


def main_id(sk: Skeleton) -> str:
    return "contents" if sk.tags == "div" else "main"


def side_column(v, sk: Skeleton, names: tuple, m: Main) -> str:
    from . import blocks as B
    from . import kits

    out = []
    for name in names:
        if name in kits.SIDE:
            out.append(kits.SIDE[name](v, m))
            continue
        if name == "filters":
            out.append(filters(v))
        elif name == "submenu":
            out.append(submenu(v))
        elif name == "rails":
            out.append(rails(v, m.total is not None) if m.rails else "")
        elif name == "most-read":
            out.append(B.most_read(v))
        elif name == "ad":
            out.append(B.ad_slot(v))
        elif name == "opinion":
            out.append(B.opinion(v))
        elif name == "prayer":
            out.append(B.prayer(v))
        elif name == "rates":
            out.append(B.rates(v))
        else:
            raise ValueError(name)
    return "".join(out)


def main_inside(v, sk: Skeleton, m: Main) -> str:
    from . import blocks as B
    from . import kits

    c = v.c
    listing = m.total is not None
    parts = []
    for name in sk.main:
        if name in kits.MAIN:
            parts.append(kits.MAIN[name](v, m))
        elif name == "heading":
            parts.append(m.heading)
        elif name == "crumbs":
            parts.append(B.location(v))
        elif name == "crumbs-inline":
            parts.append(crumbs(v))
        elif name == "above":
            if listing and sk.above == "sort":
                parts.append(toolbar(v, m.total))
            elif listing and sk.above == "count":
                parts.append(B.board_count(v, m.total))
            elif listing and sk.above == "tabs":
                parts.append(B.tabs(v))
            elif listing and sk.above in kits.ABOVE:
                parts.append(kits.ABOVE[sk.above](v, m.total))
        elif name == "content":
            parts.append(m.content)
        elif name == "pager":
            parts.append(m.pager)
        elif name == "search":
            parts.append(B.board_search(v) if listing else "")
        elif name == "rails":
            parts.append(rails(v, listing) if m.rails else "")
        elif name == "survey":
            parts.append(B.survey(v))
        elif name == "owner":
            parts.append(B.owner(v))
        else:
            raise ValueError(name)
    inner = "".join(parts)
    for box in reversed(sk.wraps):
        inner = el("div", c(box), inner)
    return inner


def main_area(v, sk: Skeleton, m: Main) -> str:
    from . import blocks as B

    tag = B.tag(v, "main")
    return el(tag, v.c("main"), main_inside(v, sk, m), id=main_id(sk), role="main" if tag != "main" else None)


def content_row(v, sk: Skeleton, m: Main, with_side: bool) -> str:
    from . import blocks as B

    c = v.c
    main = main_area(v, sk, m)
    if not with_side or sk.frame == "single" or not sk.side:
        return el("div", c("shell-row", "layout"), main)
    if sk.frame == "both":  # a column on each side: the first side block on the left, the rest on the right
        left = el(B.tag(v, "aside"), c("side", "side-start"), side_column(v, sk, sk.side[:1], m))
        right = el(B.tag(v, "aside"), c("side", "side-end-col"), side_column(v, sk, sk.side[1:], m))
        return el("div", c("shell-row", "layout", "has-both"), left + main + right)
    side = side_column(v, sk, sk.side, m)
    if not side:  # the side block has nothing to show on this page (a map beside a page that is a map)
        return el("div", c("shell-row", "layout"), main)
    if len(sk.side) > 1:
        side = el(B.tag(v, "aside"), c("side"), side, id="lnb" if sk.tags == "div" else None)
    if sk.frame == "right":
        return el("div", c("shell-row", "layout", "has-filters", "side-end"), main + side)
    return el("div", c("shell-row", "layout", "has-filters"), side + main)


def block(v, sk: Skeleton, name: str, form: str, m: Main, with_side: bool, with_hero: bool) -> str:
    from . import blocks as B
    from . import kits

    c, t = v.c, v.ft
    own = kits.BLOCKS.get((name, form))
    if own is not None:
        if name == "hero" and not with_hero:
            return ""
        return own(v, sk, m, with_side)
    if name == "skip":
        if form == "multi":
            return B.skip_links(v, main_id(sk))
        return el("a", c("skip"), esc(t["skip"]), href=f"#{main_id(sk)}")
    if name == "govbar":
        return B.govbar(v)
    if name == "topbar":
        return B.dateline(v) if form == "dateline" else topbar(v)
    if name == "header":
        if form == "agency":
            return B.agency_header(v)
        if form == "masthead":
            return B.masthead(v)
        return header(v)
    if name == "menu":
        if form == "panel":
            return menu(v, panel=True)
        if form == "two-row":
            return B.two_row_menu(v)
        if form == "sections":
            return B.sections_menu(v)
        return menu(v)
    if name == "notice":
        return notice(v)
    if name == "allmenu":
        return B.all_menu(v)
    if name == "drawer":
        return B.drawer(v)
    if name == "banners":
        return B.banners(v)
    if name == "ticker":
        return B.ticker(v)
    if name == "crumbs":
        return el("div", c("shell-row"), crumbs(v))
    if name == "hero":
        if not with_hero:
            return ""
        if form == "quick":
            return B.quick_links(v)
        if form == "lead":
            return B.lead(v)
        return el("div", c("shell-row"), hero(v))
    if name == "@content":
        return content_row(v, sk, m, with_side)
    if name == "rails" and form == "" and sk.name.endswith("-relaunch"):
        return el("div", c("shell-row"), rails(v, m.total is not None)) if m.rails else ""
    if name == "rails":
        return B.rails_band(v, m.total is not None) if m.rails else ""
    if name == "trending":
        return trending(v)
    if name == "newsletter":
        return newsletter(v)
    if name == "footer":
        return B.agency_footer(v) if form == "agency" else footer(v, form)
    if name == "cookie":
        return cookie(v, form)
    if name == "chat":
        return chat(v)
    raise ValueError(name)


def old_table(v, sk: Skeleton, m: Main, with_side: bool, with_hero: bool) -> str:
    """The whole page in one table: the frame of the site's old pages (header row, side cell and main cell, footer)."""
    c = v.c
    at = sk.blocks.index("@content")
    top = "".join(block(v, sk, *b.partition(":")[::2], m, with_side, with_hero) for b in sk.blocks[:at] if b != "skip")
    bottom = "".join(block(v, sk, *b.partition(":")[::2], m, with_side, with_hero) for b in sk.blocks[at + 1 :])
    side = side_column(v, sk, sk.side, m)
    rows = (
        el("tr", None, el("td", None, top, colspan="2"))
        + el(
            "tr",
            None,
            el("td", c("old-side"), side) + el("td", c("old-main"), main_inside(v, sk, m), id=main_id(sk), role="main"),
        )
        + el("tr", None, el("td", None, bottom, colspan="2"))
    )
    return el("table", c("old-frame"), el("tbody", None, rows), width="100%", cellpadding="0", cellspacing="0")


def document(v, title: str, m: Main, css: str, with_filters: bool, with_hero: bool) -> str:
    """The whole page: head, the skeleton's blocks around the main area."""
    c, t = v.c, v.ft
    sk = skeleton_of(v)
    body = ""
    if any(v.page.path.startswith(p) for p in sk.table_paths):  # the old system: no app box around it
        body = block(v, sk, "skip", "", m, with_filters, with_hero) + old_table(v, sk, m, with_filters, with_hero)
    else:
        for b in sk.blocks:
            name, _, form = b.partition(":")
            body += block(v, sk, name, form, m, with_filters, with_hero)
    old = any(v.page.path.startswith(p) for p in sk.table_paths)
    if sk.sprite == "file":
        if sk.root and not old:
            body = el("div", None, body, id=sk.root)
    elif sk.sprite == "root-end" and sk.root and not old:
        body = el("div", None, body + images.sprite(), id=sk.root)
    elif sk.sprite == "inline":
        if sk.root and not old:
            body = el("div", None, body, id=sk.root)
    else:
        if sk.root and not old:
            body = el("div", None, body, id=sk.root)
        body = body + images.sprite() if sk.sprite == "end" else images.sprite() + body
    body += el("noscript", None, el("p", c("noscript"), esc(t["noscript"]))) + f"<script>{PAGE_SCRIPT}</script>"
    start = f"<!doctype html>\n{html_open(v.lang)}<head>{head(v, title, css)}</head>"
    return icon_file(v, f'{start}<body class="{c("page")}">{body}</body></html>')


SPRITE_FILE = "/static/icons.svg"
_ICON_USE = re.compile(r'<svg class="([^"]*)" aria-hidden="true"><use href="#(i-[a-z-]+)"></use></svg>')


def icon_file(v, html: str) -> str:
    """Icons the site's way: on a site that keeps them in one file every icon points into that file; on a
    site with no sprite every icon is written out in its own svg (neither has a sprite in the page)."""
    look = getattr(v, "look", None)
    mode = look.frame.sprite if look is not None else ""
    if mode == "file":
        return html.replace('<use href="#', f'<use href="{SPRITE_FILE}#')
    if mode == "inline":
        return _ICON_USE.sub(
            lambda m: (
                f'<svg class="{m.group(1)}" {images.ICON_ATTRS} aria-hidden="true">'
                f"{images.inline_icon(m.group(2))}</svg>"
            ),
            html,
        )
    return html


FRAME_CSS = """
:root{--content:1240px}
body{margin:0;font:var(--size,15px)/1.5 var(--font);color:var(--ink);background:var(--bg);padding-bottom:96px}
body.{page}{-webkit-text-size-adjust:100%}
a{color:var(--link)}
button,input,select{font:inherit;color:inherit}
img{max-width:100%;display:block}
.{icon}{width:18px;height:18px;flex:none;vertical-align:-4px}
.{sr-only}{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);
  white-space:nowrap;border:0}
.{skip}{position:absolute;left:-999px}
.{skip}:focus{left:1rem;top:1rem;z-index:99;background:#fff;padding:.5rem 1rem}
.{shell-row}{max-width:var(--content);margin:0 auto;padding:0 1.25rem}
.{topbar}{background:var(--top-bg);color:var(--top-ink);font-size:12.5px}
.{topbar} .{shell-row}{display:flex;justify-content:space-between;align-items:center;gap:1rem;min-height:34px}
.{topbar-note}{display:inline-flex;gap:.35rem;align-items:center}
.{topbar-right}{display:flex;gap:1.2rem;align-items:center}
.{topbar-links}{display:flex;gap:1rem;list-style:none;margin:0;padding:0}
.{topbar-link}{color:inherit;text-decoration:none}
.{lang-pick}{display:inline-flex;gap:.3rem;align-items:center}
.{lang-select}{background:transparent;border:0;font-size:12.5px}
.{header}{position:sticky;top:0;z-index:30;background:var(--head-bg);border-bottom:1px solid var(--line)}
.{header-row}{display:flex;align-items:center;gap:1.2rem;min-height:68px}
.{logo}{display:inline-flex;flex:none}
.{logo} svg{height:32px;width:auto}
.{search}{flex:1;display:flex;align-items:center;max-width:640px;border:2px solid var(--brand);
  border-radius:var(--pill);background:#fff;overflow:hidden}
.{search-input}{flex:1;border:0;padding:.65rem 1rem;outline:0;background:transparent;min-width:0}
.{search-btn}{border:0;background:var(--brand);color:#fff;padding:.65rem 1rem;cursor:pointer;display:flex}
.{hdr-actions}{display:flex;gap:1.1rem;margin-left:auto}
.{hdr-action}{position:relative;display:flex;flex-direction:column;align-items:center;gap:2px;font-size:12px;
  color:var(--ink);text-decoration:none}
.{hdr-action} .{icon}{width:22px;height:22px}
.{dot}{position:absolute;top:-6px;right:-4px;min-width:18px;height:18px;border-radius:9px;background:var(--accent);
  color:#fff;font-size:11px;font-weight:700;text-align:center;line-height:18px;padding:0 4px}
.{btn-icon}{display:inline-flex;align-items:center;justify-content:center;width:38px;height:38px;border-radius:50%;
  border:1px solid var(--line);background:#fff;cursor:pointer}
.{menu-toggle}{display:none}
.{menu}{background:var(--menu-bg);border-bottom:1px solid var(--line)}
.{menu-list}{display:flex;gap:.2rem;list-style:none;margin:0;padding:0;overflow-x:auto}
.{menu-top}{position:static}
.{menu-link}{display:flex;gap:.4rem;align-items:center;padding:.7rem .8rem;color:var(--menu-ink);text-decoration:none;
  font-weight:600;font-size:14px;white-space:nowrap}
.{menu-top}:hover>.{menu-link}{color:var(--brand)}
.{mega}{display:none;position:absolute;left:0;right:0;z-index:25;background:#fff;border-top:1px solid var(--line);
  box-shadow:var(--shadow-lg);padding:1.5rem max(1.25rem,calc((100% - var(--content))/2 + 1.25rem));
  grid-template-columns:repeat(4,1fr) 200px;gap:2rem}
.{menu-top}:hover>.{mega},.{menu-top}:focus-within>.{mega}{display:grid}
.{mega-title}{font-weight:700;margin:0 0 .5rem}
.{mega-list}{list-style:none;margin:0;padding:0;display:grid;gap:.35rem}
.{mega-link}{color:var(--muted);text-decoration:none;font-size:14px}
.{mega-promo}{display:flex;align-items:end;gap:.3rem;padding:1rem;border-radius:var(--radius);background:var(--soft);
  color:var(--brand);font-weight:700;text-decoration:none}
.{notice}{background:var(--soft);font-size:13px;color:var(--ink)}
.{notice} .{shell-row}{display:flex;gap:2rem;justify-content:center;padding:.45rem 1.25rem}
.{notice} span{display:inline-flex;gap:.4rem;align-items:center}
.{crumbs}{padding:.8rem 0;font-size:13px}
.{crumb-list}{display:flex;flex-wrap:wrap;list-style:none;margin:0;padding:0;color:var(--muted)}
.{crumb}+.{crumb}::before{content:"›";margin:0 .45rem;color:var(--line-strong)}
.{crumb} a{color:var(--muted);text-decoration:none}
.{hero}{position:relative;border-radius:var(--radius-lg);overflow:hidden;margin-bottom:1.2rem}
.{slides}{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none}
.{slide}{flex:0 0 100%;scroll-snap-align:start;min-height:220px;background-size:cover;background-position:center;
  display:flex;align-items:center}
.{slide-copy}{padding:2rem 4.5rem;color:#fff;max-width:520px}
.{slide-title}{font-size:2rem;line-height:1.15;margin:0 0 .4rem}
.{slide-text}{margin:0 0 1rem;opacity:.92}
.{hero-prev},.{hero-next}{position:absolute;top:50%;transform:translateY(-50%);opacity:.9}
.{hero-prev}{left:.8rem}.{hero-prev} .{icon}{transform:rotate(180deg)}
.{hero-next}{right:.8rem}
.{dots}{position:absolute;bottom:.7rem;left:0;right:0;display:flex;justify-content:center;gap:.4rem}
.{dot-btn}{width:9px;height:9px;padding:0;border-radius:50%;border:0;background:#fff;opacity:.6;cursor:pointer}
.{dot-btn}:first-child{opacity:1;width:22px;border-radius:5px}
.{layout}{display:block;padding-bottom:2rem}
.{layout}.{has-filters}{display:grid;grid-template-columns:248px minmax(0,1fr);gap:2rem}
.{main}{max-width:none;margin:0;padding:0;min-width:0}
.{heading}{font-size:1.75rem;letter-spacing:-.01em;margin:.2rem 0 .8rem}
.{filters}{font-size:14px}
.{filters-head}{display:flex;justify-content:space-between;align-items:center;margin-bottom:.4rem}
.{filters-title}{display:flex;gap:.4rem;align-items:center;font-size:1rem;margin:0}
.{filters-clear}{font-size:13px;color:var(--muted)}
.{fgroup}{border-top:1px solid var(--line);padding:.7rem 0}
.{fgroup-title}{cursor:pointer;font-weight:700;list-style-position:outside}
.{fgroup-body}{padding-top:.5rem}
.{flist}{list-style:none;margin:0;padding:0;display:grid;gap:.35rem}
.{fcheck}{display:flex;gap:.5rem;align-items:center}
.{fcount}{color:var(--muted);font-size:12px;margin-left:auto}
.{frange}{display:flex;gap:.4rem;align-items:center}
.{frange} label{flex:1;min-width:0}
.{finput}{width:100%;box-sizing:border-box;padding:.35rem .4rem;border:1px solid var(--line-strong);border-radius:6px}
.{frating}{display:flex;gap:.4rem;align-items:center;color:var(--ink);text-decoration:none}
.{swatches}{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:.45rem}
.{swatch}{width:26px;height:26px;border-radius:50%;border:2px solid #fff;box-shadow:0 0 0 1px var(--line-strong);
  cursor:pointer}
.{toolbar}{display:flex;align-items:center;gap:1rem;padding:.4rem 0 1rem;border-bottom:1px solid var(--line);
  margin-bottom:1rem;font-size:14px}
.{results}{margin:0;color:var(--muted)}
.{sorter}{display:flex;gap:.5rem;align-items:center;margin-left:auto}
.{sort-select}{padding:.4rem .6rem;border:1px solid var(--line-strong);border-radius:8px;background:#fff}
.{views}{display:flex;gap:.3rem}
.{is-on}{border-color:var(--brand);color:var(--brand)}
.{btn}{display:inline-flex;align-items:center;justify-content:center;gap:.4rem;padding:.55rem 1rem;
  border-radius:var(--btn-radius);border:1px solid var(--brand);background:var(--brand);color:#fff;font-weight:600;
  font-size:14px;cursor:pointer;text-decoration:none}
.{btn-sm}{padding:.35rem .6rem;font-size:13px}
.{btn-line}{background:#fff;color:var(--brand)}
.{btn-light}{background:#fff;border-color:#fff;color:var(--ink)}
.{btn-ghost}{display:inline-flex;align-items:center;gap:.3rem;padding:.3rem .6rem;border-radius:999px;
  border:1px solid var(--line);background:#fff;font-size:12.5px;cursor:pointer}
.{stars}{position:relative;display:inline-block;line-height:0;vertical-align:middle;color:var(--line-strong)}
.{stars-on}{position:absolute;left:0;top:0;overflow:hidden;white-space:nowrap;color:var(--star)}
.{stars-off},.{stars-on}{display:inline-flex}
.{star}{width:15px;height:15px}
.{stars-sm} .{star}{width:12px;height:12px}
.{rail}{margin:2.2rem 0 0}
.{rail-title}{font-size:1.15rem;margin:0 0 .8rem}
.{rail-track}{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(150px,1fr);gap:1rem;overflow-x:auto;
  padding-bottom:.4rem}
.{tile}{display:flex;flex-direction:column;gap:.3rem;font-size:13px}
.{tile-pic}{display:block;border-radius:var(--radius);overflow:hidden;background:var(--soft)}
.{tile-img}{width:100%;height:auto;aspect-ratio:1}
.{tile-title}{color:var(--ink);text-decoration:none;display:-webkit-box;-webkit-line-clamp:2;
  -webkit-box-orient:vertical;overflow:hidden}
.{tile-price}{font-weight:700}
.{rail-list}{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));
  gap:0 2rem;counter-reset:rail}
.{tile-row}{display:grid;grid-template-columns:2rem 1fr auto;align-items:baseline;gap:.2rem .6rem;padding:.55rem 0;
  border-bottom:1px solid var(--line);counter-increment:rail}
.{tile-row}::before{content:counter(rail);font-weight:800;color:var(--brand);grid-row:span 2}
.{tile-row} .{tile-price}{font-weight:400;color:var(--muted);font-size:12px;grid-column:2}
.{tile-row} .{tile-meta}{grid-column:3;grid-row:1}
.{tile-meta}{display:flex;gap:.3rem;align-items:center;color:var(--muted);font-size:11.5px}
.{icon-sm}{width:13px;height:13px;flex:none}
.{icon-sm}+.{icon-sm},.{tile-meta} .{icon-sm}:not(:first-child){margin-left:.4rem}
.{tile-rating}{display:flex;gap:.3rem;align-items:center;color:var(--muted);font-size:12px}
.{trending}{background:var(--soft);padding:1.8rem 0;margin-top:2rem}
.{trend-row}{display:grid;grid-template-columns:1fr 1fr;gap:2rem}
.{chips}{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:.5rem}
.{chip}{display:inline-flex;gap:.3rem;align-items:center;padding:.35rem .8rem;border-radius:999px;background:#fff;
  border:1px solid var(--line);color:var(--ink);text-decoration:none;font-size:13px}
.{chip-soft}{background:transparent}
.{newsletter}{background:var(--brand);color:#fff}
.{news-row}{display:flex;gap:2rem;align-items:center;justify-content:space-between;padding:1.6rem 1.25rem}
.{news-title}{display:flex;gap:.5rem;align-items:center;font-size:1.25rem;margin:0}
.{newsletter} p{margin:.2rem 0 0;opacity:.85}
.{news-form}{display:flex;gap:.5rem;flex:0 1 420px}
.{news-input}{flex:1;padding:.6rem .9rem;border-radius:var(--btn-radius);border:0;min-width:0}
.{newsletter} .{btn}{background:var(--ink);border-color:var(--ink)}
.{foot}{background:var(--foot-bg);color:var(--foot-ink);font-size:13.5px;padding:2.5rem 0 1rem;max-width:none;
  margin:0;border:0}
.{foot-grid}{display:grid;grid-template-columns:repeat(5,1fr) 1.3fr;gap:1.5rem}
.{foot-title}{font-size:13px;text-transform:uppercase;letter-spacing:.06em;margin:0 0 .7rem}
.{foot-list}{list-style:none;margin:0;padding:0;display:grid;gap:.4rem}
.{foot-link}{color:inherit;text-decoration:none;opacity:.85}
.{app-badges}{display:flex;flex-wrap:wrap;gap:.5rem;margin-bottom:1.2rem}
.{app-badge}{display:inline-flex}
.{social}{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:.6rem}
.{social-link}{display:inline-flex;width:36px;height:36px;border-radius:50%;align-items:center;justify-content:center;
  background:rgba(255,255,255,.1);color:inherit}
.{sitemap}{padding-bottom:1.6rem;margin-bottom:1.6rem;border-bottom:1px solid rgba(127,127,127,.3)}
.{sitemap-grid}{display:grid;grid-template-columns:repeat(auto-fill,minmax(130px,1fr));gap:1.2rem;font-size:12.5px}
.{sitemap-head}{font-size:13px;margin:0 0 .5rem}
.{sitemap-head} a{color:inherit;text-decoration:none}
.{legal}{border-top:1px solid rgba(127,127,127,.3);margin-top:2rem;padding-top:1rem;font-size:12.5px;opacity:.8}
.{legal} p{margin:.25rem 0}
.{cookie}{position:fixed;left:1rem;right:1rem;bottom:1rem;z-index:40;max-width:880px;margin:0 auto;display:flex;
  gap:1rem;align-items:center;padding:.9rem 1.1rem;border-radius:var(--radius);background:#fff;
  box-shadow:var(--shadow-lg);border:1px solid var(--line);font-size:13px}
.{cookie-text}{margin:0;flex:1}
.{cookie-actions}{display:flex;gap:.5rem;align-items:center;flex:none}
.{cookie-more}{font-size:13px}
body.{no-cookie}{padding-bottom:0}
.{chat}{position:fixed;right:1.2rem;bottom:6rem;z-index:41;width:52px;height:52px;border-radius:50%;
  background:var(--accent);color:#fff;display:flex;align-items:center;justify-content:center;
  box-shadow:var(--shadow-lg)}
.{chat} .{icon}{width:24px;height:24px}
.{noscript}{text-align:center;padding:.5rem;background:#fff4d6}
.{submenu}{font-size:14px;border:1px solid var(--line);border-radius:var(--radius);overflow:hidden;
  align-self:start;background:var(--card-bg)}
.{sub-title}{margin:0;padding:1rem;background:var(--brand);color:#fff;font-size:1.05rem}
.{sub-list}{list-style:none;margin:0;padding:.3rem 0}
.{sub-link}{display:block;padding:.55rem 1rem;color:var(--ink);text-decoration:none;border-bottom:1px solid var(--line)}
.{sub-link}[aria-current]{color:var(--brand);font-weight:700}
@media (max-width:900px){
.{layout}.{has-filters}{grid-template-columns:1fr}
.{filters},.{submenu}{display:none}
.{foot-grid}{grid-template-columns:repeat(2,minmax(0,1fr))}
.{foot-col},.{sitemap-grid}>div{min-width:0;overflow-wrap:anywhere}
.{trend-row}{grid-template-columns:1fr}
}
@media (max-width:640px){
.{topbar-links} li:nth-child(n+2),.{topbar-note}{display:none}
.{header-row}{flex-wrap:wrap;gap:.6rem;padding:.5rem 0}
.{menu-toggle}{display:inline-flex}
.{search}{order:3;flex:1 0 100%;max-width:none}
.{hdr-label}{display:none}
.{hdr-actions}{gap:.8rem;padding-right:6px}
.{menu}{display:none}
.{menu}[data-open]{display:block}
.{menu-list}{flex-direction:column}
.{notice} .{shell-row}{gap:.8rem;justify-content:flex-start;overflow-x:auto;white-space:nowrap}
.{slide}{min-height:180px}
.{slide-copy}{padding:1.2rem 3.2rem}
.{slide-title}{font-size:1.35rem}
.{toolbar}{flex-wrap:wrap;gap:.5rem}
.{views}{display:none}
.{news-row}{flex-direction:column;align-items:stretch}
.{news-form}{flex:none}
.{cookie}{flex-direction:column;align-items:stretch;left:.5rem;right:.5rem;bottom:.5rem}
.{heading}{font-size:1.4rem}
}
/* Right to left: the same page, mirrored. */
[dir=rtl] .{skip}{left:auto;right:-999px}
[dir=rtl] .{skip}:focus{right:1rem}
[dir=rtl] .{h3}{left:auto;right:-9999px}
[dir=rtl] .{hdr-actions},[dir=rtl] .{fcount},[dir=rtl] .{sorter}{margin-left:0;margin-right:auto}
[dir=rtl] .{dot}{right:auto;left:-4px}
[dir=rtl] .{hero-prev}{left:auto;right:.8rem}[dir=rtl] .{hero-prev} .{icon}{transform:none}
[dir=rtl] .{hero-next}{right:auto;left:.8rem}[dir=rtl] .{hero-next} .{icon}{transform:rotate(180deg)}
[dir=rtl] .{mega-promo} .{icon}{transform:rotate(180deg)}
[dir=rtl] .{stars-on}{left:auto;right:0}
[dir=rtl] .{icon-sm}+.{icon-sm},[dir=rtl] .{tile-meta} .{icon-sm}:not(:first-child){margin-left:0;margin-right:.4rem}
[dir=rtl] .{chat}{right:auto;left:1.2rem}
[dir=rtl] .{ribbon}{left:auto;right:.6rem}
[dir=rtl] .{wish}{right:auto;left:.5rem}
[dir=rtl] .{act}{text-align:left}
@media (max-width:640px){[dir=rtl] .{hdr-actions}{padding-right:0;padding-left:6px}}
"""
