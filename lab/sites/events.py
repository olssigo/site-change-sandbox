"""An events guide: a schedule grouped by date, a month calendar, a ticket table and upcoming cards."""

from __future__ import annotations

from .. import data as D
from .frame import SERIF, CJK, Look, palette  # noqa: F401
from .skeleton import RecordForm, Skeleton
from .model import Field, Page, Site

SITE = Site("events", "Lab Events", "en", "Things to do, invented for testing", "/e/", style="wordpress")

EVENT = Field("title", {"en": "Event", "de": "Veranstaltung"}, "title")
DATE = Field("date", {"en": "Date", "de": "Datum"}, "when", numeric=True)
TIME = Field("time", {"en": "Time", "de": "Uhrzeit"}, "time", numeric=True)
VENUE = Field("venue", {"en": "Venue", "de": "Ort"}, "place")
PRICE_TEXT = Field("price", {"en": "Price", "de": "Preis"}, "amt", numeric=True)
PRICE = Field("price", {"en": "Advance", "de": "Vorverkauf"}, "amt", numeric=True, labeled=True)
DOOR = Field("door", {"en": "At the door", "de": "Abendkasse"}, "amt", numeric=True, labeled=True)
LEFT = Field("left", {"en": "Seats left", "de": "Freie Plätze"}, "count", numeric=True)
DAY = Field("day", {"en": "Day", "de": "Tag"}, "day", numeric=True)
HOST = Field("host", {"en": "Host", "de": "Veranstalter"}, "who")
AGES = Field("ages", {"en": "Ages", "de": "Alter"}, "tag")


def _event_name(r):
    number = f"{r.choice(['', 'Vol. ', 'No. '])}{r.randint(2, 40)}"
    return f"{r.choice(D.EN_EVENTS_A)} {r.choice(D.EN_EVENTS_B)} {number}"


def _event(r, today, taken):
    title = D.unique(_event_name, r, taken)
    advance = D.usd(r, 8, 60)
    return {
        "title": title,
        "title_long": f"{title}: an evening for beginners and regulars",
        "date": D.days_ahead(today, r, 1, 30),
        "time": f"{r.randint(10, 21)}:{r.choice(['00', '15', '30', '45'])}",
        "venue": r.choice(D.EN_VENUES),
        "price": D.Money(advance.amount, "USD"),
        "door": D.Money(advance.amount + r.choice([5, 8, 10]), "USD"),
        "left": r.randint(0, 400),
        "host": D.company(r),
        "ages": r.choice(["All ages", "16+", "18+"]),
    }


def _calendar_event(r, today, taken):
    rec = _event(r, today, taken)
    first = (today.replace(day=1) + D.dt.timedelta(days=32)).replace(day=1)
    rec["date"] = first + D.dt.timedelta(days=r.randint(0, 27))
    rec["day"] = str(rec["date"].day)
    return rec


def _grouped_event(r, today, taken):
    rec = _event(r, today, taken)
    rec["date"] = today + D.dt.timedelta(days=r.randint(1, 4))
    return rec


def _lookalike(r, today, taken):
    """An event in a side list: same shape as a record, never one of them."""
    title = D.unique(_event_name, r, taken)
    day = D.days_ahead(today, r, 1, 30)
    return {"title": title, "price": f"{D.fmt_date(day, 'en')} · {r.choice(D.EN_VENUES)}"}


SKELETON = Skeleton(
    name="wp-events",
    blocks=(
        "skip",
        "header:site",
        "menu:secondary",
        "hero:banner",
        "@content",
        "footer:widgets",
        "layer:cookies",
    ),
    frame="right",
    side=("calendar", "tagcloud"),
    main=("crumbs-inline", "heading", "content", "pager", "rails"),
    above="none",
    rails="below",
    tags="mixed",
    wraps=("site-main",),
    root="page",
    record=RecordForm(
        card_tag="article",
        list_tag="article",
        list_box="div",
        fields_as="dl",
        title_tag="h2",
        list_heading="h2",
        table_box="figure",
    ),
    sprite="inline",
    rail_form="cards-dated",
)


LOOK = Look(
    palette=palette(
        "#7c3aed",
        "#db2777",
        ink="#1f1633",
        muted="#6b6580",
        bg="#faf7ff",
        soft="#f1eafe",
        line="#e7def8",
        radius=16,
        top=("#1f1633", "#d8cdf6"),
        foot=("#1f1633", "#d8cdf6"),
    ),
    categories=("Music", "Talks", "Food & Drink", "Family", "Film", "Markets", "Sport", "Workshops"),
    words=tuple(D.EN_EVENTS_A) + tuple(D.EN_EVENTS_B),
    brands=tuple(D.EN_VENUES),
    swatches=(),
    lookalike=_lookalike,
    skeleton=SKELETON,
    hero_pages=("events/upcoming",),
    filter_pages=("events/by-date", "events/calendar", "events/tickets", "events/upcoming"),
    logo_color="#7c3aed",
    cart=False,
    primary=("add_to_cart", "i-tag"),
    rating_filter=False,
    extra_css="""
.{card} .{pic},.{card} .{photo}{aspect-ratio:16/10;object-fit:cover}
.{btn}{border-radius:999px}
""",
)


PAGES = [
    Page(
        "events/by-date",
        "events",
        "/schedule",
        "en",
        "This week",
        "grouped",
        (EVENT, DATE, TIME, VENUE, PRICE_TEXT),
        _grouped_event,
        count=12,
        group_field="date",
        date_field="date",
        droppable="venue",
        extra=AGES,
        targets=("time", "price"),
    ),
    Page(
        "events/calendar",
        "events",
        "/calendar",
        "en",
        "Calendar",
        "calendar",
        (EVENT, DAY, TIME),
        _calendar_event,
        count=14,
        group_field="day",
        targets=("time",),
    ),
    Page(
        "events/tickets",
        "events",
        "/tickets",
        "en",
        "Tickets",
        "table",
        (EVENT, DATE, VENUE, PRICE_TEXT, LEFT),
        _event,
        count=10,
        swap_columns=("date", "left"),
        date_field="date",
        droppable="venue",
        extra=HOST,
        targets=("price", "left"),
    ),
    Page(
        "events/upcoming",
        "events",
        "/upcoming",
        "en",
        "Coming up",
        "cards",
        (EVENT, DATE, VENUE, PRICE, DOOR),
        _event,
        count=12,
        pair=("price", "door"),
        date_field="date",
        who_field="venue",
        targets=("price", "door"),
        image="plain",
    ),
]
