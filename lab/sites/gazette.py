"""News and classifieds in Arabic, right to left: an article list, a most-read table and ad cards.

Prices and view counts use Arabic-Indic digits, dates ordinary digits with the Hijri date beside
them; Latin names and numbers sit inside the Arabic sentences.
"""

from __future__ import annotations

from .. import data as D
from .frame import Look, palette
from .skeleton import RecordForm, Skeleton
from .model import Field, Page, Site

SITE = Site("gazette", "صحيفة المختبر", "ar", "موقع تجريبي · بيانات مولدة، لا أخبار حقيقية", "/a/", style="grid")

ARABIC = 'system-ui,-apple-system,"Geeza Pro","Noto Naskh Arabic","Segoe UI",Tahoma,sans-serif'

TITLE = Field("title", {"ar": "العنوان", "en": "Headline"}, "title")
SECTION = Field("section", {"ar": "القسم", "en": "Section"}, "tag")
DATE = Field("date", {"ar": "التاريخ", "en": "Date"}, "when", numeric=True)
AUTHOR = Field("author", {"ar": "الكاتب", "en": "By"}, "who")
VIEWS = Field("views", {"ar": "المشاهدات", "en": "Views"}, "count")  # Arabic-Indic digits
READ = Field("read", {"ar": "مدة القراءة", "en": "Reading time"}, "note")
PRICE = Field("price", {"ar": "السعر", "en": "Price"}, "amt")  # Arabic-Indic digits
CITY = Field("city", {"ar": "المدينة", "en": "City"}, "place")
POSTED = Field("posted", {"ar": "تاريخ النشر", "en": "Posted"}, "when", numeric=True)
CONDITION = Field("condition", {"ar": "الحالة", "en": "Condition"}, "note")


def _story(r, today, taken):
    title = D.unique(D.ar_headline, r, taken)
    return {
        "title": title,
        "title_long": f"{title} وفق مصادر رسمية",
        "section": r.choice(D.AR_SECTIONS),
        "date": D.days_ago(today, r, 0, 20),
        "author": f"{r.choice(D.AR_FIRST)} {r.choice(D.AR_LAST)}",
        "views": r.randint(800, 98000),
        "read": f"{D.arabic_digits(str(r.randint(2, 12)))} دقائق قراءة",
    }


def _ad_title(r) -> str:
    return f"{r.choice(D.AR_ITEMS)} {r.choice(D.AR_MODELS)} موديل {r.randint(2015, 2025)} {r.choice(D.AR_CONDITION)}"


def _ad(r, today, taken):
    title = D.unique(_ad_title, r, taken)
    return {
        "title": title,
        "title_long": f"{title} مع ضمان",
        "price": D.Money(r.randint(12, 950) * 10, "SAR"),
        "city": r.choice(D.AR_CITIES),
        "posted": D.days_ago(today, r, 0, 25),
        "condition": r.choice(D.AR_CONDITION),
    }


def _lookalike(r, today, taken):
    """A story in a side list: same shape as a record, never one of them."""
    title = D.unique(D.ar_headline, r, taken)
    return {"title": title, "price": f"{r.choice(D.AR_SECTIONS)} · {D.arabic_digits(str(r.randint(2, 12)))} دقائق"}


# A newspaper: the consent banner first, a dateline, a centered nameplate over a row of sections, a breaking
# news ticker, the lead story, the stream of stories with the most-read box and an ad beside it (on the
# left of a right-to-left page), a band of more stories and a large sitemap at the foot.
SKELETON = Skeleton(
    name="newspaper",
    blocks=(
        "cookie:top",
        "skip",
        "topbar:dateline",
        "header:masthead",
        "menu:sections",
        "ticker",
        "crumbs",
        "hero:lead",
        "@content",
        "rails",
        "trending",
        "newsletter",
        "footer:sitemap",
        "drawer",
    ),
    frame="right",
    side=("most-read", "ad", "opinion", "prayer", "rates"),
    main=("heading", "above", "content", "pager"),
    above="tabs",
    rails="foot",
    tags="semantic",
    wraps=("stream",),
    record=RecordForm(
        card_tag="article", card_list="section", link_all=True, list_tag="article", list_box="div", photo_first=False
    ),
    rail_form="tiles-dated",
)

LOOK = Look(
    palette=palette(
        "#0f5132",
        "#b02a37",
        font=ARABIC,
        size="16px",
        ink="#1a1a1a",
        muted="#5c636a",
        bg="#fff",
        soft="#f1f4f2",
        line="#dde3df",
        radius=4,
        shadow="none",
        top=("#0f5132", "#d1e7dd"),
        foot=("#102a1e", "#c7d3cc"),
        menu=("#fff", "#1a1a1a"),
    ),
    categories=tuple(D.AR_SECTIONS) + ("رأي", "إعلانات"),
    words=tuple(D.AR_THINGS) + tuple(D.AR_ITEMS),
    brands=tuple(D.AR_SECTIONS),
    swatches=(),
    lookalike=_lookalike,
    skeleton=SKELETON,
    hero_pages=("gazette/latest",),
    filter_pages=("gazette/latest", "gazette/most-read", "gazette/classifieds"),
    logo_color="#0f5132",
    cart=False,
    primary=None,
    price_filter=False,
    rating_filter=False,
    detail="article",
    ghost=("add_to_wishlist", "share"),
    extra_css="""
.{heading}{font-size:2rem;border-bottom:3px solid var(--brand);padding-bottom:.4rem}
.{menu}{border-bottom:3px solid var(--brand)}
.{item}{border:0;border-bottom:1px solid var(--line);border-radius:0;padding:1rem 0}
.{item-lead}{width:150px}.{item-lead} .{photo}{width:150px;aspect-ratio:3/2;object-fit:cover}
.{hijri}{color:var(--muted);font-size:.85em;margin-inline-start:.4rem}
.{amt}{color:var(--accent);font-weight:700}
.{card} .{pic},.{card} .{photo}{aspect-ratio:4/3;object-fit:cover}
""",
)


PAGES = [
    Page(
        "gazette/latest",
        "gazette",
        "/akhbar",
        "ar",
        "آخر الأخبار",
        "list",
        (TITLE, SECTION, DATE, AUTHOR),
        _story,
        count=12,
        date_field="date",
        who_field="author",
        paginated=True,
        droppable="section",
        extra=READ,
        targets=("date", "author"),
        image="plain",
    ),
    Page(
        "gazette/most-read",
        "gazette",
        "/most-read",
        "ar",
        "الأكثر قراءة",
        "table",
        (TITLE, VIEWS, SECTION, AUTHOR, DATE),
        _story,
        count=10,
        swap_columns=("views", "section"),
        date_field="date",
        droppable="author",
        extra=READ,
        targets=("date",),
    ),
    Page(
        "gazette/classifieds",
        "gazette",
        "/classifieds",
        "ar",
        "إعلانات مبوبة",
        "cards",
        (TITLE, PRICE, CITY, POSTED),
        _ad,
        count=12,
        date_field="posted",
        droppable="city",
        extra=CONDITION,
        targets=("posted",),
        image="picture",
    ),
]
