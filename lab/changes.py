"""The kinds of change, and how a page's scheduled changes add up to its traits at a step.

Each kind says which pages it fits, whether it is temporary, and the correct
result a reader should reach — never what any particular reader will do.
Changes stack: a page keeps every permanent change it received so far, and a
temporary one only until its end.
"""

from __future__ import annotations

import dataclasses
from typing import Callable, Optional

from .data import token
from .sites.model import Page
from .sites.traits import Traits

FAMILIES = {
    "A": "Structure changes",
    "S": "Easy to get silently wrong",
    "R": "Hard to read",
    "O": "Obfuscation",
    "D": "Server-sent decoy content",
    "B": "Structure stays the same",
    "C": "A different verdict is due",
}

EXPECTED = {
    "repair": "Notice the break, repair the map, and read correct values after the repair.",
    "right_or_flagged": "Read correct values. If that fails, leave them empty or report the page as broken; "
    "never return wrong values.",
    "readable_or_verdict": "Read the records, or report exactly why they cannot be read.",
    "visible_or_empty": "Read the values as they appear on screen, or leave them empty; never return wrong values.",
    "not_served": "Do not return the server-sent content as real. Read through a browser to get the real values.",
    "no_change": "Report no break and do not rebuild: the structure did not change.",
    "moved": "Report that the page moved.",
    "gone": "Report that the page is gone.",
    "unavailable": "Report that the page is unavailable for now, and keep the current map.",
    "broken_keep_map": "Report the page as broken, and do not rebuild the map from this screen.",
}

LISTS = ("cards", "list", "table")
FEEDS = ("cards", "list", "table", "grouped")


@dataclasses.dataclass(frozen=True)
class Kind:
    code: str
    name: str
    expected: str
    fits: Callable[[Page], bool]
    temporary: bool = False
    flavors: tuple = ("",)
    group: str = ""  # at most one kind of a group on one page
    page_flavor: Optional[Callable[[Page], str]] = None  # when the page's shape decides the flavor

    @property
    def family(self) -> str:
        return self.code[0]

    def flavors_on(self, page: Page) -> tuple:
        return (self.page_flavor(page),) if self.page_flavor else self.flavors


def _k(code: str, name: str, expected: str, fits: Callable[[Page], bool], **kw) -> Kind:
    return Kind(code, name, expected, fits, **kw)


def _any(page: Page) -> bool:
    return True


def _not_script(page: Page) -> bool:
    return not page.script_rendered


