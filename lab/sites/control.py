"""The control site: three pages that only ever get new posts."""

from __future__ import annotations

from .. import data as D
from .frame import SERIF, CJK, Look, palette  # noqa: F401
from .skeleton import RecordForm, Skeleton
from .model import Field, Page, Site

SITE = Site("control", "Lab Notes", "en", "A quiet site where only new posts appear", "/c/", style="wordpress")


BOOK_SUFFIXES = ["", ": A Novel", ", Second Edition", ": Stories", ", Vol. 2", ": Essays"]


def _book(r, today, taken):
    title = D.unique(
        lambda r: f"{r.choice(D.EN_BOOKS)}{r.choice(BOOK_SUFFIXES)}",
        r,
        taken,
    )
    return {
        "title": title,
        "title_long": title,
        "author": D.byline(r),
        "year": r.randint(1950, 2026),
        "pages": r.randint(120, 820),
    }


def _recipe(r, today, taken):
    title = D.unique(
        lambda r: (
            f"{r.choice(['Easy', 'Weeknight', 'Slow', 'Quick', 'Classic', 'Spicy', 'Smoky'])} {r.choice(D.EN_DISHES)}"
        ),
        r,
        taken,
    )
    return {
        "title": title,
        "title_long": title,
        "time": f"{r.choice([15, 20, 30, 45, 60, 90])} min",
        "serves": r.randint(1, 8),
        "rating": f"{r.randint(30, 50) / 10:.1f}",
    }


def _note(r, today, taken):
    title = D.unique(
        lambda r: f"{r.choice(D.EN_NOTES)}{r.choice(['', ', part 2', ', part 3', ', revisited', ', a year later'])}",
        r,
        taken,
    )
    return {"title": title, "title_long": title, "date": D.days_ago(today, r, 0, 90), "author": D.byline(r)}


def _lookalike(r, today, taken):
    """An entry in a side list: same shape as a record, never one of them."""
    title = D.unique(lambda r: r.choice(D.EN_NOTES + D.EN_DISHES + D.EN_BOOKS), r, taken)
    return {"title": title, "price": D.fmt_date(D.days_ago(today, r, 0, 300), "en")}


SKELETON = Skeleton(
    name="wp-notebook",
    blocks=("skip", "header:notebook", "@content", "footer:notebook"),
    frame="single",
    side=(),
    main=("crumbs-inline", "heading", "content", "pager", "rails", "nb-comments"),
    above="none",
    rails="below",
    tags="semantic",
    record=RecordForm(
        card_tag="article",
        list_tag="article",
        list_box="div",
        photo_first=False,
        fields_as="rows",
        title_tag="h2",
        list_heading="h2",
        table_box="figure",
    ),
    sprite="end",
    rail_form="tiles",
)


LOOK = Look(
    palette=palette(
        "#3f6212",
        "#b45309",
        font=SERIF,
        size="16px",
        ink="#292524",
        muted="#78716c",
        bg="#fdfcf8",
        soft="#f5f1e6",
        line="#e7e2d4",
        radius=4,
        shadow="none",
        top=("#f5f1e6", "#57534e"),
        foot=("#292524", "#d6d3d1"),
    ),
    categories=("Books", "Recipes", "Notes", "Garden", "Repairs", "Photos", "Links", "About"),
    words=(
        "Baking",
        "Bread",
        "Soup",
        "Pasta",
        "Salads",
        "Novels",
        "Essays",
        "Poetry",
        "Repairs",
        "Radio",
        "Bicycles",
        "Garden",
        "Walking",
        "Photography",
        "Letters",
        "Woodwork",
    ),
    brands=("Books", "Recipes", "Notes", "Garden", "Repairs", "Travel"),
    swatches=(),
    lookalike=_lookalike,
    skeleton=SKELETON,
    filter_pages=("control/books", "control/recipes", "control/notes"),
    logo_color="#3f6212",
    cart=False,
    primary=None,
    ghost=("share",),
    side="submenu",
)


PAGES = [
    Page(
        "control/books",
        "control",
        "/books",
        "en",
        "New books",
        "table",
        (
            Field("title", {"en": "Title"}, "title"),
            Field("author", {"en": "Author"}, "who"),
            Field("year", {"en": "Year"}, "when", numeric=True),
            Field("pages", {"en": "Pages"}, "count", numeric=True),
        ),
        _book,
        count=10,
        control=True,
    ),
    Page(
        "control/recipes",
        "control",
        "/recipes",
        "en",
        "Recipes",
        "cards",
        (
            Field("title", {"en": "Recipe"}, "title"),
            Field("time", {"en": "Time"}, "time"),
            Field("serves", {"en": "Serves"}, "count", numeric=True),
            Field("rating", {"en": "Rating"}, "score", numeric=True),
        ),
        _recipe,
        count=12,
        control=True,
        image="picture",
    ),
    Page(
        "control/notes",
        "control",
        "/notes",
        "en",
        "Notes",
        "list",
        (
            Field("title", {"en": "Note"}, "title"),
            Field("date", {"en": "Date"}, "when", numeric=True),
            Field("author", {"en": "By"}, "who"),
        ),
        _note,
        count=12,
        control=True,
    ),
]
