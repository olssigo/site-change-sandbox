"""Blocks only some skeletons have: a government site's bars and forms, a newspaper's masthead and ticker.

Each block is drawn from the seed, the site and the page, never from the step: the
furniture stays put while the records change. None of it is a record.
"""

from __future__ import annotations

from .. import data as D
from .. import images
from ..html import el, esc, void
from . import frame as F
from .text import FOOTER_NOTE, SKELETON_TEXT


def words(v) -> dict:
    """The words of the site's own blocks (after a language switch, the switched set)."""
    own = SKELETON_TEXT.get(f"{v.site.name}@{v.lang}")
    return own if own is not None else SKELETON_TEXT.get(v.site.name, {})


def tag(v, semantic: str) -> str:
    """The tag a site writes where a landmark tag could go."""
    return F.landmark(v, semantic)


# --- a government site -----------------------------------------------------------------------


def govbar(v) -> str:
    c, w = v.c, words(v)
    detail = "".join(el("dt", None, esc(k)) + el("dd", None, esc(d)) for k, d in w["gov_detail"])
    return el(
        "div",
        c("gov-bar"),
        el(
            "div",
            c("shell-row", "gov-row"),
            el("p", c("gov-text"), esc(w["gov"]))
            + el(
                "details",
                c("gov-how"),
                el("summary", None, esc(w["gov_how"])) + el("dl", c("gov-detail"), detail),
            ),
        ),
    )


def skip_links(v, main_id: str) -> str:
    c, t, w = v.c, v.ft, words(v)
    return el(
        "div",
        c("skip-links"),
        el("a", c("skip"), esc(t["skip"]), href=f"#{main_id}") + el("a", c("skip"), esc(w["skip_menu"]), href="#gnb"),
        id="skipNav",
    )


def agency_header(v) -> str:
    c, t, w = v.c, v.ft, words(v)
    logo = el(
        "h1",
        c("agency-logo"),
        el("a", None, images.logo_svg(v.site.brand, v.site.name, v.look.logo_color), href="/", aria_label=v.site.brand),
    )
    kinds = "".join(el("option", None, esc(k), value=str(i)) for i, k in enumerate((t["all"], *w["search_kinds"][:2])))
    search = el(
        "form",
        c("agency-search"),
        el(
            "fieldset",
            None,
            el("legend", c("sr-only"), esc(t["search"]))
            + el("select", c("agency-kind"), kinds, name="kind", title=t["search"])
            + void("input", c("agency-input"), type="search", name="q", placeholder=t["search_hint"], title=t["search"])
            + el(
                "button",
                c("agency-btn"),
                use_icon(v, "i-search") + el("span", c("sr-only"), esc(t["search"])),
                type="submit",
            ),
        ),
        action="/search",
    )
    util = el(
        "ul",
        c("util"),
        "".join(el("li", None, el("a", None, esc(name), href=href)) for name, href in w["util"]),
    )
    font = el(
        "div",
        c("font-size"),
        el("span", None, esc(w["font"]))
        + el("button", c("font-btn"), "가+", type="button", title=w["font_up"])
        + el("button", c("font-btn"), "가-", type="button", title=w["font_down"]),
    )
    toggle = el(
        "button",
        c("btn-icon", "menu-toggle"),
        use_icon(v, "i-menu") + el("span", c("sr-only"), esc(t["menu"])),
        type="button",
        aria_controls="gnb",
        aria_expanded="false",
    )
    inner = el("div", c("shell-row", "agency-row"), toggle + logo + search + el("div", c("agency-tools"), util + font))
    return el(tag(v, "header"), c("agency"), inner, id="header")


def menu_tree(v) -> list:
    """The site's sections, their pages and the pages under those: (section, [(page, [subpages])])."""
    r = D.rng(v.seed, v.site.name, "menu")
    out = []
    for cat in v.look.categories:
        pages = []
        for w in r.sample(v.look.words, 7):
            subs = [
                f"{w} {k}" for k in r.sample(("안내", "현황", "신청", "자료실", "공고", "FAQ"), r.choice((0, 3, 4)))
            ]
            pages.append((w, subs))
        out.append((cat, pages))
    return out


def tree_list(v, cat: str, pages: list, cls: str) -> str:
    c = v.c
    items = []
    for w, subs in pages:
        href = f"/c/{F.slug(cat)}/{F.slug(w)}"
        deeper = ""
        if subs:
            deeper = el(
                "ul",
                c("depth3"),
                "".join(el("li", None, el("a", None, esc(s), href=f"{href}/{F.slug(s)}")) for s in subs),
            )
        items.append(el("li", None, el("a", None, esc(w), href=href) + deeper))
    return el("ul", c(cls), "".join(items))