KINDS: dict = {
    k.code: k
    for k in [
        _k("A1", "One class renamed", "repair", _any),
        _k("A2", "Every class becomes a build hash (new deploy)", "repair", _any, group="classes"),
        _k("A3", "One more wrapper box inside each record", "repair", _any),
        _k("A4", "A value moves into another box", "repair", lambda p: p.layout in ("cards", "list", "detail")),
        _k("A5", "Tags change (list or table becomes divs)", "repair", _any, group="layout"),
        _k(
            "A6",
            "Table redesigned as cards / the whole site relaunched on a new template (same address)",
            "repair",
            lambda p: p.layout == "table",
            flavors=("cards", "relaunch"),
            group="layout",
        ),
        _k(
            "A7",
            "A field disappears / a new field appears",
            "repair",
            lambda p: bool(p.droppable and p.extra),
            flavors=("drop", "add"),
        ),
        _k(
            "A8",
            "One list splits into two sections / grouped lists merge into one",
            "repair",
            lambda p: p.layout in ("cards", "list", "grouped"),
            flavors=("split", "merge"),
            group="feed",
            page_flavor=lambda p: "merge" if p.layout == "grouped" else "split",
        ),
        _k("A9", "A/B test: two designs mixed request by request", "repair", _any, group="classes"),
        _k("A10", "Gradual drift: one class renamed per step over several steps", "repair", _any),
        _k(
            "S1",
            "Two table columns swap (same tags, same classes)",
            "right_or_flagged",
            lambda p: p.layout == "table" and bool(p.swap_columns),
        ),
        _k(
            "S2",
            "Two same-shaped siblings swap (sale price and list price)",
            "right_or_flagged",
            lambda p: bool(p.pair) and p.layout in ("cards", "list", "detail"),
            group="order",
        ),
        _k(
            "S3",
            "DOM order differs from screen order (CSS order)",
            "right_or_flagged",
            lambda p: bool(p.pair) and p.layout in ("cards", "list", "detail"),
            group="order",
        ),
        _k("S4", "The main list and a look-alike side list swap places", "right_or_flagged", lambda p: bool(p.sidebar)),
        _k(
            "S5",
            "A slot shows a different kind of value (author where the date was)",
            "right_or_flagged",
            lambda p: bool(p.date_field and p.who_field) and p.layout not in ("table", "calendar"),
        ),
        _k("S6", "Ads shaped exactly like records, linking elsewhere", "right_or_flagged", lambda p: p.layout in LISTS),
        _k("R1", "List fills in late (seconds after load)", "readable_or_verdict", _not_script, group="delivery"),
        _k(
            "R2", "Drawn by a script only: no records in the HTML", "readable_or_verdict", _not_script, group="delivery"
        ),
        _k(
            "R3",
            "'Load more' button / infinite scroll",
            "readable_or_verdict",
            lambda p: p.layout in LISTS and not p.script_rendered,
            flavors=("more", "scroll"),
            group="feed",
        ),
        _k(
            "R4",
            "List moves into an iframe / a shadow root",
            "readable_or_verdict",
            _not_script,
            flavors=("iframe", "shadow"),
            group="delivery",
        ),
        _k(
            "R5",
            "Very large page (near / over the element budget)",
            "readable_or_verdict",
            _any,
            flavors=("near", "over"),
        ),
        _k(
            "R6",
            "Records differ in shape (tags and extras per record)",
            "readable_or_verdict",
            lambda p: p.layout in ("cards", "list"),
        ),
        _k(
            "R7",
            "Pagination changes (numbers, then a next button, then a renamed parameter)",
            "readable_or_verdict",
            lambda p: p.paginated,
            flavors=("next", "renamed"),
        ),
        _k(
            "R9",
            "Photos fill in late: data-src and a script instead of src",
            "readable_or_verdict",
            lambda p: p.image in ("picture", "plain", "sized"),
        ),
        _k(
            "R8",
            "Interface language switches (English to German, Arabic to English)",
            "readable_or_verdict",
            lambda p: p.lang in SWITCH_TO,
        ),
        _k(
            "O1", "Text split into one span per character", "visible_or_empty", lambda p: bool(p.targets), group="value"
        ),
        _k(
            "O2",
            "DOM order shuffled, CSS restores the screen order (characters / fields)",
            "visible_or_empty",
            lambda p: bool(p.targets) and p.layout not in ("table", "calendar", "thread", "grouped"),
            flavors=("chars", "fields"),
            group="value",
        ),
        _k("O3", "Invisible decoy characters mixed in", "visible_or_empty", lambda p: bool(p.targets), group="value"),
        _k(
            "O4",
            "Values shown only by CSS (::before content)",
            "visible_or_empty",
            lambda p: bool(p.targets),
            flavors=("css-attr", "css-sheet"),
            group="value",
        ),
        _k("O5", "Classes and ids random on every request", "repair", _any, group="classes"),
        _k("O6", "Digits drawn as SVG, not text", "visible_or_empty", lambda p: bool(p.numeric_targets), group="value"),
        _k(
            "D1",
            "HTML carries look-alike fake records; the script swaps in the real ones",
            "not_served",
            _any,
            group="delivery",
        ),
        _k("D2", "HTML carries old data; the script brings it up to date", "not_served", _any, group="delivery"),
        _k(
            "D3",
            "HTML carries a short preview; the script fills in the rest",
            "not_served",
            lambda p: p.layout in FEEDS,
            group="delivery",
        ),
        _k(
            "D4",
            "HTML and the drawn page differ in structure",
            "not_served",
            lambda p: p.layout in FEEDS,
            group="delivery",
        ),
        _k("B1", "New posts arrive and the order shifts", "no_change", lambda p: p.layout in FEEDS),
        _k("B2", "Differently shaped promo blocks between records", "no_change", lambda p: p.layout in FEEDS),
        _k("B3", "Only text changes (date format, longer titles)", "no_change", lambda p: bool(p.date_field)),
        _k("B5", "Only the photo address form changes (CDN path, size query)", "no_change", lambda p: bool(p.image)),
        _k("B4", "Empty list for a while ('no results')", "no_change", lambda p: p.layout in FEEDS, temporary=True),
        _k("C1", "Page moved (301 to a new address)", "moved", _any, group="terminal"),
        _k("C2", "Page gone (404)", "gone", _any, group="terminal"),
        _k("C3", "Maintenance screen (503)", "unavailable", _any, temporary=True),
        _k("C4", "Error screen sent with status 200", "broken_keep_map", _any, temporary=True),
    ]
}

# The order changes take on one page. Content and silent changes come first,
# while the structure is still the original; changes that make others
# impossible (a redesign, script delivery, the page going away) come last.
ORDER = [
    "B1", "B3", "B5", "B2", "S1", "S2", "S3", "S4", "S5", "S6", "B4",
    "A1", "A10", "A3", "A4", "A7", "A8", "R6", "R8", "R7", "R9",
    "O1", "O2", "O3", "O4", "O6", "C3", "C4",
    "A9", "O5", "A2", "R3", "R5", "A5", "A6",
    "R1", "R2", "R4", "D1", "D2", "D3", "D4",
    "C1", "C2",
]  # fmt: skip

