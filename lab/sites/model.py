"""What a site and a page are: the data each site module fills in."""

from __future__ import annotations

import dataclasses
import datetime as dt
import random
from typing import Callable, Optional

# A record maker returns one record's raw values: "title", "title_long" and one
# entry per field. Values are strings, ints, dates or data.Money / data.Area.
Maker = Callable[[random.Random, dt.date, set], dict]


@dataclasses.dataclass(frozen=True)
class Field:
    name: str
    labels: dict  # language -> label
    cls: str  # logical class name, see html.Classes
    numeric: bool = False  # digits that can be drawn as an image
    labeled: bool = False  # cards and lists show the label next to the value

    def label(self, lang: str) -> str:
        return self.labels.get(lang) or self.labels["en"]


@dataclasses.dataclass(frozen=True)
class Site:
    name: str
    brand: str
    lang: str
    tagline: str
    item_prefix: str  # links to records start with this
    item_query: Optional[str] = None  # the record id travels in this query parameter instead of the path
    style: str = "plain"  # how the site writes class names (see lab.styles)

    def item_href(self, record_id: str) -> str:
        if self.item_query:
            return f"{self.item_prefix}?{self.item_query}={record_id}"
        return f"{self.item_prefix}{record_id}"


@dataclasses.dataclass(frozen=True)
class Page:
    key: str
    site: str
    path: str
    lang: str
    heading: str
    layout: str  # table, cards, list, grouped, detail, thread, calendar
    fields: tuple  # Field, title first
    make: Maker
    count: int = 12
    pair: Optional[tuple] = None  # two values of the same form, side by side (sale and list price)
    swap_columns: Optional[tuple] = None  # two table columns that a redesign may swap
    date_field: Optional[str] = None
    who_field: Optional[str] = None
    group_field: Optional[str] = None  # grouped and calendar pages: records sit under a heading with this value
    sidebar: Optional[str] = None  # heading of a similar list next to the main one
    main_heading: Optional[str] = None  # heading over the main list when a sidebar exists
    paginated: bool = False
    droppable: Optional[str] = None  # a field a redesign may remove
    extra: Optional[Field] = None  # a field a redesign may add
    targets: tuple = ()  # fields whose text the obfuscation changes
    script_rendered: bool = False  # the list is drawn by a script from the first step
    control: bool = False  # only new posts, never a structural change
    sequence_field: Optional[str] = None  # a running number: newer posts get higher numbers
    image: Optional[str] = None  # how each record shows its photo: picture, lazy or sized (None: no photo)
    map: bool = False  # a map of the area beside the list
    nfd: bool = False  # letters with marks are sent decomposed (Unicode NFD), as some real sites do

    @property
    def field_names(self) -> tuple:
        return tuple(f.name for f in self.fields)

    def field(self, name: str) -> Field:
        for f in self.fields:
            if f.name == name:
                return f
        if self.extra is not None and self.extra.name == name:
            return self.extra
        raise KeyError(name)

    @property
    def numeric_targets(self) -> tuple:
        return tuple(name for name in self.targets if self.field(name).numeric)