def two_row_menu(v) -> str:
    """Main sections across the top, each with its pages (and theirs) in a panel that opens under it."""
    c, t, w = v.c, v.ft, words(v)
    tops = []
    for cat, pages in menu_tree(v):
        subs = tree_list(v, cat, pages, "depth2-list")
        tops.append(
            el(
                "li",
                c("depth1-item"),
                el("a", c("depth1-link"), esc(cat), href=f"/c/{F.slug(cat)}") + el("div", c("depth2"), subs),
            )
        )
    opener = el(
        "button", c("all-open"), use_icon(v, "i-menu") + esc(w["all_open"]), type="button", aria_controls="allMenu"
    )
    return el(
        tag(v, "nav"),
        c("gnb"),
        el("div", c("shell-row", "gnb-row"), el("ul", c("depth1"), "".join(tops)) + opener),
        id="gnb",
        aria_label=t["menu"],
    )


def all_menu(v) -> str:
    """Every section and page in one layer the menu button opens (a government site's sitemap at hand)."""
    c, w = v.c, words(v)
    groups = "".join(
        el("div", c("all-group"), el("h3", c("all-title"), esc(cat)) + tree_list(v, cat, pages, "all-list"))
        for cat, pages in menu_tree(v)
    )
    close = el(
        "button", c("btn-icon"), use_icon(v, "i-close") + el("span", c("sr-only"), esc(w["all_close"])), type="button"
    )
    return el(
        "div",
        c("all-menu"),
        el(
            "div",
            c("shell-row"),
            el("h2", c("all-head"), esc(w["all_menu"])) + el("div", c("all-grid"), groups) + close,
        ),
        id="allMenu",
        hidden="hidden",
        data_layer="",
    )


def banners(v) -> str:
    """Links to related bodies, each a small banner, in a row that scrolls (the band above an agency footer)."""
    c, w = v.c, words(v)
    names = [n for _, ns in w["related"] for n in ns]
    items = "".join(
        el(
            "li",
            None,
            el(
                "a",
                None,
                void(
                    "img", None, src=f"/static/banner/{v.site.name}b{i}_160x48.svg", alt=name, width="160", height="48"
                ),
                href=f"/go/{F.slug(name)}",
            ),
        )
        for i, name in enumerate(names)
    )
    controls = "".join(
        el("button", c("btn-icon"), el("span", c("sr-only"), esc(w[k])) + use_icon(v, icon), type="button")
        for k, icon in (("banner_prev", "i-chevron"), ("banner_stop", "i-minus"), ("banner_next", "i-chevron"))
    )
    return el(
        "div",
        c("banner-zone"),
        el(
            "div",
            c("shell-row", "banner-row"),
            el("h2", c("banner-title"), esc(w["banners"]))
            + el("div", c("banner-ctl"), controls)
            + el("ul", c("banner-list"), items),
        ),
    )


def quick_links(v) -> str:
    c, w = v.c, words(v)
    items = "".join(
        el(
            "li",
            None,
            el(
                "a",
                c("quick-link"),
                el("span", c("quick-ico"), use_icon(v, icon)) + esc(name),
                href=f"/service/{F.slug(name)}",
            ),
        )
        for name, icon in w["quick"]
    )
    return el(
        "div",
        c("shell-row"),
        el("div", c("quick"), el("h2", c("sr-only"), esc(w["quick_title"])) + el("ul", c("quick-list"), items)),
    )


def location(v) -> str:
    """Where the page sits, beside its title (a government page's breadcrumb)."""
    c, w = v.c, words(v)
    items = F.crumb_items(v)
    parts = []
    for i, (name, href) in enumerate(items):
        if i == len(items) - 1:
            parts.append(el("li", None, el("strong", None, esc(name))))
        else:
            parts.append(el("li", None, el("a", None, esc(name), href=href)))
    return el("div", c("location"), el("span", c("sr-only"), esc(w["location"])) + el("ol", None, "".join(parts)))


