"""Drawing pages: pure functions from (seed, page, step, variant, traits) to HTML.

A page is chrome (header, navigation, footer) around a *region*: the records
area. The region has a layout (table, cards, list, grouped, detail, thread,
calendar) and is delivered inline, late, by a script, inside an iframe or a
shadow root, or behind a different server-sent version, as the traits say.
"""

from __future__ import annotations

import dataclasses
import datetime as dt
import json
import unicodedata
import urllib.parse
from typing import Optional

from .. import data as D
from .. import images
from ..html import RIGHT_TO_LEFT, Classes, attrs, el, esc, html_open, void
from ..styles import Style, make_style
from . import blocks as B
from . import frame as F
from . import kits
from . import layers as L
from .skeleton import RecordForm
from .model import Field, Page, Site
from .records import PAGER_PAGES, Pools, Record, listed, pools
from .text import FOOTER_NOTE, HEADINGS, TITLE_MARK, UI, WEEKDAYS  # noqa: F401 (UI is used by the engine)
from .traits import Traits

#: Items like the records shown when a list is empty: a grid of four rows of four, as real sites suggest.
EMPTY_MORE = 16
#: Searches near the one that found nothing.
EMPTY_RELATED = 20

BASE_CSS = """
*{box-sizing:border-box}
body{margin:0;font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;color:#1d1d1f;background:#fafaf7}
a{color:#1a4fb8}
.{top}{display:flex;gap:1.5rem;align-items:center;padding:.8rem 1.5rem;background:#fff;border-bottom:1px solid #e3e1da}
.{brand}{font-weight:700;text-decoration:none;color:#1d1d1f}
.{nav}{display:flex;gap:1rem;flex-wrap:wrap;font-size:14px}
.{main}{max-width:1080px;margin:0 auto;padding:1.5rem}
.{heading}{font-size:1.6rem;margin:.2rem 0 1rem}
.{sub}{font-size:1.1rem;margin:.2rem 0 .6rem}
.{foot}{max-width:1080px;margin:2rem auto;padding:1rem 1.5rem;color:#6b6a65;font-size:13px;border-top:1px solid #e3e1da}
.{grid}{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:1rem}
.{card}{background:#fff;border:1px solid #e3e1da;border-radius:8px;padding:.9rem}
.{card-link}{text-decoration:none}
.{card-title}{font-size:1rem;margin:0 0 .4rem}
.{card-body}{display:flex;flex-direction:column;gap:.2rem;font-size:14px}
.{card-foot}{margin-top:.5rem;padding-top:.5rem;border-top:1px dashed #e3e1da}
.{list}{list-style:none;margin:0;padding:0}
.{item}{padding:.7rem 0;border-bottom:1px solid #ecebe6}
.{item-link}{font-weight:600}
.{item-head}{display:flex;gap:.8rem;align-items:baseline}
.{item-meta}{display:flex;gap:.9rem;flex-wrap:wrap;font-size:13px;color:#55544f}
.{lbl}{color:#86847d;margin-right:.25rem}
.{tbl}{width:100%;border-collapse:collapse;background:#fff}
.{tbl} th,.{tbl} td{padding:.5rem .6rem;border-bottom:1px solid #ecebe6;text-align:left;font-size:14px}
.{tbl} th{background:#f2f1ec}
div.{tbl}{display:grid}
.{tr}{display:grid;grid-auto-flow:column;grid-auto-columns:1fr;border-bottom:1px solid #ecebe6}
.{th}{background:#f2f1ec;font-weight:600;padding:.5rem .6rem}
.{td}{padding:.5rem .6rem;font-size:14px}
.{group}{margin-bottom:1.2rem}
.{group-head}{font-size:1rem;margin:.4rem 0;color:#55544f}
.{detail}{background:#fff;border:1px solid #e3e1da;border-radius:8px;padding:1.2rem}
.{detail-title}{font-size:1.4rem;margin:0 0 .6rem}
.{price-box}{display:flex;gap:1rem;font-size:1.1rem;margin-bottom:.8rem}
.{buy-box}{margin-top:1rem;padding:.8rem;background:#f2f1ec;border-radius:6px}
.{specs}{display:grid;grid-template-columns:max-content 1fr;gap:.3rem 1rem;margin:0}
.{spec}{display:contents}
.{specs} dt{color:#86847d}
.{specs} dd{margin:0}
.{comments},.{replies}{list-style:none;margin:0;padding:0}
.{replies}{margin-left:1.5rem;border-left:2px solid #ecebe6;padding-left:.8rem}
.{post}{padding:.6rem 0}
.{post-head}{display:flex;gap:.6rem;font-size:13px;color:#55544f}
.{post-body}{margin:.2rem 0}
.{post-foot}{font-size:12px;color:#86847d}
.{cal}{width:100%;border-collapse:collapse;table-layout:fixed;background:#fff}
.{cal} td,.{cal} th{border:1px solid #ecebe6;vertical-align:top;padding:.3rem;font-size:12px;height:5.5rem}
.{daynum}{display:block;color:#86847d}
.{ev-item}+.{ev-item}{margin-top:.3rem}
.{ev}{display:block;font-weight:600}
.{cols}{display:grid;grid-template-columns:2fr 1fr;gap:2rem}
.{secondary}{font-size:14px}
.{pager}{display:flex;gap:.6rem;margin-top:1rem}
.{promo}{list-style:none;background:#fff6dc;border:1px solid #f0dc9c;border-radius:8px;padding:.7rem;margin:.6rem 0}
.{empty}{color:#86847d;padding:2rem 0}
.{sk}{height:2.4rem;margin:.5rem 0;border-radius:6px;background:#ecebe6}
.{map}{position:relative;height:180px;border-radius:8px;margin-bottom:1rem;background:linear-gradient(135deg,#dfeadf,#e9e4d6)}
.{pin}{position:absolute;width:12px;height:12px;border-radius:50%;background:#c2452d}
.{badge}{font-style:normal;font-size:11px;background:#e7efe0;border-radius:4px;padding:0 .3rem;margin-right:.3rem}
.{thumb}{height:60px;border-radius:6px;background:#ecebe6;margin-bottom:.4rem}
.{embed}{width:100%;height:900px;border:0}
.{sentinel}{position:relative;height:150vh}
.{sentinel-end}{position:absolute;bottom:0;left:0;width:1px;height:1px}
.{dir}{columns:6;font-size:11px;list-style:none;padding:0}
.{ob}{display:inline-flex}
.{dc}{position:relative;display:inline-block}
.{h1}{display:none}
.{h2}{font-size:0}
.{h3}{position:absolute;left:-9999px}
.{h4}{position:absolute;left:0;top:0;color:transparent}
.{cv}::before{content:attr(data-v)}
.{gl}{display:inline-flex;align-items:baseline;gap:1px}
.{gl} svg{width:.62em;height:1em;vertical-align:-.12em}
.{shuffled}{display:grid;grid-auto-flow:column;justify-content:start;gap:.9rem}
.{card-body}.{shuffled}{grid-auto-flow:row;gap:.2rem}
.{shuffled} > tbody{display:contents}
table.{shuffled}{grid-auto-flow:row;gap:0}
"""


_CSS_CACHE: dict = {}
# A transparent pixel: what a lazily filled image shows until its script sets the real address.
PIXEL = "data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7"

