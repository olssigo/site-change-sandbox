"""The knobs a change turns on a page.

The renderer reads only this object; :mod:`lab.changes` decides which knobs are
on at a given step. All defaults together are the page as it looks at step 0.
"""

from __future__ import annotations

import dataclasses
from typing import Optional


@dataclasses.dataclass(frozen=True)
class Traits:
    # Content that changes while the structure stays.
    new_posts: int = 0  # new posts on top of the list
    text_style: int = 0  # 1: other date format and longer titles
    promos: bool = False  # differently shaped promo blocks between records
    empty: bool = False  # the list is empty for a while
    # Changes that move values without changing tags or classes.
    swap_columns: bool = False  # two table columns trade places
    swap_pair: bool = False  # two same-shaped siblings trade places
    visual_order: bool = False  # DOM order differs from what CSS shows
    swap_lists: bool = False  # the main list and the side list trade places
    swap_slots: bool = False  # the date slot shows the author and the other way round
    sponsored: bool = False  # ads shaped exactly like records
    # Structure.
    renames: tuple = ()  # (logical class, written class) pairs
    deploy_salt: Optional[str] = None  # every class becomes a build hash
    wrapper: bool = False  # one more box inside each record
    moved_box: bool = False  # a value moves into another box
    retag: bool = False  # ul/li, table, dl and ol become divs (or the other way)
    redesign: bool = False  # a table becomes cards
    relaunch: bool = False  # the whole page moves to a new template (with the table turned into cards)
    dropped: Optional[str] = None  # a field is gone
    added: bool = False  # a new field appears
    split: bool = False  # one list becomes two sections
    merged: bool = False  # grouped lists become one list
    ab_test: bool = False  # two designs, chosen per request
    # Reading.
    delivery: str = "inline"  # inline, late, client, more, scroll, iframe, shadow, fake, stale, preview, reshaped
    large: Optional[str] = None  # near or over the element budget
    mixed: bool = False  # records differ in tags and extras
    paging: int = 0  # 0 page numbers, 1 next button, 2 renamed query parameter
    language: Optional[str] = None  # the interface switches language
    late_photos: bool = False  # photos carry data-src (no src) and a script fills them in
    # Content.
    photo_form: bool = False  # photo addresses take another common form (same markup)
    # Obfuscation.
    value_mode: Optional[str] = None  # split, shuffle, decoy, css-attr, css-sheet, svg
    field_shuffle: bool = False  # fields in shuffled DOM order, placed by CSS grid
    per_request_classes: bool = False  # classes and ids change on every request
    # Response status.
    status: Optional[str] = None  # moved, gone, maintenance, soft_error
