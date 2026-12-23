"""A news site: latest stories, a section with a recommended list, a story page and a most-read table."""

from __future__ import annotations

from .. import data as D
from .frame import SERIF, CJK, Look, palette  # noqa: F401
from .skeleton import RecordForm, Skeleton
from .model import Field, Page, Site

SITE = Site("news", "The Lab Ledger", "en", "Local news that never happened", "/story/", style="grid")

HEADLINE = Field("title", {"en": "Headline", "de": "Schlagzeile"}, "title")
PUBLISHED = Field("published", {"en": "Published", "de": "Veröffentlicht"}, "when", numeric=True)
AUTHOR = Field("author", {"en": "By", "de": "Von"}, "who")
SECTION = Field("section", {"en": "Section", "de": "Rubrik"}, "tag")
COMMENTS = Field("comments", {"en": "Comments", "de": "Kommentare"}, "count", numeric=True)
VIEWS = Field("views", {"en": "Views", "de": "Aufrufe"}, "count", numeric=True)
RANK = Field("rank", {"en": "#", "de": "#"}, "rank", numeric=True)
READING = Field("reading", {"en": "Reading time", "de": "Lesezeit"}, "note")
# The story page shows both dates side by side, each with its label.
PUBLISHED_ON = Field("published", {"en": "Published", "de": "Veröffentlicht"}, "when", numeric=True, labeled=True)
UPDATED_ON = Field("updated", {"en": "Updated", "de": "Aktualisiert"}, "when", numeric=True, labeled=True)
SHARES = Field("shares", {"en": "Shares", "de": "Geteilt"}, "count", numeric=True)

LONGER = [
    "after a long night of talks",
    "despite objections from two districts",
    "in a vote that surprised few",
    "as costs keep rising",
    "following a year of planning",
]


def _story(r, today, taken):
    title = D.unique(lambda r: f"{r.choice(D.EN_NEWS_VERBS)} {r.choice(D.EN_NEWS_TOPICS)}", r, taken)
    published = D.days_ago(today, r, 1, 9)
    return {
        "title": title,
        "title_long": f"{title} {r.choice(LONGER)}",
        "published": published,
        "updated": min(today, published + D.dt.timedelta(days=r.randint(1, 3))),
        "author": D.byline(r),
        "section": r.choice(D.EN_SECTIONS),
        "comments": r.randint(0, 480),
        "views": r.randint(800, 98000),
        "rank": r.randint(1, 99),
        "reading": f"{r.randint(2, 14)} min read",
        "shares": r.randint(0, 2500),
    }


def _science(r, today, taken):
    rec = _story(r, today, taken)
    taken.discard(rec["title"])
    title = D.unique(lambda r: f"{r.choice(D.EN_SCIENCE)} {r.choice(D.EN_SCIENCE_OBJ)}", r, taken)
    rec["title"] = title
    rec["title_long"] = f"{title} {r.choice(LONGER)}"
    return rec


def _lookalike(r, today, taken):
    """A story in a side list: same shape as a record, never one of them."""
    title = D.unique(lambda r: f"{r.choice(D.EN_NEWS_VERBS)} {r.choice(D.EN_NEWS_TOPICS)}", r, taken)
    return {"title": title, "price": f"{r.choice(D.EN_SECTIONS)} · {r.randint(2, 14)} min read"}


SKELETON = Skeleton(
    name="broadsheet",
    blocks=(
        "skip",
        "header:bar",
        "menu:dropdowns",
        "trending:bar",
        "hero:package",
        "@content",
        "footer:news",
        "layer:sections",
        "layer:privacy",
    ),
    frame="both",
    side=("popular", "signup", "ad-tall", "puzzles"),
    main=("crumbs-inline", "heading", "content", "pager", "rails"),
    above="none",
    rails="below",
    tags="semantic",
    record=RecordForm(card_tag="article", list_tag="li", list_box="ol", list_heading="h3"),
    sprite="file",
    rail_form="links",
)


LOOK = Look(
    palette=palette(
        "#12355b",
        "#c8102e",
        font=SERIF,
        size="16px",
        ink="#121212",
        muted="#5f6368",
        bg="#fff",
        soft="#f3f1ec",
        line="#dedbd2",
        radius=2,
        shadow="none",
        top=("#fff", "#5f6368"),
        foot=("#121212", "#cfcfcf"),
        menu=("#fff", "#121212"),
    ),
    categories=tuple(D.EN_SECTIONS) + ("Opinion", "Sport"),
    words=tuple(t.title() for t in D.EN_NEWS_TOPICS),
    brands=tuple(D.EN_SECTIONS),
    swatches=(),
    lookalike=_lookalike,
    skeleton=SKELETON,
    hero_pages=("news/latest",),
    filter_pages=("news/latest", "news/section", "news/article", "news/most-read"),
    logo_color="#121212",
    cart=False,
    primary=None,
    price_filter=False,
    rating_filter=False,
    detail="article",
    ghost=("add_to_wishlist", "share"),
    extra_css="""
.{heading},.{rail-title},.{card-title},.{item-title},.{detail-title}{font-family:Georgia,"Times New Roman",serif}
.{heading}{font-size:2.3rem;border-bottom:3px double var(--ink);padding-bottom:.4rem}
.{header-row}{min-height:84px}
.{logo} svg{height:38px}
.{search}{border-width:1px;max-width:360px;margin-left:auto}
.{menu}{border-top:1px solid var(--ink);border-bottom:3px double var(--ink)}
.{menu-link}{text-transform:uppercase;letter-spacing:.06em;font-size:12.5px}
.{item}{border:0;border-bottom:1px solid var(--line);border-radius:0;padding:1.1rem 0}
.{item-lead}{width:160px}.{item-lead} .{photo}{width:160px;aspect-ratio:3/2;object-fit:cover}
.{newsletter}{background:var(--soft);color:var(--ink)}
.{newsletter} .{btn}{background:var(--brand);border-color:var(--brand)}
""",
)


PAGES = [
    Page(
        "news/latest",
        "news",
        "/latest",
        "en",
        "Latest stories",
        "list",
        (HEADLINE, PUBLISHED, AUTHOR, SECTION),
        _story,
        count=14,
        date_field="published",
        who_field="author",
        droppable="section",
        extra=COMMENTS,
        targets=("published",),
        image="plain",
    ),
    Page(
        "news/section",
        "news",
        "/section/science",
        "en",
        "Science",
        "list",
        (HEADLINE, PUBLISHED, AUTHOR, COMMENTS),
        _science,
        count=10,
        date_field="published",
        who_field="author",
        sidebar="Recommended for you",
        main_heading="Latest in Science",
        droppable="comments",
        extra=SECTION,
        targets=("published",),
        image="lazy",
    ),
    Page(
        "news/article",
        "news",
        "/news/2026/12/harbor-vote",
        "en",
        "Story",
        "detail",
        (HEADLINE, AUTHOR, PUBLISHED_ON, UPDATED_ON, READING, SECTION),
        _story,
        count=1,
        pair=("published", "updated"),
        who_field="author",
        droppable="reading",
        extra=COMMENTS,
        targets=("published", "updated"),
        image="sized",
    ),
    Page(
        "news/most-read",
        "news",
        "/most-read",
        "en",
        "Most read this week",
        "table",
        (RANK, HEADLINE, VIEWS, COMMENTS),
        _story,
        count=10,
        swap_columns=("views", "comments"),
        droppable="rank",
        extra=SHARES,
        targets=("views",),
    ),
]
