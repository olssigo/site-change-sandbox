"""A forum in German: a paginated thread list, a popular table and a thread with nested replies."""

from __future__ import annotations

from .. import data as D
from .frame import SERIF, CJK, Look, palette  # noqa: F401
from .skeleton import RecordForm, Skeleton
from .model import Field, Page, Site

SITE = Site("forum", "Laborum", "de", "Ein Testforum mit erfundenen Beiträgen", "/beitrag/", style="cssinjs")

TOPIC = Field("title", {"de": "Thema"}, "title")
AUTHOR = Field("author", {"de": "von"}, "who")
REPLIES = Field("replies", {"de": "Antworten"}, "stat", numeric=True, labeled=True)
VIEWS = Field("views", {"de": "Aufrufe"}, "stat", numeric=True, labeled=True)
LAST = Field("last", {"de": "Letzter Beitrag"}, "when", numeric=True)
VOTES = Field("votes", {"de": "Stimmen"}, "count", numeric=True)
REPLIES_COL = Field("replies", {"de": "Antworten"}, "count", numeric=True)
BODY = Field("title", {"de": "Beitrag"}, "title")
POSTED = Field("posted", {"de": "Geschrieben"}, "when", numeric=True)
SCORE = Field("score", {"de": "Punkte"}, "count", numeric=True)
BOARD = Field("board", {"de": "Unterforum"}, "tag")
BADGE = Field("badge", {"de": "Rang"}, "tag")


def _thread(r, today, taken):
    title = D.unique(lambda r: r.choice(D.DE_FORMS).format(t=r.choice(D.DE_TOPICS)), r, taken)
    return {
        "title": title,
        "title_long": f"{title} (bitte lesen, mit Nachtrag)",
        "author": D.handle(r),
        "replies": r.randint(0, 320),
        "views": r.randint(400, 48000),
        "last": D.days_ago(today, r, 0, 12),
        "votes": r.randint(5, 900),
        "board": r.choice(["Haus & Garten", "Technik", "Freizeit", "Recht & Geld"]),
    }


def _comment(r, today, taken):
    title = D.unique(lambda r: f"{r.choice(D.DE_SENTENCES)}, {r.choice(D.DE_SENTENCES).lower()}.", r, taken)
    return {
        "title": title,
        "title_long": f"{title} Nachtrag: hat sich erledigt.",
        "author": D.handle(r),
        "posted": D.days_ago(today, r, 0, 5),
        "score": r.randint(-3, 140),
        "badge": r.choice(["Neu", "Stammgast", "Moderator"]),
    }


def _lookalike(r, today, taken):
    """A thread in a side list: same shape as a record, never one of them."""
    title = D.unique(lambda r: r.choice(D.DE_FORMS).format(t=r.choice(D.DE_TOPICS)), r, taken)
    return {"title": title, "price": f"{r.randint(0, 320)} Antworten"}


SKELETON = Skeleton(
    name="community",
    blocks=("appbar", "@content", "footer:forum", "tabbar", "drawer:boards"),
    frame="single",
    side=(),
    main=("crumbs-inline", "heading", "above", "content", "pager", "rails", "forum-stats", "forum-index"),
    above="tools",
    rails="below",
    tags="div",
    record=RecordForm(list_tag="div", list_box="div"),
    sprite="file",
    rail_form="links",
)


LOOK = Look(
    palette=palette(
        "#2f6f4f",
        "#d9480f",
        size="14.5px",
        ink="#24292f",
        muted="#6e7781",
        bg="#eef1ec",
        soft="#e3e9e1",
        line="#d0d7cf",
        radius=6,
        top=("#22392d", "#cfe3d6"),
        foot=("#22392d", "#cfe3d6"),
        menu=("#2f6f4f", "#fff"),
    ),
    categories=("Haus & Garten", "Technik", "Freizeit", "Recht & Geld", "Familie", "Reisen", "Kochen", "Off-Topic"),
    words=tuple(D.DE_TOPICS),
    brands=("Haus & Garten", "Technik", "Freizeit", "Recht & Geld", "Familie", "Reisen"),
    swatches=(),
    lookalike=_lookalike,
    skeleton=SKELETON,
    filter_pages=("forum/threads", "forum/popular"),
    logo_color="#2f6f4f",
    cart=False,
    primary=None,
    side="submenu",
    ghost=("helpful", "share", "report"),
    rail_photos=False,
    extra_css="""
.{menu-link}{color:#fff}
.{menu-top}:hover>.{menu-link}{color:#fff;text-decoration:underline}
.{item}{border-radius:4px;padding:.8rem 1rem}
.{search}{border-radius:6px}
""",
)


PAGES = [
    Page(
        "forum/threads",
        "forum",
        "/forum/allgemein",
        "de",
        "Allgemeines",
        "list",
        (TOPIC, AUTHOR, REPLIES, VIEWS, LAST),
        _thread,
        count=12,
        pair=("replies", "views"),
        date_field="last",
        who_field="author",
        paginated=True,
        targets=("replies", "views"),
    ),
    Page(
        "forum/popular",
        "forum",
        "/beliebt",
        "de",
        "Beliebte Themen",
        "table",
        (TOPIC, AUTHOR, VOTES, REPLIES_COL),
        _thread,
        count=10,
        swap_columns=("votes", "replies"),
        who_field="author",
        droppable="author",
        extra=BOARD,
        targets=("votes",),
    ),
    Page(
        "forum/thread",
        "forum",
        "/thema/48213",
        "de",
        "Erfahrungen mit Balkonkraftwerken?",
        "thread",
        (BODY, AUTHOR, POSTED, SCORE),
        _comment,
        count=12,
        date_field="posted",
        who_field="author",
        droppable="score",
        extra=BADGE,
        targets=("posted",),
    ),
]