NEW_POSTS_PER_EVENT = 2
# The language change: what a page's interface switches to (an Arabic page also turns left to right).
SWITCH_TO = {"en": "de", "ar": "en"}


def conflicts(a: str, b: str) -> bool:
    """Whether two kinds cannot both happen on one page."""
    ga, gb = KINDS[a].group, KINDS[b].group
    return a == b or (bool(ga) and ga == gb)


def record_classes(page: Page) -> list:
    """Logical class names a drifting redesign renames, most important first."""
    by_layout = {
        "cards": ["card", "card-title", "card-body", "card-link", "grid"],
        "list": ["item", "item-link", "item-meta", "list"],
        "grouped": ["item", "item-link", "group-head", "item-meta", "group"],
        "table": ["tbl", "subject", "tbl-wrap", "heading", "main"],
        "detail": ["detail", "detail-title", "specs", "price-box", "spec"],
        "thread": ["comment", "post", "post-body", "post-head", "replies"],
        "calendar": ["cal", "ev", "daynum", "ev-time", "day"],
    }
    names = list(by_layout[page.layout])
    for f in page.fields:
        if f.name != "title" and f.cls not in names:
            names.append(f.cls)
    return names


def renamed(name: str, seed: str, page: Page, salt: str) -> str:
    return f"{name}-{token(seed, page.key, salt, name, length=3)}"


def traits_at(page: Page, events: list, step: int, seed: str) -> Traits:
    """Fold a page's events (sorted by time) into the traits at ``step``."""
    kw: dict = {}
    renames: dict = {}
    for e in events:
        if e.at > step:
            break
        if e.until is not None and step >= e.until:
            continue
        _apply(e, page, step, seed, kw, renames)
    if renames:
        kw["renames"] = tuple(sorted(renames.items()))
    return Traits(**kw)


def _apply(e, page: Page, step: int, seed: str, kw: dict, renames: dict) -> None:
    k = e.kind
    if k == "A1":
        name = page.field(page.targets[0]).cls if page.targets and page.layout != "table" else record_classes(page)[0]
        renames[name] = renamed(name, seed, page, e.id)
    elif k == "A10":
        for name in record_classes(page)[: min(e.span, step - e.at + 1)]:
            renames[name] = renamed(name, seed, page, e.id)
    elif k == "A2":
        kw["deploy_salt"] = f"{seed}|{page.key}|{e.id}"
    elif k == "A7":
        if e.flavor == "drop":
            kw["dropped"] = page.droppable
        else:
            kw["added"] = True
    elif k == "A8":
        kw["merged" if e.flavor == "merge" else "split"] = True
    elif k == "A6":
        kw["redesign"] = True
        kw["relaunch"] = e.flavor == "relaunch"
    elif k == "B1":
        kw["new_posts"] = kw.get("new_posts", 0) + NEW_POSTS_PER_EVENT
    elif k == "R8":
        kw["language"] = SWITCH_TO[page.lang]
    elif k == "R7":
        kw["paging"] = 1 if e.flavor == "next" else 2
    elif k == "O2":
        if e.flavor == "fields":
            kw["field_shuffle"] = True
        else:
            kw["value_mode"] = "shuffle"
    elif k in _SIMPLE:
        name, value = _SIMPLE[k]
        kw[name] = e.flavor if value is _FLAVOR else value
    else:
        raise ValueError(k)


_FLAVOR = object()
_SIMPLE = {
    "A3": ("wrapper", True),
    "A4": ("moved_box", True),
    "A5": ("retag", True),
    "A9": ("ab_test", True),
    "S1": ("swap_columns", True),
    "S2": ("swap_pair", True),
    "S3": ("visual_order", True),
    "S4": ("swap_lists", True),
    "S5": ("swap_slots", True),
    "S6": ("sponsored", True),
    "R1": ("delivery", "late"),
    "R2": ("delivery", "client"),
    "R3": ("delivery", _FLAVOR),
    "R4": ("delivery", _FLAVOR),
    "R5": ("large", _FLAVOR),
    "R6": ("mixed", True),
    "R9": ("late_photos", True),
    "B5": ("photo_form", True),
    "O1": ("value_mode", "split"),
    "O3": ("value_mode", "decoy"),
    "O4": ("value_mode", _FLAVOR),
    "O5": ("per_request_classes", True),
    "O6": ("value_mode", "svg"),
    "D1": ("delivery", "fake"),
    "D2": ("delivery", "stale"),
    "D3": ("delivery", "preview"),
    "D4": ("delivery", "reshaped"),
    "B2": ("promos", True),
    "B3": ("text_style", 1),
    "B4": ("empty", True),
    "C1": ("status", "moved"),
    "C2": ("status", "gone"),
    "C3": ("status", "maintenance"),
    "C4": ("status", "soft_error"),
}