def board_count(v, total: int) -> str:
    c, w = v.c, words(v)
    last = max(1, total // 10)
    cur = getattr(v, "pager_page", 1) or 1
    return el(
        "div",
        c("board-top"),
        el(
            "p",
            c("board-total"),
            w["total"].format(n=el("strong", None, D.fmt_int(total, v.lang)))
            + " "
            + esc(w["page_of"].format(cur=cur, last=last)),
        ),
    )


def board_search(v) -> str:
    c, w = v.c, words(v)
    kinds = "".join(el("option", None, esc(k), value=str(i)) for i, k in enumerate(w["search_kinds"]))
    return el(
        "div",
        c("board-search"),
        el(
            "form",
            None,
            el(
                "fieldset",
                None,
                el("legend", c("sr-only"), esc(w["search_label"]))
                + el("select", c("board-kind"), kinds, name="searchCnd", title=w["search_label"])
                + void("input", c("board-input"), type="text", name="searchWrd", title=w["search_label"])
                + el("button", c("btn", "btn-sm"), esc(w["search_btn"]), type="submit"),
            ),
            action=v.page.path,
            method="get",
        ),
    )


def survey(v) -> str:
    c, w = v.c, words(v)
    scale = "".join(
        el(
            "li",
            None,
            el("label", None, void("input", None, type="radio", name="satisfy", value=str(5 - i)) + esc(name)),
        )
        for i, name in enumerate(w["survey_scale"])
    )
    form = el(
        "form",
        None,
        el(
            "fieldset",
            None,
            el("legend", c("survey-q"), esc(w["survey"]))
            + el("ul", c("survey-scale"), scale)
            + el(
                "div",
                c("survey-note"),
                el("label", None, esc(w["survey_note"]))
                + void("input", c("board-input"), type="text", name="opinion", title=w["survey_note"])
                + el("button", c("btn", "btn-sm"), esc(w["survey_send"]), type="submit"),
            ),
        ),
        action="/satisfy",
        method="post",
    )
    return el("div", c("survey"), form)


def owner(v) -> str:
    c, w = v.c, words(v)
    rows = [*w["owner"], (w["updated"], D.fmt_date(v.today, v.lang))] if hasattr(v, "today") else list(w["owner"])
    return el(
        "div", c("owner"), el("dl", None, "".join(el("dt", None, esc(k)) + el("dd", None, esc(d)) for k, d in rows))
    )


def agency_footer(v) -> str:
    c, t, w = v.c, v.ft, words(v)
    menu = el(
        "ul",
        c("foot-menu"),
        "".join(el("li", None, el("a", c("foot-link"), esc(name), href=href)) for name, href in w["foot_menu"]),
    )
    related = "".join(
        el(
            "form",
            c("related"),
            el("label", c("sr-only"), esc(title))
            + el(
                "select",
                None,
                el("option", None, esc(title), value="")
                + "".join(el("option", None, esc(name), value=f"/go/{F.slug(name)}") for name in names),
                name="site",
                title=title,
            )
            + el("button", c("btn", "btn-sm"), esc(w["go"]), type="submit"),
            action="/go",
        )
        for title, names in w["related"]
    )
    groups = "".join(
        el(
            "ul",
            c("foot-list"),
            "".join(el("li", None, el("a", c("foot-link"), esc(x), href=f"/info/{F.slug(x)}")) for x in links),
        )
        for _, links in t["foot_groups"]
    )
    mark = el(
        "span",
        c("mark"),
        '<svg viewBox="0 0 64 64" width="56" height="56" aria-hidden="true"><circle cx="32" cy="32" r="29" '
        'fill="none" stroke="currentColor" stroke-width="3"/><path d="M18 33l9 9 19-20" fill="none" '
        'stroke="currentColor" stroke-width="4"/></svg>' + el("span", c("sr-only"), esc(w["mark"])),
        title=w["mark"],
    )
    info = el(
        "div",
        c("foot-info"),
        el("address", None, esc(t["company"].format(brand=v.site.brand)))
        + el("p", c("copyright"), esc(t["rights"].format(brand=v.site.brand)))
        + el("p", c("lab-note"), FOOTER_NOTE + " · " + esc(v.site.tagline)),
    )
    return el(
        tag(v, "footer"),
        c("agency-foot"),
        el("div", c("foot-top"), el("div", c("shell-row"), menu))
        + el("div", c("shell-row", "foot-related"), related)
        + el("div", c("shell-row", "foot-sitemap"), groups)
        + el("div", c("shell-row", "foot-bottom"), info + mark),
        id="footer",
    )


# --- a newspaper -------------------------------------------------------------------------------


def dateline(v) -> str:
    c, t, w = v.c, v.ft, words(v)
    date = D.fmt_date(v.today, v.lang) if hasattr(v, "today") else ""
    hijri = D.fmt_hijri(v.today) if hasattr(v, "today") and v.lang == "ar" else ""
    left = el("p", c("dl-date"), esc(date) + (el("span", c("hijri"), esc(hijri)) if hijri else "")) + el(
        "span", c("dl-weather"), esc(w["weather"])
    )
    links = "".join(
        el("li", None, el("a", c("topbar-link"), esc(name), href=href))
        for name, href in ((w["epaper"], "/epaper"), (t["sign_in"], "/login"), (t["register"], "/join"))
    )
    return el(
        "div",
        c("dateline"),
        el("div", c("shell-row", "dl-row"), el("div", c("dl-left"), left) + el("ul", c("topbar-links"), links)),
    )


def masthead(v) -> str:
    c, t, w = v.c, v.ft, words(v)
    tools = el(
        "div",
        c("mast-tools"),
        el(
            "button",
            c("btn-icon", "menu-toggle"),
            F.use(c, "i-menu") + el("span", c("sr-only"), esc(t["menu"])),
            type="button",
            aria_controls="drawer",
            aria_expanded="false",
        )
        + el("a", c("btn-icon"), F.use(c, "i-search") + el("span", c("sr-only"), esc(t["search"])), href="/search"),
    )
    plate = el(
        "a",
        c("nameplate"),
        images.logo_svg(v.site.brand, v.site.name, v.look.logo_color),
        href="/",
        aria_label=v.site.brand,
    )
    acts = el(
        "div",
        c("mast-acts"),
        el("a", c("btn"), esc(w["subscribe_cta"]), href="/subscribe")
        + el("a", c("btn", "btn-line"), esc(t["sign_in"]), href="/login"),
    )
    search = el(
        "form",
        c("mast-search"),
        el("label", c("sr-only"), esc(t["search"]), for_="q")
        + void("input", c("search-input"), type="search", id="q", name="q", placeholder=t["search_hint"]),
        action="/search",
        role="search",
    )
    return el(
        "header",
        c("masthead"),
        el("div", c("shell-row", "mast-row"), tools + plate + acts)
        + el("div", c("shell-row", "mast-sub"), el("p", c("edition"), esc(w["edition"])) + search),
    )


def sections_menu(v) -> str:
    """The sections in one row under the masthead (what each holds is in the drawer)."""
    c, t = v.c, v.ft
    items = "".join(
        el("li", c("sec-item"), el("a", c("sec-link"), esc(cat), href=f"/c/{F.slug(cat)}")) for cat in v.look.categories
    )
    return el("nav", c("sections"), el("div", c("shell-row"), el("ul", c("sec-list"), items)), aria_label=t["menu"])


def drawer(v) -> str:
    """Every section and its pages in a panel the menu button slides open (it waits at the end of the page)."""
    c, t, w = v.c, v.ft, words(v)
    r = D.rng(v.seed, v.site.name, "drawer")
    groups = "".join(
        el(
            "li",
            c("drawer-group"),
            el("a", c("drawer-title"), esc(cat), href=f"/c/{F.slug(cat)}")
            + el(
                "ul",
                c("drawer-list"),
                "".join(
                    el("li", None, el("a", None, esc(x), href=f"/c/{F.slug(cat)}/{F.slug(x)}"))
                    for x in r.sample(v.look.words, 16)
                ),
            ),
        )
        for cat in v.look.categories
    )
    search = el(
        "form",
        c("drawer-search"),
        void("input", c("search-input"), type="search", name="q", placeholder=t["search_hint"], aria_label=t["search"]),
        action="/search",
    )
    return el(
        "div",
        c("drawer"),
        el("h2", c("drawer-head"), esc(w["drawer"]))
        + search
        + el("nav", c("drawer-nav"), el("ul", c("drawer-grid"), groups), id="main-menu", aria_label=t["menu"]),
        id="drawer",
        hidden="hidden",
        data_layer="",
    )


def opinion(v) -> str:
    c, w = v.c, words(v)
    items = "".join(
        el(
            "li",
            c("op-item"),
            void("img", c("op-face"), src=f"/static/avatar/{rid}.svg", alt="", width="48", height="48")
            + el("a", c("op-link"), esc(item["title"]), href=href),
        )
        for rid, href, item in F.lookalikes(v, "opinion", 6)
    )
    return el("section", c("opinion"), el("h2", c("rail-title"), esc(w["opinion"])) + el("ul", c("op-list"), items))


def prayer(v) -> str:
    c, w = v.c, words(v)
    rows = "".join(
        el("tr", None, el("th", None, esc(n), scope="row") + el("td", None, esc(time))) for n, time in w["prayers"]
    )
    return el(
        "section",
        c("widget"),
        el("h2", c("rail-title"), esc(w["prayer"])) + el("table", c("w-table"), el("tbody", None, rows)),
    )


def rates(v) -> str:
    c, w = v.c, words(v)
    r = D.rng(v.seed, v.site.name, "rates")
    head = el("tr", None, "".join(el("th", None, esc(x), scope="col") for x in w["rate_cols"]))
    rows = ""
    for name in w["currencies"]:
        buy = r.randint(100, 9000) / 100
        rows += el(
            "tr",
            None,
            el("th", None, esc(name), scope="row") + el("td", None, f"{buy:.2f}") + el("td", None, f"{buy * 1.02:.2f}"),
        )
    return el(
        "section",
        c("widget"),
        el("h2", c("rail-title"), esc(w["rates"]))
        + el("table", c("w-table"), el("thead", None, head) + el("tbody", None, rows)),
    )


def ticker(v) -> str:
    c, w = v.c, words(v)
    items = "".join(
        el("li", None, el("a", None, esc(item["title"]), href=href)) for _, href, item in F.lookalikes(v, "ticker", 6)
    )
    return el(
        "div",
        c("ticker"),
        el(
            "div",
            c("shell-row", "ticker-row"),
            el("strong", c("ticker-label"), esc(w["breaking"])) + el("ul", c("ticker-list"), items),
        ),
        role="region",
        aria_label=w["breaking"],
    )


def lead(v) -> str:
    """The day's main story across the top: a story, not one of the page's records."""
    c = v.c
    (rid, href, item), *rest = F.lookalikes(v, "lead", 3)
    src = images.photo_url("sized", D.token(v.seed, "photo", rid, length=8), 960, 540)
    main = el(
        "article",
        c("lead-main"),
        el(
            "a",
            c("lead-pic"),
            void("img", None, src=src, alt=item["title"], width="960", height="540"),
            href=href,
            tabindex="-1",
        )
        + el("h2", c("lead-title"), el("a", None, esc(item["title"]), href=href)),
    )
    side = "".join(
        el("article", c("lead-side"), el("h3", c("lead-small"), el("a", None, esc(it["title"]), href=h)))
        for _, h, it in rest
    )
    return el("div", c("shell-row"), el("section", c("lead"), main + el("div", c("lead-more"), side)))


def tabs(v) -> str:
    c, w = v.c, words(v)
    links = "".join(
        el(
            "li",
            None,
            el(
                "a",
                c("tab", "is-on" if i == 0 else None),
                esc(name),
                href=f"{v.page.path}?tab={i}",
                aria_current="page" if i == 0 else None,
            ),
        )
        for i, name in enumerate(w["tabs"])
    )
    return el("nav", c("tabs"), el("ul", c("tab-list"), links), aria_label=w["tabs"][0])


def most_read(v) -> str:
    c, w = v.c, words(v)
    items = "".join(
        el(
            "li",
            c("mr-item"),
            el("span", c("mr-num"), D.fmt_int(i + 1, v.lang))
            + el("a", c("mr-link"), esc(item["title"]), href=href)
            + el("span", c("mr-reads"), f"{D.fmt_int(int(rid[:4], 16) % 9000 + 100, v.lang)} {esc(w['reads'])}"),
        )
        for i, (rid, href, item) in enumerate(F.lookalikes(v, "most-read", 10))
    )
    return el("section", c("most-read"), el("h2", c("rail-title"), esc(w["most_read"])) + el("ol", c("mr-list"), items))


def ad_slot(v) -> str:
    c, w = v.c, words(v)
    key = f"{v.site.name}ad"
    return el(
        "div",
        c("ad-slot"),
        el("span", c("ad-label"), esc(w["ad"]))
        + el(
            "a",
            c("ad-link"),
            void("img", None, src=f"/static/banner/{key}_300x250.svg", alt="", width="300", height="250"),
            href="/ads/house",
            rel="sponsored",
        ),
    )


def rails_band(v, listing: bool) -> str:
    """The look-alike lists in a band of their own just above the footer."""
    c, w = v.c, words(v)
    return el(
        "section",
        c("more-band"),
        el(
            "div",
            c("shell-row"),
            el("h2", c("band-title"), esc(w["more"])) + el("div", c("band-rails"), F.rails(v, listing)),
        ),
    )


def use_icon(v, icon: str) -> str:
    return F.use(v.c, icon)


BLOCK_CSS = """
.{gov-bar}{background:#f4f6f9;border-bottom:1px solid var(--line);font-size:13px}
.{gov-row}{display:flex;flex-wrap:wrap;gap:.3rem 1.25rem;align-items:center;padding:.35rem 1.25rem}
.{gov-text}{margin:0}
.{gov-how} summary{cursor:pointer;color:var(--link)}
.{gov-detail}{margin:.4rem 0;display:grid;grid-template-columns:auto 1fr;gap:.2rem .8rem}
.{gov-detail} dd{margin:0}
.{skip-links} a{position:absolute;left:-9999px}
.{skip-links} a:focus{left:1rem;top:1rem;z-index:50;background:#fff;padding:.5rem}
.{agency}{background:var(--head-bg);border-bottom:1px solid var(--line)}
.{agency-row}{display:flex;flex-wrap:wrap;align-items:center;gap:1rem;padding:1rem 1.25rem}
.{agency-logo}{margin:0;font-size:0}
.{agency-logo} svg{height:40px;width:auto}
.{agency-search} fieldset{border:2px solid var(--brand);display:flex;margin:0;padding:0;min-width:0}
.{agency-search}{flex:1 1 260px;max-width:460px}
.{agency-kind}{border:0;border-right:1px solid var(--line);background:#fff;padding:0 .4rem}
.{agency-input}{flex:1;min-width:0;border:0;padding:.55rem .6rem;font:inherit}
.{agency-btn}{border:0;background:var(--brand);color:#fff;padding:0 .8rem}
.{agency-tools}{display:flex;flex-wrap:wrap;align-items:center;gap:.6rem 1rem;margin-left:auto;font-size:13px}
.{util}{display:flex;flex-wrap:wrap;gap:.2rem .8rem;list-style:none;margin:0;padding:0}
.{util} a{color:var(--muted)}
.{font-size}{display:flex;align-items:center;gap:.3rem}
.{font-btn}{border:1px solid var(--line);background:#fff;padding:.1rem .35rem;font:inherit}
.{gnb}{background:var(--menu-bg);color:var(--menu-ink)}
.{depth1}{display:flex;flex-wrap:wrap;list-style:none;margin:0;padding:0}
.{depth1-item}{position:relative;flex:1 1 auto}
.{depth1-link}{display:block;padding:.85rem 1rem;color:inherit;font-weight:700;text-align:center}
.{depth2}{display:none;position:absolute;left:0;right:0;top:100%;background:#fff;border:1px solid var(--line);
  z-index:20;min-width:180px}
.{depth1-item}:hover .{depth2},.{depth1-item}:focus-within .{depth2}{display:block}
.{depth2-list}{list-style:none;margin:0;padding:.5rem .8rem}
.{depth2-list} a{display:block;padding:.25rem 0;color:var(--ink)}
.{quick}{margin:1.25rem 0;border:1px solid var(--line);background:var(--soft)}
.{quick-list}{display:grid;grid-template-columns:repeat(8,minmax(0,1fr));list-style:none;margin:0;padding:.75rem}
.{quick-link}{display:flex;flex-direction:column;align-items:center;gap:.35rem;font-size:13px;color:var(--ink);
  text-align:center}
.{quick-ico}{display:grid;place-items:center;width:44px;height:44px;border-radius:50%;background:#fff;
  border:1px solid var(--line)}
.{location}{font-size:13px;color:var(--muted);margin:-.5rem 0 1rem}
.{location} ol{display:flex;flex-wrap:wrap;gap:.4rem;list-style:none;margin:0;padding:0}
.{location} li+li::before{content:">";margin-right:.4rem}
.{board-top}{display:flex;justify-content:space-between;border-top:2px solid var(--ink);padding:.6rem 0;font-size:14px}
.{board-total}{margin:0}
.{board-search}{background:var(--soft);border:1px solid var(--line);padding:1rem;margin:1.25rem 0;text-align:center}
.{board-search} fieldset{border:0;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:.4rem;justify-content:center}
.{board-kind},.{board-input}{border:1px solid var(--line-strong);padding:.4rem .5rem;font:inherit;min-width:0}
.{board-input}{flex:0 1 260px}
.{survey}{border:1px solid var(--line);padding:1rem;margin-top:2rem;font-size:14px}
.{survey} fieldset{border:0;margin:0;padding:0}
.{survey-q}{font-weight:700;margin-bottom:.5rem}
.{survey-scale}{display:flex;flex-wrap:wrap;gap:.3rem 1rem;list-style:none;margin:0 0 .6rem;padding:0}
.{survey-note}{display:flex;flex-wrap:wrap;gap:.4rem;align-items:center}
.{owner}{margin-top:.6rem;font-size:13px;color:var(--muted)}
.{owner} dl{display:flex;flex-wrap:wrap;gap:.2rem .5rem;margin:0}
.{owner} dd{margin:0 1rem 0 0}
.{agency-foot}{background:var(--foot-bg);color:var(--foot-ink);font-size:13px;margin-top:2rem}
.{agency-foot} a{color:inherit}
.{foot-top}{border-bottom:1px solid rgba(255,255,255,.15)}
.{foot-menu}{display:flex;flex-wrap:wrap;gap:.3rem 1.2rem;list-style:none;margin:0;padding:.8rem 0}
.{foot-menu} li:first-child a{color:#ffd43b;font-weight:700}
.{foot-related}{display:flex;flex-wrap:wrap;gap:.5rem;padding-top:1rem;padding-bottom:1rem}
.{related}{display:flex;gap:.3rem}
.{related} select{max-width:180px}
.{foot-sitemap}{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:1rem}
.{foot-bottom}{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:1rem;
  padding-top:1rem;padding-bottom:1.5rem}
.{foot-info} address{font-style:normal}
.{dateline}{background:var(--top-bg);color:var(--top-ink);font-size:13px}
.{dl-row}{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:.4rem 1rem;min-height:34px}
.{dl-left}{display:flex;flex-wrap:wrap;gap:.3rem 1rem;align-items:center}
.{dl-date}{margin:0}
.{dl-date} .{hijri}{margin-inline-start:.5rem;opacity:.8}
.{masthead}{background:var(--head-bg);border-bottom:3px double var(--ink)}
.{mast-row}{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:1rem;padding-top:1rem}
.{mast-acts}{display:flex;gap:.5rem;justify-content:flex-end;flex-wrap:wrap}
.{nameplate}{justify-self:center}
.{nameplate} svg{height:56px;width:auto;max-width:100%}
.{mast-sub}{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:.5rem;padding-bottom:.6rem}
.{edition}{margin:0;color:var(--muted);font-size:13px}
.{mast-search} input{border:1px solid var(--line);padding:.35rem .6rem;font:inherit;max-width:100%}
.{sections}{border-bottom:1px solid var(--line);background:var(--menu-bg)}
.{sec-list}{display:flex;flex-wrap:wrap;justify-content:center;list-style:none;margin:0;padding:0}
.{sec-item}{position:relative}
.{sec-link}{display:block;padding:.6rem .9rem;color:var(--menu-ink);font-weight:700}
.{sec-sub}{display:none;position:absolute;top:100%;inset-inline-start:0;background:#fff;border:1px solid var(--line);
  list-style:none;margin:0;padding:.4rem .8rem;z-index:20;min-width:160px}
.{sec-item}:hover .{sec-sub},.{sec-item}:focus-within .{sec-sub}{display:block}
.{ticker}{background:var(--soft);border-bottom:1px solid var(--line);font-size:14px}
.{ticker-row}{display:flex;align-items:center;gap:1rem;overflow:hidden;padding:.45rem 1.25rem}
.{ticker-label}{background:var(--accent);color:#fff;padding:.1rem .5rem;flex:none}
.{ticker-list}{display:flex;gap:2rem;list-style:none;margin:0;padding:0;white-space:nowrap;overflow:hidden}
.{lead}{display:grid;grid-template-columns:2fr 1fr;gap:1.5rem;margin:1.25rem 0}
.{lead-pic} img{width:100%;height:auto;display:block}
.{lead-title}{font-size:1.6rem;margin:.6rem 0 0}
.{lead-more}{display:flex;flex-direction:column;gap:1rem}
.{lead-side}{border-bottom:1px solid var(--line);padding-bottom:.8rem}
.{lead-small}{margin:0;font-size:1.05rem}
.{tabs}{margin:0 0 1rem;border-bottom:1px solid var(--line)}
.{tab-list}{display:flex;flex-wrap:wrap;gap:.2rem;list-style:none;margin:0;padding:0}
.{tab}{display:block;padding:.5rem .9rem;color:var(--muted)}
.{tab}.{is-on}{color:var(--ink);border-bottom:2px solid var(--brand);font-weight:700}
.{most-read}{border-top:3px solid var(--ink);margin-bottom:1.5rem}
.{mr-list}{list-style:none;margin:0;padding:0}
.{mr-item}{display:grid;grid-template-columns:2rem 1fr;gap:.2rem .5rem;padding:.6rem 0;
  border-bottom:1px solid var(--line)}
.{mr-num}{font-size:1.4rem;font-weight:700;color:var(--muted);grid-row:span 2}
.{mr-reads}{font-size:12px;color:var(--muted)}
.{ad-slot}{text-align:center;margin-bottom:1.5rem}
.{ad-label}{display:block;font-size:11px;color:var(--muted);margin-bottom:.2rem}
.{ad-link} img{max-width:100%;height:auto}
.{more-band}{background:var(--soft);padding:1.5rem 0;margin-top:1rem}
.{band-title}{font-size:1.2rem;margin:0 0 1rem}
.{layout}.{side-end}{grid-template-columns:minmax(0,1fr) 300px}
.{gnb-row}{display:flex;align-items:stretch}
.{gnb-row} .{depth1}{flex:1}
.{all-open}{border:0;background:rgba(0,0,0,.15);color:inherit;padding:0 1rem;display:flex;align-items:center;gap:.3rem}
.{depth3}{list-style:none;margin:0 0 .3rem;padding:0 0 0 .8rem;font-size:13px}
.{all-menu}{background:#fff;border-bottom:2px solid var(--brand)}
.{all-grid}{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:1rem}
.{all-list}{list-style:none;margin:0;padding:0;font-size:14px}
.{banner-zone}{border-top:1px solid var(--line);background:#fff;margin-top:2rem}
.{banner-row}{display:flex;flex-wrap:wrap;align-items:center;gap:.6rem 1rem;padding-top:.8rem;padding-bottom:.8rem}
.{banner-title}{font-size:14px;margin:0}
.{banner-ctl}{display:flex;gap:.2rem}
.{banner-list}{display:flex;gap:.6rem;list-style:none;margin:0;padding:0;overflow:hidden;flex:1 1 100%;min-width:0}
.{banner-list} img{display:block;border:1px solid var(--line)}
.{drawer}{position:fixed;inset:0 auto 0 0;width:min(360px,90vw);background:#fff;overflow:auto;z-index:60;padding:1rem;
  box-shadow:var(--shadow-lg)}
.{drawer-grid}{display:grid;gap:1rem;list-style:none;margin:0;padding:0}
.{drawer-title}{display:block;font-weight:700;color:var(--ink);margin-bottom:.3rem}
.{drawer-list}{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:.3rem .8rem;font-size:14px}
.{opinion}{margin-bottom:1.5rem}
.{op-list}{list-style:none;margin:0;padding:0}
.{op-item}{display:flex;gap:.6rem;align-items:center;padding:.5rem 0;border-bottom:1px solid var(--line)}
.{op-face}{border-radius:50%;flex:none}
.{widget}{margin-bottom:1.5rem;font-size:14px}
.{w-table}{width:100%;border-collapse:collapse}
.{w-table} th,.{w-table} td{padding:.3rem .4rem;border-bottom:1px solid var(--line);text-align:start}
.{cookie}.{cookie-top}{top:0;bottom:auto}
ul.{card-body},ul.{item-meta},ul.{card-foot},ul.{item-lone}{list-style:none;margin:0;padding:0}
dl.{card-body},dl.{item-meta},dl.{card-foot},dl.{item-lone}{margin:0}
.{fld} dt{color:var(--muted);font-size:12px}
.{fld} dt::after{content:":"}
.{fld} dd{margin:0}
.{item}:has(> .{item-top}){display:block}
.{item-top}{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:.4rem 1rem;
  padding:.5rem .8rem;background:var(--soft);border-bottom:1px solid var(--line)}
.{item-top} .{rating-row}{padding:0}
.{item-body}{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:1rem;align-items:start;padding:.8rem}
.{item-body} .{actions}{padding:0}
table.{fld-cells}{display:grid;border-collapse:collapse;font-size:13px}
table.{fld-cells}>tbody{display:contents}
table.{fld-cells} tr{display:grid;grid-template-columns:7em minmax(0,1fr);border-bottom:1px solid var(--line)}
table.{fld-cells} th{text-align:left;font-weight:400;color:var(--muted);background:var(--soft);padding:.25rem .5rem}
table.{fld-cells} td{padding:.25rem .5rem}
figure.{tbl-wrap}{margin:0}
figure.{tbl-wrap} figcaption{font-size:13px;color:var(--muted);text-align:center;margin-top:.4rem}
.{fld}{margin:0;display:flex;gap:.35rem;align-items:center}
.{fld} .{icon}{width:15px;height:15px;color:var(--muted)}
.{item-title}{margin:0;font-size:inherit}
.{rcards}{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:1rem}
.{rcard-pic} img{width:100%;height:auto;aspect-ratio:4/3;object-fit:cover;border-radius:var(--radius)}
.{rcard-title}{font-size:15px;margin:.4rem 0 .2rem}
.{rcard-title} a{color:var(--ink);text-decoration:none}
.{rcard-meta}{margin:0;font-size:13px;color:var(--muted)}
.{rail-when}{display:block;font-size:12px;color:var(--muted);margin:.35rem 0 .1rem}
.{rlinks}{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));
  gap:.5rem 1.5rem}
.{rlinks} li{display:grid;border-bottom:1px solid var(--line);padding:.4rem 0}
.{rlinks} small{color:var(--muted)}
.{rstrip}{list-style:none;margin:0;padding:0 0 .4rem;display:flex;gap:.8rem;overflow-x:auto}
.{rstrip} li{flex:0 0 140px}
.{rs-link}{display:grid;gap:.2rem;color:var(--ink);text-decoration:none;font-size:13px}
.{rs-link} img{width:140px;height:140px;object-fit:cover;border-radius:var(--radius)}
.{rs-price}{color:var(--accent);font-weight:700}
ul.{grid},ol.{grid}{list-style:none;padding-inline-start:0}
.{item}:has(> .{item-main}:first-child){grid-template-columns:minmax(0,1fr) auto auto}
.{old-frame}{width:100%;border-collapse:collapse}
.{old-frame}>tbody>tr>td{vertical-align:top;padding:0}
.{old-side}{width:220px;padding:1rem!important}
.{old-main}{padding:1rem 1.25rem!important}
@media (max-width:900px){
.{layout}.{side-end}{grid-template-columns:1fr}
.{layout}:not(.{side-end})>.{side}{display:none}
.{gnb}{display:none}
.{gnb}[data-open]{display:block}
.{gnb-row}{flex-direction:column}
.{depth1}{flex-direction:column}
.{depth1-link}{text-align:start}
.{lead}{grid-template-columns:1fr}
.{quick-list}{grid-template-columns:repeat(4,minmax(0,1fr))}
.{old-side}{display:none}
}
@media (max-width:640px){
.{item-body}{grid-template-columns:auto minmax(0,1fr)}
.{item-body} .{actions}{grid-column:1/-1}
.{item}:has(> .{item-main}:first-child){grid-template-columns:minmax(0,1fr) auto}
.{mast-row}{grid-template-columns:auto 1fr;}
.{mast-acts}{display:none}
.{nameplate}{justify-self:end}
.{agency-tools}{display:none}
.{depth1-link}{padding:.6rem .5rem;font-size:14px}
.{old-frame},.{old-frame}>tbody,.{old-frame}>tbody>tr,.{old-frame}>tbody>tr>td{display:block;width:auto}
}
"""