# Decoration on records: photos, badges, stars, buttons.
DECOR_CSS = """
.{grid}{grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:1.1rem}
.{card}{position:relative;display:flex;flex-direction:column;padding:0;overflow:hidden;border-radius:var(--radius);
  border:1px solid var(--line);background:var(--card-bg);box-shadow:var(--shadow)}
.{card-link}{color:var(--ink)}
.{card-title}{font-size:14.5px;font-weight:600;line-height:1.35;margin:.2rem 0 .3rem;padding:0 .8rem}
.{card-body}{padding:0 .8rem;gap:.15rem;font-size:13.5px}
.{card-foot}{margin:.4rem .8rem 0}
.{media}{position:relative;background:var(--soft)}
.{photo-link}{display:block}
.{pic},.{photo}{display:block;width:100%;height:auto;aspect-ratio:1}
.{ribbon}{position:absolute;left:.6rem;top:.6rem;padding:.15rem .45rem;border-radius:4px;background:var(--accent);
  color:#fff;font-size:12px;font-weight:700}
.{ribbon}:empty{display:none}
.{wish}{position:absolute;right:.5rem;top:.5rem;width:34px;height:34px}
.{actions} .{wish}{position:static;width:38px;height:38px}
.{rating-row}{display:flex;gap:.35rem;align-items:center;padding:.15rem .8rem;font-size:12.5px;color:var(--muted)}
.{actions}{display:flex;gap:.5rem;padding:.6rem .8rem .8rem;margin-top:auto}
.{btn-cart}{flex:1}
.{amt}{font-weight:700;font-variant-numeric:tabular-nums}
.{lbl}{color:var(--muted);font-size:12px}
.{list}{display:grid;gap:.8rem}
.{item}{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:1rem;align-items:start;padding:1rem;
  border:1px solid var(--line);border-radius:var(--radius);background:var(--card-bg)}
.{item-lead}{position:relative;width:96px}
.{item-lead} .{photo}{width:96px;border-radius:calc(var(--radius) - 4px)}
.{item-main}{min-width:0;display:grid;gap:.35rem}
.{item-side}{display:grid;gap:.4rem;justify-items:end}
.{item-side} .{actions}{padding:0}
.{item-side} .{rating-row}{padding:0}
.{secondary} .{item-side}{display:none}
.{avatar}{width:40px;height:40px;border-radius:50%}
.{item-lead}:has(.{avatar}){width:40px}
.{media-bare}{display:flex;align-items:center;gap:.6rem;min-height:56px;padding:.8rem .8rem 0;background:transparent}
.{media-bare} .{ribbon}{position:static}
.{media-bare} .{wish}{top:.6rem}
.{story-head}{grid-column:1/-1}
.{post}{display:grid;grid-template-columns:48px minmax(0,1fr);gap:.8rem;padding:.9rem 1rem;margin:.5rem 0;
  background:var(--card-bg);border:1px solid var(--line);border-radius:var(--radius)}
.{post-main} .{actions}{padding:.4rem 0 0}
.{lead-fig}{grid-column:1/-1;margin:0;max-width:860px}
.{lead-fig} .{photo}{aspect-ratio:16/9;object-fit:cover;border-radius:var(--radius)}
.{story}{grid-column:1/-1;max-width:68ch;font-size:1.05rem;line-height:1.7}
.{item-lead}:has(.{avatar}) .{ribbon}{display:none}
.{tbl-wrap}{position:relative;border:1px solid var(--line);
  border-radius:var(--radius);overflow:auto;background:var(--card-bg)}
.{tbl} th{background:var(--soft)}
.{act}{text-align:right;white-space:nowrap}
.{detail}{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:2rem;padding:0;border:0;
  background:transparent}
.{gallery}{display:grid;gap:.6rem}
.{gallery} .{photo}{border-radius:var(--radius);background:var(--soft)}
.{gthumbs}{display:flex;gap:.5rem;overflow-x:auto}
.{gthumb}{width:72px;height:72px;border-radius:8px;border:2px solid var(--line);background-size:cover;cursor:pointer}
.{gthumb}:first-child{border-color:var(--brand)}
.{summary}{display:grid;gap:.6rem;align-content:start}
.{detail-title}{font-size:1.6rem;line-height:1.25;margin:0}
.{price-box}{font-size:1.25rem}
.{buy-box}{display:grid;gap:.6rem;padding:1rem;border:1px solid var(--line);border-radius:var(--radius);
  background:var(--card-bg)}
.{qty}{display:inline-flex;align-items:center;border:1px solid var(--line-strong);border-radius:var(--btn-radius);
  width:max-content}
.{qty} button{border:0;background:transparent;width:36px;height:36px;cursor:pointer}
.{qty} input{width:44px;text-align:center;border:0}
.{perks}{list-style:none;margin:0;padding:0;display:grid;gap:.35rem;font-size:13px;color:var(--muted)}
.{perks} li{display:flex;gap:.4rem;align-items:center}
.{tabs}{grid-column:1/-1;display:grid;gap:.5rem;margin-top:1rem}
.{tab}{border:1px solid var(--line);border-radius:var(--radius);padding:.8rem 1rem;background:var(--card-bg)}
.{tab} summary{font-weight:700;cursor:pointer}
.{qa}{margin:.6rem 0 0;padding:0;list-style:none;display:grid;gap:.6rem}
.{qa} p{margin:0}
.{pager}{justify-content:center;margin-top:1.5rem}
.{pager} a{padding:.4rem .75rem;border:1px solid var(--line);border-radius:8px;text-decoration:none;color:var(--ink);
  background:#fff}
.{pager} a[aria-current]{background:var(--brand);color:#fff;border-color:var(--brand)}
@media (max-width:640px){
.{grid}{grid-template-columns:repeat(2,minmax(0,1fr));gap:.7rem}
.{item}{grid-template-columns:auto minmax(0,1fr);padding:.8rem}
.{item-side}{grid-column:1/-1;justify-items:start;grid-auto-flow:column;justify-content:space-between}
.{item-lead}{width:72px}.{item-lead} .{photo}{width:72px}
.{detail}{grid-template-columns:minmax(0,1fr)}
.{cols}{display:block}
.{secondary}{margin-top:1.5rem}
.{post}{grid-template-columns:36px minmax(0,1fr);padding:.7rem}
.{actions}{flex-wrap:wrap}
}
"""


# A5 (tags change): each record shape turns into another one.
RETAG = {
    ("div", "div"): ("section", "article"),
    ("ul", "li"): ("div", "div"),
    ("ol", "li"): ("div", "div"),
    ("section", "article"): ("div", "div"),
    ("div", "article"): ("ul", "li"),
}


@dataclasses.dataclass(frozen=True)
class Shown:
    """One record as drawn: its link, title and the text of each field."""

    record: Record
    texts: dict  # field name -> visible text
    sponsored: bool = False


class View:
    """Everything needed to draw one page at one step for one request."""

    def __init__(
        self,
        *,
        site: Site,
        page: Page,
        traits: Traits,
        step: int,
        variant: int,
        seed: str,
        today: dt.date,
        first_batch: int,
        late_ms: int,
        large_target: int,
        pager_page: int = 1,
    ) -> None:
        self.site, self.page, self.t = site, page, traits
        self.step, self.variant, self.seed, self.today = step, variant, seed, today
        self.first_batch, self.late_ms, self.large_target = first_batch, late_ms, large_target
        self.pager_page = pager_page
        self.lang = traits.language or page.lang
        self.ui = UI[self.lang]
        self.c = self._classes()
        from . import LOOKS

        self.look: Optional[F.Look] = LOOKS.get(site.name)
        self.ft = F.text(self.lang, site.name)
        self.pools: Pools = pools(seed, page, site, today, pager_page)
        self.layout = "cards" if traits.redesign and page.layout in ("table", "list") else page.layout
        self.fields = self._fields()
        self.records = [self.shown(r) for r in listed(self.pools, page, traits.new_posts)]
        self.side = [self.shown(r) for r in self.pools.side]

    # --- classes, fields and values -----------------------------------------

    def _classes(self) -> Style:
        t = self.t
        base = make_style(self.site.style, self.site.name)
        if t.per_request_classes:
            return base.deployed(
                f"{self.seed}|{self.page.key}|{self.step}|{self.variant}", per_request=True, prefix="x"
            )
        if t.ab_test and self.variant % 2 == 1:
            return base.deployed(f"ab|{self.seed}|{self.page.key}", prefix="b-")
        if t.deploy_salt is not None:
            return base.deployed(t.deploy_salt)
        return base.with_renames(dict(t.renames))

    @property
    def wrapper(self) -> bool:
        return self.t.wrapper or (self.t.ab_test and self.variant % 2 == 1)

    def _fields(self) -> list:
        fs = [f for f in self.page.fields if f.name != self.t.dropped]
        if self.t.added and self.page.extra is not None:
            fs.append(self.page.extra)
        return fs

    @property
    def field_names(self) -> list:
        return [f.name for f in self.fields]

    @property
    def field_scopes(self) -> dict:
        """Where each field's value is printed: inside every record, or once in a heading above a group of them."""
        grouped = self.layout == "calendar" or (self.layout == "grouped" and not self.t.merged)
        heading = self.page.group_field if grouped else None
        return {name: "heading" if name == heading else "record" for name in self.field_names}

    def text(self, rec: Record, name: str) -> str:
        if name == "title":
            out = rec.raw["title_long"] if self.t.text_style else rec.raw["title"]
        else:
            out = D.display(rec.raw[name], self.page.lang, self.t.text_style)
        return unicodedata.normalize("NFD", out) if self.page.nfd else out

    def shown(self, rec: Record, sponsored: bool = False) -> Shown:
        return Shown(rec, {f.name: self.text(rec, f.name) for f in self.fields}, sponsored)

    def label(self, f: Field) -> str:
        return f.label(self.lang)

    def heading(self, text: str) -> str:
        return HEADINGS.get(self.lang, {}).get(text, text) if self.lang != self.page.lang else text

    def rng(self, *parts: object):
        return D.rng(self.seed, self.page.key, self.step, self.variant, *parts)

    # --- the look: stylesheet, photos and decoration ----------------------------------

    def css(self) -> str:
        """The page's stylesheet: framework rules, the layout rules, and the site's colors."""
        if self.look is None:
            return self.c.css(BASE_CSS)
        return site_css(self.c, self.site, self.look)

    def all_titles(self) -> list:
        """Every title a record of this page can have, stand-ins sent before a script included."""
        p = self.pools
        fake = pools(self.seed, dataclasses.replace(self.page, key=self.page.key + "#fake"), self.site, self.today)
        return [r.raw["title"] for r in p.base + p.new + p.side + fake.base + fake.new]

    @property
    def has_image(self) -> bool:
        return bool(self.page.image)

    def photo_key(self, s: Shown) -> str:
        return D.token(self.seed, "photo", s.record.id, length=8)

    def image_path(self, s: Shown) -> str:
        """The record photo's address as the browser ends up showing it (no size query)."""
        return images.image_path(self.photo_src(s))

    def photo_src(self, s: Shown, width: Optional[int] = None) -> str:
        """The photo's address; after a new image setup (photo_form) the same photo has another form."""
        key = self.photo_key(s)
        size = width or {"picture": 320, "lazy": 160, "plain": 600}.get(self.page.image or "", 800)
        if self.page.image == "picture":
            return images.photo_url("media" if self.t.photo_form else "cdn", key, size)
        if self.page.image == "plain":
            return images.photo_url("cdn", key, size) if self.t.photo_form else images.photo_url("static", key)
        if self.t.photo_form:
            return images.photo_url("cdn", key, size, size)
        return images.photo_url("sized", key, size, size)

    def photo(self, s: Shown) -> str:
        """The record photo, placed the way this page places it."""
        c, alt = self.c, s.texts["title"]
        mode = self.page.image
        late = self.t.late_photos  # no src: a script fills each address in from data-src / data-srcset
        src = {"src": PIXEL, "data_src": self.photo_src(s)} if late else {"src": self.photo_src(s)}
        if mode == "picture":
            big = ", ".join(f"{self.photo_src(s, w)} {x}" for w, x in ((480, "1x"), (960, "2x")))
            small = ", ".join(f"{self.photo_src(s, w)} {x}" for w, x in ((320, "1x"), (640, "2x")))
            sets = ({"data_srcset": small}, {"data_srcset": big}) if late else ({"srcset": small}, {"srcset": big})
            img = void("img", c("photo"), **src, **sets[0], alt=alt, loading="lazy", width="320", height="320")
            return el("picture", c("pic"), void("source", None, media="(min-width: 768px)", **sets[1]) + img)
        if mode == "lazy":
            return void("img", c("photo"), src=PIXEL, data_src=self.photo_src(s), alt=alt, width="160", height="160")
        if mode == "plain":
            return void("img", c("photo"), **src, alt=alt, loading="lazy", width="600", height="600")
        return void("img", c("photo"), **src, alt=alt, width="800", height="800", fetchpriority="high")

    def stars_value(self, s: Shown) -> Optional[float]:
        raw = s.record.raw
        try:
            if "rating" in raw:
                return float(raw["rating"])
            if "stars" in raw:
                return float(str(raw["stars"]).split("/")[0])
        except ValueError:
            return None
        return None

    def rating_row(self, s: Shown) -> str:
        value = self.stars_value(s)
        if value is None:
            return ""
        n = 3 + int(D.token(self.seed, "reviews", s.record.id), 16) % 2400
        count = el("span", self.c("rcount"), esc(self.ft["reviews_count"].format(n=D.fmt_int(n, self.page.lang))))
        label = el("span", self.c("sr-only"), esc(self.ft["stars"]))
        return el("div", self.c("rating-row"), F.stars(self.c, value) + label + count)

    def ribbon(self, s: Shown) -> str:
        """A badge: a discount, sold out, new or best seller (empty on most records)."""
        raw, t = s.record.raw, self.ft
        text = ""
        if raw.get("stock") == 0:
            text = t["sold_out"]
        elif isinstance(raw.get("price"), D.Money) and isinstance(raw.get("list_price"), D.Money):
            off = round((1 - raw["price"].amount / raw["list_price"].amount) * 100)
            text = f"−{off}%" if off >= 5 else ""
        if not text:
            pick = int(D.token(self.seed, "ribbon", s.record.id), 16) % 7
            text = {0: t["new"], 1: t["best"]}.get(pick, "")
        return el("span", self.c("ribbon"), esc(text))

    def wish(self) -> str:
        return el(
            "button",
            self.c("btn-icon", "wish"),
            F.use(self.c, "i-heart") + el("span", self.c("sr-only"), esc(self.ft["add_to_wishlist"])),
            type="button",
        )

    def actions(self, s: Shown) -> str:
        c, t = self.c, self.ft
        if self.look.primary:
            key, icon = self.look.primary
            main = el("button", c("btn", "btn-cart"), F.use(c, icon) + esc(t[key]), type="button")
            return el("div", c("actions"), main)
        icons = {"helpful": "i-check", "share": "i-share", "add_to_wishlist": "i-heart", "report": "i-close"}
        buttons = "".join(
            el("button", c("btn-ghost"), F.use(c, icons.get(k, "i-check")) + esc(t[k]), type="button")
            for k in self.look.ghost
        )
        return el("div", c("actions"), buttons)

    def avatar(self, s: Shown) -> str:
        who = self.page.who_field
        name = str(s.record.raw.get(who, "")) if who else ""
        initials = "".join(w[:1] for w in name.split()[:2]).upper()
        key = D.token(self.seed, "avatar", s.record.id, length=8)
        query = urllib.parse.quote(initials)
        return void("img", self.c("avatar"), src=f"/static/avatar/{key}.svg?i={query}", alt="", width="40", height="40")

    # --- values ---------------------------------------------------------------

    def value_html(self, s: Shown, name: str) -> str:
        text = s.texts[name]
        mode = self.t.value_mode
        if mode is None or name not in self.page.targets:
            return esc(text)
        if mode == "svg" and not self.page.field(name).numeric:
            return esc(text)
        r = self.rng("value", s.record.id, name)
        key = f"{self.seed}|{self.page.key}|{s.record.id}|{name}"
        return obfuscate(mode, text, r, self.c, key, rtl=self.page.lang in RIGHT_TO_LEFT)

    def field_html(self, s: Shown, f: Field, slot: Optional[Field] = None, extra_attrs: str = "") -> str:
        """A field element; ``slot`` is the field whose place (tag and class) it takes."""
        place = slot or f
        inner = self.value_html(s, f.name)
        if place.labeled:
            inner = el("span", self.c("lbl"), esc(self.label(f))) + " " + el("span", self.c("num"), inner)
        raw = s.record.raw.get(self.page.date_field or "")
        if self.page.lang == "ar" and place.name == self.page.date_field and isinstance(raw, dt.date):
            # The Hijri date beside the date's place: its own element, not part of any value. When the fields are
            # placed one by one, the date and its Hijri date share one place.
            date = f"<span{attrs(class_=self.c(place.cls))}>{inner}</span>"
            hijri = el("span", self.c("hijri"), esc(D.fmt_hijri(raw)))
            return f"<span{extra_attrs}>{date} {hijri}</span>" if extra_attrs else date + hijri
        return f"<span{attrs(class_=self.c(place.cls))}{extra_attrs}>{inner}</span>"

    ROW_ICONS = {
        "date": "i-clock",
        "when": "i-clock",
        "time": "i-clock",
        "deadline": "i-clock",
        "posted": "i-clock",
        "place": "i-pin",
        "venue": "i-pin",
        "city": "i-pin",
        "location": "i-pin",
        "area": "i-home",
        "address": "i-pin",
        "price": "i-tag",
        "rent": "i-tag",
        "salary": "i-tag",
        "fee": "i-tag",
        "company": "i-user",
        "author": "i-user",
        "host": "i-user",
        "who": "i-user",
        "rating": "i-star",
    }

    def field_wrap(self) -> str:
        """How a record's fields are wrapped; a retagged page (A5) writes its lists and tables as divs."""
        form = self.rform.fields_as if self.look is not None else "spans"
        if self.t.retag and form in ("list", "cells"):
            return "rows-plain"
        return form

    def field_box(self, cls: str, items: list, *extra) -> str:
        """The box around a record's fields: a list on a site that lists them, else a div."""
        form = self.field_wrap()
        if form == "cells":  # a small table of the record's details
            return el("table", self.c(cls, "fld-cells", *extra), el("tbody", None, "".join(items)))
        tag = {"list": "ul", "dl": "dl"}.get(form, "div")
        return el(tag, self.c(cls, *extra), "".join(items))

    def body_fields(self, s: Shown, skip: tuple = ("title",), wrap: bool = False) -> list:
        """The non-title fields of a record in DOM order, each as HTML (``wrap``: each in its line or
        list item, the site's way)."""
        fs = [f for f in self.fields if f.name not in skip]
        order = list(range(len(fs)))
        names = [f.name for f in fs]
        p = self.page
        screen = list(order)  # where each field shows
        if p.pair and (self.t.swap_pair or self.t.visual_order) and all(n in names for n in p.pair):
            i, j = names.index(p.pair[0]), names.index(p.pair[1])
            order[i], order[j] = order[j], order[i]
            if self.t.swap_pair:  # the swap shows; a visual order puts the old order back on screen
                screen = list(order)
        if self.t.field_shuffle:
            before = list(order)
            self.rng("fields", s.record.id).shuffle(order)
            if order == before and len(order) > 1:  # a shuffle that moved nothing would be no change at all
                order = order[1:] + order[:1]
        swap = {}
        if self.t.swap_slots and p.date_field in names and p.who_field in names:
            swap = {p.date_field: p.who_field, p.who_field: p.date_field}
        out = []
        for pos in order:
            slot = fs[pos]
            f = fs[names.index(swap[slot.name])] if slot.name in swap else slot
            style = ""
            if self.t.field_shuffle:
                # Cards, a detail page and the rows of a small table stack their fields; a list row lines them up.
                stacked = self.layout in ("cards", "detail") or self.field_wrap() == "cells"
                axis = "row" if stacked else "column"
                style = attrs(style=f"grid-{axis}:{screen.index(pos) + 1}")
            form = self.field_wrap() if wrap else "spans"
            if form == "spans":
                out.append(self.field_html(s, f, slot, style))
                continue
            # The wrapper is the grid's child, so the shuffled place goes on it.
            if form in ("dl", "cells"):  # the field's name, then its value
                bare = dataclasses.replace(slot, labeled=False)
                if form == "dl":
                    pair = el("dt", None, esc(self.label(f))) + el("dd", None, self.field_html(s, f, bare))
                    out.append(f"<div{attrs(class_=self.c('fld'))}{style}>{pair}</div>")
                else:
                    pair = el("th", None, esc(self.label(f)), scope="row") + el("td", None, self.field_html(s, f, bare))
                    out.append(f"<tr{attrs(class_=self.c('fld'))}{style}>{pair}</tr>")
                continue
            inner = self.field_html(s, f, slot)
            if form == "rows-plain":
                out.append(f"<div{attrs(class_=self.c('fld'))}{style}>{inner}</div>")
                continue
            if form == "rows":
                icon = self.ROW_ICONS.get(slot.name, "i-check")
                inner = F.use(self.c, icon) + inner
            out.append(
                f"<{'li' if form == 'list' else 'p'}{attrs(class_=self.c('fld'))}{style}>{inner}"
                f"</{'li' if form == 'list' else 'p'}>"
            )
        return out

    def visual_order_css(self, container: str, skip: tuple = ("title",)) -> str:
        """CSS that shows swapped siblings in their old order (``order`` on a flex container)."""
        if not (self.t.visual_order and self.page.pair):
            return ""
        names = [f.name for f in self.fields if f.name not in skip]
        if not all(n in names for n in self.page.pair):
            return ""
        i, j = names.index(self.page.pair[0]), names.index(self.page.pair[1])
        parent = f".{{{container}}}"
        rules = []
        if self.layout != "detail" and self.field_wrap() == "cells":
            # The fields are rows of a small table: order works on the rows once their body is a flex column.
            parent += " > tbody"
            rules.append(f"{parent}{{display:flex;flex-direction:column}}")
        for k in range(len(names)):
            shown_at = j if k == i else i if k == j else k
            rules.append(f"{parent} > :nth-child({k + 1}){{order:{shown_at + 1}}}")
        return self.c.css("\n".join(rules))

    # --- the region -------------------------------------------------------------

    def region(self, records: Optional[list] = None, layout: Optional[str] = None, part: str = "all") -> str:
        """The records area: an optional <style> block and the container."""
        recs = self.records if records is None else records
        layout = layout or self.layout
        css = []
        if self.t.visual_order:
            container = {"cards": "card-body", "list": "item-meta", "detail": "price-box"}[layout]
            skip: tuple = ("title",)
            if layout == "detail":  # the price box holds only the pair
                skip = tuple(n for n in self.field_names if n not in (self.page.pair or ()))
            css.append(self.visual_order_css(container, skip))
        if self.t.value_mode == "css-sheet":
            css.append(self.sheet_rules(recs))
        style = el("style", None, "\n".join(x for x in css if x)) if any(css) else ""
        if self.t.empty:
            return style + self.empty_state(layout)
        if part == "rest":
            return style + "".join(self.items(layout, recs[self.first_batch :]))
        if self.t.delivery in ("more", "scroll") and part == "all" and records is None:
            recs = recs[: self.first_batch]
        return style + self.container(layout, recs)

    def with_inserts(self, recs: list, layout: str) -> list:
        """Records plus sponsored look-alikes and promo blocks, in display order."""
        out: list = list(recs)
        if self.t.sponsored and layout in ("cards", "list", "table"):
            for k, ad in enumerate(self.ads()):
                out.insert(min(len(out), 2 + k * 4), ad)
        if self.t.promos and layout in ("cards", "list", "table", "grouped"):
            for k in range(2):
                out.insert(min(len(out), 3 + k * 5), "promo")
        return out

    def ads(self) -> list:
        """Sponsored records: same shape as records, links to an ad server."""
        r = D.rng(self.seed, self.page.key, "ads")
        taken = {s.texts["title"] for s in self.records}
        out = []
        for k in range(2):
            raw = self.page.make(r, self.today, taken)
            rid = D.token(self.seed, self.page.key, "ad", k)
            if self.page.sequence_field:
                raw[self.page.sequence_field] = self.ui["sponsored"]
            rec = Record(rid, f"/ads/click?cid={rid}", raw)
            s = self.shown(rec, sponsored=True)
            if self.page.who_field in s.texts:
                s.texts[self.page.who_field] = self.ui["sponsored"]
            out.append(s)
        return out

    def sheet_rules(self, recs: list) -> str:
        rules = []
        for s in recs:
            for name in self.page.targets:
                if name in s.texts:
                    cls = "cv-" + D.token(self.seed, self.page.key, s.record.id, name)
                    rules.append(f".{cls}::before{{content:{json.dumps(s.texts[name], ensure_ascii=False)}}}")
        return "\n".join(rules)

    def empty_state(self, layout: str) -> str:
        """No records: the message where the list was, then what real sites show instead — a hint, an alert to sign
        up for, and items like the records that are not records."""
        c, ui = self.c, self.ui
        msg = el("p", c("empty"), esc(ui["empty"]))
        if layout == "table":
            n = len(self.fields)
            box = el("table", c("tbl"), el("tbody", None, el("tr", None, el("td", None, msg, colspan=n))))
        elif layout in ("list", "grouped"):
            box = el("ul", c("list"), el("li", c("item"), msg))
        else:
            box = el("div", c("grid"), msg)
        alert = el(
            "form",
            c("empty-alert"),
            void("input", None, type="email", name="email", placeholder=ui["empty_email"], aria_label=ui["empty_email"])
            + el("button", c("btn"), esc(ui["empty_alert"]), type="submit"),
            action="/alerts",
            method="post",
        )
        help_box = el("div", c("empty-help"), el("p", c("empty-hint"), esc(ui["empty_hint"])) + alert)
        related = F.related_searches(self, "empty-related", ui["empty_related"], EMPTY_RELATED)
        more = F.suggestions(self, "empty-more", ui["empty_more"], EMPTY_MORE)
        return box + help_box + related + more

    def container(self, layout: str, recs: list) -> str:
        feed = self.t.delivery in ("more", "scroll")
        items = (
            "".join(self.items(layout, self.with_inserts(recs, layout))) if layout in ("cards", "list", "table") else ""
        )
        if layout in ("cards", "list"):
            if self.t.split:
                return self.split_sections(layout, recs)
            return self.box(layout, items, data_feed=feed or None)
        if layout == "table":
            return self.table(items, feed)
        if layout == "grouped":
            return self.grouped(recs)
        if layout == "detail":
            return self.detail(recs[0])
        if layout == "thread":
            return self.thread(recs)
        if layout == "calendar":
            return self.calendar(recs)
        raise ValueError(layout)

    @property
    def rform(self) -> RecordForm:
        return F.skeleton_of(self).record if self.look is not None else RecordForm()

    def tags(self, layout: str) -> tuple:
        """(box, record) tags of a list or of cards; a retagged page (A5) swaps them for another pair."""
        f = self.rform
        pair = (f.card_list, f.card_tag) if layout == "cards" else (f.list_box, f.list_tag)
        if not self.t.retag:
            return pair
        return RETAG.get(pair, ("section", "article") if layout == "cards" else ("div", "div"))

    def box(self, layout: str, items: str, **attrs) -> str:
        return el(self.tags(layout)[0], self.c("grid" if layout == "cards" else "list"), items, **attrs)

    def items(self, layout: str, entries: list) -> list:
        out = []
        for i, s in enumerate(entries):
            if s == "promo":
                out.append(self.promo(layout))
            elif layout == "cards":
                out.append(self.card(s, i))
            elif layout in ("list", "grouped"):
                out.append(self.list_item(s, i))
            elif layout == "table":
                out.append(self.row(s))
            else:
                raise ValueError(layout)
        return out

    def split_sections(self, layout: str, recs: list) -> str:
        half = max(1, len(recs) // 3)
        parts = []
        for heading, chunk in (
            (self.ui["featured"], recs[:half]),
            (self.ui["rest"], self.with_inserts(recs[half:], layout)),
        ):
            inner = self.box(layout, "".join(self.items(layout, chunk)))
            parts.append(el("section", self.c("group"), el("h2", self.c("group-head"), esc(heading)) + inner))
        return el("div", self.c("groups"), "".join(parts))

    def promo(self, layout: str) -> str:
        box = (
            el("strong", None, esc(self.ui["promo"]))
            + " "
            + el("a", self.c("promo-cta"), esc(self.ui["join"]), href="/membership")
        )
        if layout == "table":
            return el("tr", self.c("promo"), el("td", None, box, colspan=len(self.fields)))
        tag = "li" if self.tags("list" if layout == "grouped" else layout)[1] == "li" else "div"
        return el(tag, self.c("promo"), el("div", self.c("promo-box"), box))

    def root_id(self, s: Shown) -> Optional[str]:
        if self.t.per_request_classes:
            return "r" + D.token(self.seed, self.page.key, self.step, self.variant, s.record.id, length=7)
        return None

    def extras(self, s: Shown, i: int) -> tuple:
        """Mixed records: a different root tag, a badge, a thumbnail or a wrapper, per record."""
        if not self.t.mixed:
            return None, "", "", False
        r = D.rng(self.seed, self.page.key, "mixed", s.record.id)
        tag = r.choice(["div", "article", "section"])
        badge = el("em", self.c("badge"), esc(r.choice([self.ui["new"], self.ui["top"]]))) if r.random() < 0.4 else ""
        thumb = el("div", self.c("thumb"), "") if r.random() < 0.5 else ""
        return tag, badge, thumb, r.random() < 0.5

    def card(self, s: Shown, i: int) -> str:
        tag, badge, thumb, wrap = self.extras(s, i)
        h = self.rform.title_tag if self.look is not None else "h3"
        title = el(
            "a",
            self.c("card-link"),
            el(h, self.c("card-title"), badge + self.value_html(s, "title")),
            href=s.record.href,
        )
        fields = self.body_fields(s, wrap=True)
        foot = ""
        if self.t.moved_box and fields:
            foot = self.field_box("card-foot", [fields.pop(0)])
        body = self.field_box("card-body", fields, "shuffled" if self.t.field_shuffle else None)
        if wrap:
            body = el("div", self.c("card-extra"), body)
        inner = thumb + title + body + foot
        if self.look is not None:
            f = self.rform
            if f.link_all:  # one link around the photo, the title and the fields; the buttons stay outside it
                title = el(h, self.c("card-title"), badge + self.value_html(s, "title"))
                pic = self.photo(s) if self.has_image else (self.avatar(s) if self.page.who_field else "")
                media = el("div", self.c("media", None if self.has_image else "media-bare"), pic + self.ribbon(s))
                text = thumb + title + body + foot + self.rating_row(s)
                linked = (media + text) if f.photo_first else (text + media)
                inner = el("a", self.c("card-link", "card-all"), linked, href=s.record.href) + self.actions(s)
            else:
                if self.has_image:
                    pic = el("a", self.c("photo-link"), self.photo(s), href=s.record.href, tabindex="-1")
                    media = el("div", self.c("media"), pic + self.ribbon(s) + self.wish())
                else:
                    lead = self.avatar(s) if self.page.who_field else ""
                    media = el("div", self.c("media", "media-bare"), lead + self.ribbon(s) + self.wish())
                text = thumb + title + body + foot + self.rating_row(s)
                inner = ((media + text) if f.photo_first else (text + media)) + self.actions(s)
        if self.wrapper:
            inner = el("div", self.c("card-inner"), inner)
        root = tag or self.tags("cards")[1]
        return el(root, self.c("card"), inner, id=self.root_id(s))

    def list_item(self, s: Shown, i: int, skip: tuple = ("title",)) -> str:
        tag, badge, thumb, wrap = self.extras(s, i)
        link = badge + el("a", self.c("item-link"), self.value_html(s, "title"), href=s.record.href)
        if self.look is not None and self.rform.list_heading:
            link = el(self.rform.list_heading, self.c("item-title"), link)
        fields = self.body_fields(s, skip, wrap=True)
        if self.t.moved_box and fields:
            link = el("div", self.c("item-head"), link + self.field_box("item-lone", [fields.pop(0)]))
        meta = self.field_box("item-meta", fields, "shuffled" if self.t.field_shuffle else None)
        if wrap:
            meta = el(tag or "div", self.c("item-extra"), meta)
        inner = thumb + link + meta
        if self.look is not None:
            if self.has_image:
                lead = el("a", self.c("photo-link"), self.photo(s), href=s.record.href, tabindex="-1")
            else:
                lead = self.avatar(s) if self.page.who_field else ""
            lead_box = el("div", self.c("item-lead"), lead + self.ribbon(s))
            if self.rform.list_shape == "stack":
                top = el("div", self.c("item-top"), thumb + link + self.rating_row(s))
                inner = top + el("div", self.c("item-body"), lead_box + meta + self.actions(s))
            else:
                side = el("div", self.c("item-side"), self.rating_row(s) + self.actions(s))
                text = el("div", self.c("item-main"), thumb + link + meta)
                inner = (lead_box + text if self.rform.photo_first else text + lead_box) + side
        if self.wrapper:
            inner = el("div", self.c("item-inner"), inner)
        return el(self.tags("list")[1], self.c("item"), inner, id=self.root_id(s))

    def columns(self) -> list:
        fs = list(self.fields)
        pair = self.page.swap_columns
        names = [f.name for f in fs]
        if self.t.swap_columns and pair and all(n in names for n in pair):
            i, j = names.index(pair[0]), names.index(pair[1])
            fs[i], fs[j] = fs[j], fs[i]
        return fs

    def cell(self, s: Shown, f: Field) -> str:
        if f.name == "title":
            inner = el("a", self.c("subject"), self.value_html(s, "title"), href=s.record.href)
        else:
            inner = self.value_html(s, f.name)
        return el("div", self.c("cell"), inner) if self.wrapper else inner

    def act_cell(self, s: Shown) -> str:
        """The last cell of a row on a real site: a button, not a value."""
        if self.look is None or not self.look.primary:
            return ""
        key, icon = self.look.primary
        btn = el("button", self.c("btn", "btn-sm"), F.use(self.c, icon) + esc(self.ft[key]), type="button")
        if self.t.retag:
            return el("div", self.c("td", "act"), btn, role="cell")
        return el("td", self.c("act"), btn)

    def row(self, s: Shown) -> str:
        cols = self.columns()
        if self.t.retag:
            return el(
                "div",
                self.c("tr"),
                "".join(el("div", self.c("td"), self.cell(s, f), role="cell") for f in cols) + self.act_cell(s),
                role="row",
                id=self.root_id(s),
            )
        return el(
            "tr", None, "".join(el("td", None, self.cell(s, f)) for f in cols) + self.act_cell(s), id=self.root_id(s)
        )

    def table(self, rows: str, feed: bool) -> str:
        cols = self.columns()
        primary = self.look.primary if self.look is not None else None
        act = el("span", self.c("sr-only"), esc(self.ft[primary[0]])) if primary else None
        if self.t.retag:
            head = el(
                "div",
                self.c("tr"),
                "".join(el("div", self.c("th"), esc(self.label(f)), role="columnheader") for f in cols)
                + (el("div", self.c("th"), act, role="columnheader") if act else ""),
                role="row",
            )
            return el(
                "div", self.c("tbl"), head + el("div", self.c("rows"), rows, data_feed=feed or None), role="table"
            )
        scope = "col" if self.rform.caption else None  # a table with a caption also says what its heads head
        heads = "".join(el("th", None, esc(self.label(f)), scope=scope) for f in cols) + (
            el("th", None, act) if act else ""
        )
        head = el("thead", None, el("tr", None, heads))
        lead = ""
        if self.rform.caption and self.look is not None:
            fmt = B.words(self).get("caption", "{title} — {cols}")
            names = ", ".join(self.label(f) for f in cols)
            lead += el("caption", None, esc(fmt.format(title=self.heading(self.page.heading), cols=names)))
        if self.rform.colgroup:
            share = 100 // (len(cols) + 2)  # the title takes three shares, the rest one each
            widths = [share * 3 if f.name == "title" else share for f in cols]
            lead += el("colgroup", None, "".join(void("col", None, style=f"width:{w}%") for w in widths))
        table = el("table", self.c("tbl"), lead + head + el("tbody", None, rows, data_feed=feed or None))
        if self.look is not None and self.rform.table_box == "figure":
            note = el("figcaption", None, esc(self.heading(self.page.heading)))
            return el("figure", self.c("tbl-wrap"), table + note)
        return el("div", self.c("tbl-wrap"), table)

    def grouped(self, recs: list) -> str:
        key = self.page.group_field
        if self.t.merged:
            items = "".join(self.items("grouped", self.with_inserts(recs, "grouped")))
            return self.box("list", items)
        groups: dict = {}
        for s in recs:
            groups.setdefault(s.texts[key], []).append(s)
        order = list(groups)
        if isinstance(recs[0].record.raw[key], dt.date):
            order.sort(key=lambda text: next(s.record.raw[key] for s in recs if s.texts[key] == text))
        sections = []
        for n, name in enumerate(order):
            members = groups[name]
            entries = members + (["promo"] if self.t.promos and n == 0 else [])
            items = "".join(
                self.list_item(s, i, skip=("title", key)) if s != "promo" else self.promo("grouped")
                for i, s in enumerate(entries)
            )
            lst = self.box("list", items)
            sections.append(el("section", self.c("group"), el("h2", self.c("group-head"), esc(name)) + lst))
        return el("div", self.c("groups"), "".join(sections))

    def detail(self, s: Shown) -> str:
        p = self.page
        pair = [f for f in self.fields if p.pair and f.name in p.pair]
        rest = [f for f in self.fields if f.name != "title" and f not in pair]
        pair_html = ""
        if pair:
            parts = self.body_fields(s, skip=tuple(f.name for f in rest) + ("title",))
            pair_html = el("div", self.c("price-box", "shuffled" if self.t.field_shuffle else None), "".join(parts))
        if self.t.retag:
            specs = el(
                "table",
                self.c("specs"),
                "".join(
                    el(
                        "tr",
                        self.c("spec"),
                        el("th", None, esc(self.label(f))) + el("td", None, self.value_html(s, f.name)),
                    )
                    for f in rest
                ),
            )
        else:
            specs = el(
                "dl",
                self.c("specs"),
                "".join(
                    el(
                        "div",
                        self.c("spec"),
                        el("dt", None, esc(self.label(f))) + el("dd", None, self.value_html(s, f.name)),
                    )
                    for f in rest
                ),
            )
        title = el("h2", self.c("detail-title"), self.value_html(s, "title"))
        link = el("p", self.c("permalink"), el("a", None, esc(self.ui["permalink"]), href=s.record.href))
        if self.t.moved_box and pair_html:
            inner = title + specs + el("aside", self.c("buy-box"), pair_html) + link
        else:
            inner = title + pair_html + specs + link
        if self.look is not None and self.look.detail == "article":
            inner = self.article_page(s, title, pair_html, specs, link)
        elif self.look is not None:
            inner = self.detail_page(s, title, pair_html, specs, link)
        if self.wrapper:
            inner = el("div", self.c("detail-inner"), inner)
        return el("article", self.c("detail"), inner, id=self.root_id(s))

    def article_page(self, s: Shown, title: str, pair_html: str, specs: str, link: str) -> str:
        """A story: headline, byline facts, a lead photo, the text, share buttons and tags."""
        c, t = self.c, self.ft
        r = D.rng(self.seed, "article", s.record.id)
        pic = self.photo(s) if self.has_image else ""
        photo = el("figure", c("lead-fig"), pic + el("figcaption", c("lbl"), esc(t.get("caption", self.site.brand))))
        share = el(
            "div",
            c("actions"),
            "".join(
                el("button", c("btn-ghost"), F.use(c, icon) + el("span", c("sr-only"), esc(t["share"])), type="button")
                for icon in ("i-share", "i-mail", "i-chat")
            )
            + self.wish(),
        )
        sentences = t.get("story") or [t["description_text"]] * 8
        paras = "".join(el("p", c("story-p"), esc(x)) for x in r.sample(sentences, r.randint(4, 7)))
        words = r.sample(self.look.words, 4)
        tags = el(
            "ul", c("chips"), "".join(el("li", None, el("a", c("chip"), esc(w), href=f"/t/{F.slug(w)}")) for w in words)
        )
        body = el("div", c("story"), paras + tags)
        if self.t.moved_box and pair_html:
            facts = specs + el("aside", c("buy-box"), pair_html)
        else:
            facts = pair_html + specs
        return el("div", c("summary", "story-head"), title + facts + share + link) + photo + body

    def detail_page(self, s: Shown, title: str, pair_html: str, specs: str, link: str) -> str:
        """A product page: a gallery, the summary with a buy box, and tabs below."""
        c, t = self.c, self.ft
        keys = [D.token(self.seed, "photo", s.record.id, n, length=8) for n in range(5)]
        shots = [images.photo_url("sized", k, 120, 120) for k in keys]
        thumbs = "".join(
            el(
                "button",
                c("gthumb"),
                el("span", c("sr-only"), str(n + 1)),
                type="button",
                style=f"background-image:url({u})",
            )
            for n, u in enumerate(shots)
        )
        gallery = el("div", c("gallery"), (self.photo(s) if self.has_image else "") + el("div", c("gthumbs"), thumbs))
        qty = el(
            "div",
            c("qty"),
            el("button", None, F.use(c, "i-minus") + el("span", c("sr-only"), "-"), type="button")
            + void("input", None, value="1", inputmode="numeric", aria_label=t["quantity"])
            + el("button", None, F.use(c, "i-plus") + el("span", c("sr-only"), "+"), type="button"),
        )
        buttons = el(
            "div",
            c("actions"),
            el("button", c("btn", "btn-cart"), F.use(c, "i-cart") + esc(t["add_to_cart"]), type="button")
            + el("button", c("btn", "btn-line"), esc(t["buy_now"]), type="button")
            + self.wish(),
        )
        perks = el(
            "ul",
            c("perks"),
            "".join(
                el("li", None, F.use(c, icon) + esc(t[key]))
                for icon, key in (("i-truck", "delivery_note"), ("i-shield", "secure"), ("i-check", "returns"))
            ),
        )
        purchase = el("div", c("purchase"), qty + buttons + perks)
        if self.t.moved_box and pair_html:
            summary = title + self.rating_row(s) + specs + el("aside", c("buy-box"), pair_html) + purchase + link
        else:
            summary = title + self.rating_row(s) + pair_html + specs + purchase + link
        rows = "".join(
            el("li", None, el("p", None, el("strong", None, esc(q))) + el("p", None, esc(a)))
            for q, a in t["question_rows"]
        )
        tabs = el(
            "div",
            c("tabs"),
            el(
                "details",
                c("tab"),
                el("summary", None, esc(t["description"])) + el("p", None, esc(t["description_text"])),
                open=True,
            )
            + el("details", c("tab"), el("summary", None, esc(t["questions"])) + el("ul", c("qa"), rows)),
        )
        return gallery + el("div", c("summary"), summary) + tabs

    def thread(self, recs: list) -> str:
        children: dict = {}
        for s in recs:
            children.setdefault(s.record.parent, []).append(s)
        tag_list, tag_item = ("div", "div") if self.t.retag else ("ol", "li")

        def post(s: Shown, n: int) -> str:
            head_fields = [f for f in self.fields if f.name not in ("title", "score")]
            head = (
                "".join(self.field_html(s, f) for f in head_fields)
                if not self.t.swap_slots
                else "".join(self.body_fields(s, skip=("title", "score")))
            )
            link = el("a", self.c("post-link"), f"#{n}", href=s.record.href)
            foot = ""
            if "score" in s.texts:
                foot = el("footer", self.c("post-foot"), self.field_html(s, self.page.field("score")))
            body = el("p", self.c("post-body"), self.value_html(s, "title"))
            inner = el("header", self.c("post-head"), head + link) + body + foot
            if self.look is not None:
                side = el("div", self.c("post-side"), self.avatar(s))
                inner = side + el("div", self.c("post-main"), inner + self.actions(s))
            if self.wrapper:
                inner = el("div", self.c("post-inner"), inner)
            return el("article", self.c("post"), inner, id=self.root_id(s))

        counter = [0]

        def branch(parent: Optional[str], cls: str) -> str:
            items = []
            for s in children.get(parent, []):
                counter[0] += 1
                head = post(s, counter[0])
                sub = branch(s.record.id, "replies") if s.record.id in children else ""
                items.append(el(tag_item, self.c("comment"), head + sub))
            return el(tag_list, self.c(cls), "".join(items))

        return branch(None, "comments")

    def calendar(self, recs: list) -> str:
        first = min(s.record.raw["date"] for s in recs).replace(day=1)
        start = first - dt.timedelta(days=first.weekday())
        by_day: dict = {}
        for s in recs:
            by_day.setdefault(s.record.raw["date"], []).append(s)
        last = (first + dt.timedelta(days=32)).replace(day=1) - dt.timedelta(days=1)
        weeks = []
        day = start
        while day <= last:
            cells = []
            for _ in range(7):
                inside = day.month == first.month
                # Each event with its own time, so a day with two events keeps them apart.
                events = "".join(
                    el(
                        "div",
                        self.c("ev-item"),
                        el("a", self.c("ev"), self.value_html(s, "title"), href=s.record.href)
                        + (el("span", self.c("ev-time"), self.value_html(s, "time")) if "time" in s.texts else ""),
                    )
                    for s in by_day.get(day, [])
                )
                num = el("span", self.c("daynum"), str(day.day)) if inside else ""
                cell = num + events
                if self.wrapper:
                    cell = el("div", self.c("cal-inner"), cell)
                cells.append(el("div" if self.t.retag else "td", self.c("day", None if inside else "out"), cell))
                day += dt.timedelta(days=1)
            weeks.append(el("div" if self.t.retag else "tr", self.c("week"), "".join(cells)))
        names = WEEKDAYS.get(self.lang, WEEKDAYS["en"])
        month = f"{D.MONTHS_EN[first.month - 1]} {first.year}" if self.lang == "en" else D.fmt_date(first, self.lang, 1)
        if self.t.retag:
            head = el("div", self.c("week"), "".join(el("div", self.c("wd"), n) for n in names))
            return el("h2", self.c("sub"), esc(month)) + el("div", self.c("cal"), head + "".join(weeks))
        head = el("thead", None, el("tr", None, "".join(el("th", None, n) for n in names)))
        return el("h2", self.c("sub"), esc(month)) + el(
            "table", self.c("cal"), head + el("tbody", None, "".join(weeks))
        )

    # --- delivery -----------------------------------------------------------------

    def partial_url(self, part: str = "all") -> str:
        q = f"step={self.step}&variant={self.variant}"
        if self.pager_page > 1:
            q += f"&{self.page_param}={self.pager_page}"
        if part != "all":
            q += f"&part={part}"
        return f"/partials{self.page.path}?{q}"

    @property
    def page_param(self) -> str:
        return "p" if self.t.paging >= 2 else "page"

    def served_records(self) -> Optional[list]:
        """What the HTML carries before the script runs, when that differs from the truth."""
        mode = self.t.delivery
        if mode in ("fake", "reshaped"):
            p = pools(self.seed, dataclasses.replace(self.page, key=self.page.key + "#fake"), self.site, self.today)
            real = {r.raw["title"] for r in self.pools.base + self.pools.new + self.pools.side}
            fakes = [r for r in p.base + p.new if r.raw["title"] not in real]
            return [self.shown(r) for r in fakes[: len(self.records)]]
        if mode == "stale":
            return [self.stale(s) for s in self.records]
        if mode == "preview":
            return self.records[:3]
        return None

    def stale(self, s: Shown) -> Shown:
        """The same record as it was a while ago: older numbers, prices and dates."""
        raw = dict(s.record.raw)
        r = D.rng(self.seed, self.page.key, "stale", s.record.id)
        for name in self.field_names:
            v = raw.get(name)
            if isinstance(v, bool):
                continue
            if isinstance(v, int):
                raw[name] = max(0, v - r.randint(1, max(2, v // 5 + 1)))
            elif isinstance(v, D.Money):
                raw[name] = D.Money(round(v.amount * 1.1 + 1, 2 if v.currency in ("USD", "EUR") else 0), v.currency)
            elif isinstance(v, dt.date):
                raw[name] = v - dt.timedelta(days=r.randint(1, 3))
        return self.shown(dataclasses.replace(s.record, raw=raw))

    def delivered(self) -> str:
        """The region as the received HTML carries it."""
        mode = self.t.delivery
        if self.page.script_rendered and mode == "inline":
            mode = "client"
        root = 'document.getElementById("list-root")'
        load = (
            f"fetch({json.dumps(self.partial_url())}).then(function(r){{return r.text()}})"
            f".then(function(h){{{root}.innerHTML=h}})"
        )
        if mode == "inline":
            return self.region()
        if mode == "client":
            return el("div", self.c("app"), el("p", self.c("loading"), esc(self.ui["loading"])), id="list-root") + el(
                "script", None, load + ";"
            )
        if mode == "late":
            skeleton = "".join(el("div", self.c("sk"), "") for _ in range(4))
            return el("div", self.c("app"), skeleton, id="list-root") + el(
                "script", None, f"setTimeout(function(){{{load}}},{self.late_ms});"
            )
        if mode in ("more", "scroll"):
            rest = json.dumps(self.partial_url("rest"))
            fetch_rest = (
                f"fetch({rest}).then(function(r){{return r.text()}}).then(function(h){{"
                f'document.querySelector("[data-feed]").insertAdjacentHTML("beforeend",h)}})'
            )
            if mode == "more":
                button = el("button", self.c("more"), esc(self.ui["more"]), type="button", id="load-more")
                script = (
                    f'document.getElementById("load-more").addEventListener("click",function(e){{'
                    f"e.target.remove();{fetch_rest}}});"
                )
                return self.region() + button + el("script", None, script)
            # A tall loading area: its far end comes into view only after the reader scrolls.
            sentinel = el("div", self.c("sentinel"), el("span", self.c("sentinel-end"), "", id="feed-end"))
            # Load once the end is in view or has been scrolled past (a fast scroll can jump over it).
            script = (
                f'var seen=false,end=document.getElementById("feed-end");function go(){{if(seen)return;seen=true;'
                f'o.disconnect();removeEventListener("scroll",check);{fetch_rest}}}'
                f"function check(){{if(end.getBoundingClientRect().top<innerHeight)go()}}"
                f"var o=new IntersectionObserver(function(es){{if(es[0].isIntersecting)go()}});o.observe(end);"
                f'addEventListener("scroll",check,{{passive:true}});'
            )
            return self.region() + sentinel + el("script", None, script)
        if mode == "iframe":
            src = f"/embed{self.page.path}?step={self.step}&variant={self.variant}"
            return el("iframe", self.c("embed"), "", src=src, title=self.heading(self.page.heading))
        if mode == "shadow":
            inline = self.look is not None and self.look.frame.sprite not in ("file", "inline")
            css = el("style", None, self.css()) + (images.sprite() if inline else "")
            return el("div", self.c("host"), f'<template shadowrootmode="open">{css}{self.region()}</template>')
        if mode in ("fake", "stale", "preview", "reshaped"):
            served = self.served_records() or []
            layout = self.layout
            if mode == "reshaped":
                layout = {"cards": "list", "list": "cards", "table": "list", "grouped": "cards"}.get(layout, layout)
            return el("div", self.c("app"), self.region(served, layout), id="list-root") + el(
                "script", None, load + ";"
            )
        raise ValueError(mode)

    # --- the page ---------------------------------------------------------------

    def content(self) -> str:
        p = self.page
        region = self.delivered()
        extra = ""
        if p.map:
            r = D.rng(self.seed, p.key, "pins")
            pins = "".join(
                el("span", self.c("pin"), "", style=f"left:{r.randint(5, 95)}%;top:{r.randint(10, 85)}%")
                for _ in range(len(self.records))
            )
            style = None
            if self.look is not None:
                key = D.token(self.seed, p.key, "map", length=8)
                style = f"background-image:url(/static/map/{key}.svg?n={len(self.records)})"
            extra = el("div", self.c("map"), pins, role="img", aria_label=self.ui["map"], style=style)
        if not p.sidebar:
            return extra + region
        main = el("h2", self.c("sub"), esc(self.heading(p.main_heading or p.heading))) + region
        side_items = "".join(self.items(self.layout, self.side))
        side_list = self.box("cards" if self.layout == "cards" else "list", side_items)
        side = el("h2", self.c("sub"), esc(self.heading(p.sidebar))) + side_list
        if self.t.swap_lists:
            main, side = side, main
        return extra + el(
            "div",
            self.c("cols"),
            el("section", self.c("primary"), main)
            + el(F.landmark(self, "aside") if self.look is not None else "aside", self.c("secondary"), side),
        )

    def pager(self) -> str:
        if not self.page.paginated:
            return ""
        param, cur = self.page_param, self.pager_page
        links = []
        if self.t.paging == 0:
            for n in range(1, PAGER_PAGES + 1):
                links.append(
                    el(
                        "a",
                        self.c("page-num"),
                        str(n),
                        href=f"{self.page.path}?{param}={n}",
                        aria_current="page" if n == cur else None,
                    )
                )
        if cur > 1:
            links.insert(
                0,
                el(
                    "a",
                    self.c("page-prev"),
                    esc(self.ui["prev"]),
                    href=f"{self.page.path}?{param}={cur - 1}",
                    rel="prev",
                ),
            )
        if cur < PAGER_PAGES:
            links.append(
                el(
                    "a",
                    self.c("page-next"),
                    esc(self.ui["next"]),
                    href=f"{self.page.path}?{param}={cur + 1}",
                    rel="next",
                )
            )
        tag = F.landmark(self, "nav") if self.look is not None else "nav"
        return el(tag, self.c("pager"), "".join(links), aria_label=self.ui["pages"])

    def document(self, nav: list) -> str:
        if self.look is not None:
            return self.real_document()
        body = el(
            "main",
            self.c("main"),
            el("h1", self.c("heading"), esc(self.heading(self.page.heading))) + self.content() + self.pager(),
        )
        html = chrome(self.site, self.lang, self.heading(self.page.heading), body, self.c, nav, self.ui)
        if self.t.large:
            html = pad_to(html, self.large_target, self.t.large, self.c, self.ui)
        return html

    def real_document(self) -> str:
        """The page as a real site draws it: furniture around the records."""
        p, look = self.page, self.look
        title = self.heading(p.heading)
        listing = self.layout in ("cards", "list", "table", "grouped")
        total = len(self.records) + 100 + int(D.token(self.seed, p.key, "total"), 16) % 2400
        main = F.Main(
            heading=el("h1", self.c("heading"), esc(title)),
            content=self.content(),
            pager=self.pager(),
            total=total if listing else None,
        )
        html = F.document(
            self,
            title,
            main,
            self.css(),
            with_filters=p.key in look.filter_pages,
            with_hero=p.key in look.hero_pages,
        )
        if self.t.large:
            html = pad_to(html, self.large_target, self.t.large, self.c, self.ui)
        return html

    def embed_document(self) -> str:
        """The page an iframe shows: only the records."""
        extra = ""
        if self.look is not None:
            sprite = "" if self.look.frame.sprite in ("file", "inline") else images.sprite()
            extra = sprite + f"<script>{F.PAGE_SCRIPT}</script>"
        return F.icon_file(
            self,
            (
                f'<!doctype html>\n{html_open(self.lang)}<head><meta charset="utf-8">'
                f"<title>{esc(self.page.heading)}{TITLE_MARK}</title>"
                f"<style>{self.css()}</style></head><body>{self.region()}{extra}</body></html>"
            ),
        )


class _Bare:
    """Enough of a view for the frame of a page without records (home, item, error pages)."""

    def __init__(
        self, site: Site, look: F.Look, lang: str, seed: str, title: str, path: str, today: Optional[dt.date] = None
    ) -> None:
        self.site, self.look, self.lang, self.seed = site, look, lang, seed
        self.today = today or dt.date(2026, 12, 21)
        self.page = dataclasses.replace(_BARE_PAGE, key=f"{site.name}{path}", site=site.name, path=path, heading=title)
        self.c = make_style(site.style, site.name)
        self.ft = F.text(lang, site.name)

    def heading(self, text: str) -> str:
        return text

    def all_titles(self) -> list:
        return []


def _no_records(r, today, taken):
    return {"title": "", "title_long": ""}


_BARE_PAGE = Page("", "", "/", "en", "", "detail", (), _no_records)


def real_simple_page(
    site: Site,
    look: F.Look,
    lang: str,
    seed: str,
    title: str,
    path: str,
    inner: str,
    today: Optional[dt.date] = None,
) -> str:
    """A page of a real-looking site that lists nothing: the same furniture around a short message."""
    v = _Bare(site, look, lang, seed, title, path, today)
    main = F.Main(heading=el("h1", v.c("heading"), esc(title)), content=inner, rails=False)
    return F.document(v, title, main, site_css(v.c, site, look), with_filters=False, with_hero=False)


def site_css(c: Style, site: Site, look: F.Look) -> str:
    """Framework rules, the site's colors, then layout, furniture and decoration rules (kept per class set)."""
    key = (c.key, site.name)
    if key not in _CSS_CACHE:
        palette = ":root{" + ";".join(f"{k}:{val}" for k, val in look.palette.items()) + "}"
        rules = (
            BASE_CSS
            + F.FRAME_CSS
            + DECOR_CSS
            + (
                B.BLOCK_CSS + L.CSS + kits.css_for(look.skeleton.name)
                if look.skeleton and look.skeleton.name != "classic"
                else ""
            )
        )
        _CSS_CACHE[key] = c.sheet() + palette + c.css(rules + look.extra_css)
    return _CSS_CACHE[key]


def chrome(site: Site, lang: str, title: str, body: str, c: Classes, nav: list, ui: dict, foot_extra: str = "") -> str:
    links = "".join(el("a", c("nav-link"), esc(text), href=href) for href, text in nav)
    head = el("header", c("top"), el("a", c("brand"), esc(site.brand), href="/") + el("nav", c("nav"), links))
    foot = el("footer", c("foot"), el("p", c("note"), FOOTER_NOTE) + el("p", None, esc(site.tagline)) + foot_extra)
    return (
        f'<!doctype html>\n{html_open(lang)}<head><meta charset="utf-8">'
        f'<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>{esc(title)} · {esc(site.brand)}{TITLE_MARK}</title><style>{c.css(BASE_CSS)}</style></head>"
        f"<body>{head}{body}{foot}</body></html>"
    )


def count_elements(html: str) -> int:
    """Elements in a page (start tags outside of scripts and templates are close enough)."""
    import re

    without_scripts = re.sub(r"<script\b.*?</script>", "<script></script>", html, flags=re.S)
    return len(re.findall(r"<[a-zA-Z][a-zA-Z0-9-]*", without_scripts))


def pad_to(html: str, budget: int, how: str, c: Classes, ui: dict) -> str:
    """Grow the footer with a category directory until the page is near or over the budget."""
    target = int(budget * (0.97 if how == "near" else 1.3))
    missing = target - count_elements(html) - 3
    links = max(0, missing // 2)
    items = "".join(f'<li><a href="/c/{n}">{n}</a></li>' for n in range(1, links + 1))
    directory = el("nav", c("directory"), el("h2", None, esc(ui["browse"])) + el("ul", c("dir"), items))
    # The site footer is the last one (posts and cards can have footers of their own); a site that
    # writes no landmark tags marks its footer box with the id instead.
    if "</footer>" in html:
        before, end, after = html.rpartition("</footer>")
        return before + directory + end + after
    start = html.index('id="footer"')
    open_end = html.index(">", start) + 1
    return html[:open_end] + directory + html[open_end:]


def clusters(text: str) -> list:
    """Letters with the marks above or below them kept together (Thai vowels, decomposed accents)."""
    out: list = []
    for ch in text:
        if out and unicodedata.category(ch).startswith("M"):
            out[-1] += ch
        else:
            out.append(ch)
    return out


def direction_runs(text: str) -> list:
    """The text cut where its direction changes: (clusters, "ltr" / "rtl" / None for neutral marks between).

    Digits count as left to right; spaces and marks between two pieces of the same direction join them.
    """

    def kind(cluster: str) -> Optional[str]:
        b = unicodedata.bidirectional(cluster[0])
        if b in ("R", "AL"):
            return "rtl"
        if b in ("L", "EN", "AN"):
            return "ltr"
        return None

    parts = [(ch, kind(ch)) for ch in clusters(text)]
    sides = [d for _, d in parts]
    for i, (_, d) in enumerate(parts):
        if d is None:
            before = next((x for x in reversed(sides[:i]) if x), None)
            after = next((x for x in sides[i + 1 :] if x), None)
            if before == after:
                sides[i] = before
    runs: list = []
    for (ch, _), d in zip(parts, sides, strict=True):
        if runs and runs[-1][1] == d:
            runs[-1][0].append(ch)
        else:
            runs.append(([ch], d))
    return runs


def obfuscate(mode: str, text: str, r, c: Classes, key: str, rtl: bool = False) -> str:
    """The value hidden one way or another, the screen still showing it.

    On a right-to-left page the characters go in runs of one direction, each with its own ``dir``:
    the browser's bidi rule would otherwise reorder digits around the extra elements.
    """
    if mode == "css-attr":
        return el("span", c("cv"), "", data_v=text)
    if mode == "css-sheet":
        return el("span", "cv-" + D.token(*key.split("|")), "")
    chars = clusters(text)
    runs = direction_runs(text) if rtl else [(chars, None)]
    if mode in ("split", "shuffle", "svg"):
        box = "gl" if mode == "svg" else "ob"
        inner = [_chars(mode, run, r) for run, _ in runs]
        if not rtl:
            return el("span", c(box), inner[0], role="img" if mode == "svg" else None)
        body = "".join(el("span", c(box), part, dir=d) for part, (_, d) in zip(inner, runs, strict=True))
        return el("span", c(box), body, role="img" if mode == "svg" else None)
    if mode == "decoy":
        pool = "0123456789" if any(ch.isdigit() for ch in chars) else "abcdefghijklmnopqrstuvwxyz"
        out = []
        for run, d in runs:
            parts = []
            for ch in run:  # a decoy before every character, so no run of the value stays whole in the text
                parts.append(el("span", c(r.choice(["h1", "h2", "h3", "h4"])), r.choice(pool)))
                parts.append(el("span", None, esc(ch), dir=d))  # each character set apart from the decoys
            out.append(el("span", None, "".join(parts), dir=d) if rtl else "".join(parts))
        out.append(el("span", c("h1"), r.choice(pool)))
        return el("span", c("dc"), "".join(out))
    raise ValueError(mode)


def _chars(mode: str, chars: list, r) -> str:
    if mode == "svg":
        return "".join(glyph(ch) for ch in chars)
    if mode == "split":
        parts = []
        for ch in chars:
            parts.append(el("span", None, "&nbsp;" if ch == " " else esc(ch)))
            parts.append(r.choice([" ", "\n", " \n ", ""]))
        return "".join(parts)
    spans = [el("span", None, "&nbsp;" if ch == " " else esc(ch), style=f"order:{i}") for i, ch in enumerate(chars)]
    if len(spans) > 1:
        original = list(spans)
        while spans == original:
            r.shuffle(spans)
    return "".join(spans)


# Seven-segment glyphs for digits, drawn in a 10x16 box.
_SEG = {"a": "M2 1h6", "b": "M9 2v5", "c": "M9 9v5", "d": "M2 15h6", "e": "M1 9v5", "f": "M1 2v5", "g": "M2 8h6"}
_DIGITS = {
    "0": "abcdef",
    "1": "bc",
    "2": "abged",
    "3": "abgcd",
    "4": "fgbc",
    "5": "afgcd",
    "6": "afgedc",
    "7": "abc",
    "8": "abcdefg",
    "9": "abcfgd",
}
_MARKS = {".": "M4.5 14.5h1", ",": "M5 14l-1 2", ":": "M5 5h.5M5 11h.5", "/": "M8 2L2 14", "-": "M2 8h6"}


def glyph(ch: str) -> str:
    if ch.isdigit() and ch not in _DIGITS:  # Thai and Arabic-Indic digits: the same segments
        ch = str(unicodedata.digit(ch, 0))
    if ch == "٬":
        ch = ","
    if ch in _DIGITS:
        d = "".join(_SEG[s] for s in _DIGITS[ch])
    elif ch in _MARKS:
        d = _MARKS[ch]
    else:
        return esc(ch)
    return (
        f'<svg viewBox="0 0 10 16" aria-hidden="true"><path d="{d}" fill="none" stroke="currentColor" '
        f'stroke-width="1.6" stroke-linecap="round"/></svg>'
    )
