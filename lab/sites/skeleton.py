"""How a site builds the page around its records.

Every page of a site shares one skeleton, the way a real site shares one
template: which blocks it has and in what order, the shape of each block, the
columns around the main area, the tags it writes (landmark tags or divs with
ids), the boxes the list sits in, and how a record is put together. Two sites
never share a skeleton.
"""

from __future__ import annotations

import dataclasses
from typing import Optional


@dataclasses.dataclass(frozen=True)
class RecordForm:
    """How one site puts a record together (on top of the page's layout: cards, list, table)."""

    card_tag: str = "div"  # the root of a card: div, article or li
    card_list: str = "div"  # the box around the cards: div, ul or section
    photo_first: bool = True  # the photo before the title (or after the text)
    link_all: bool = False  # one link around the whole card (or around the photo and the title)
    group_text: bool = False  # the title and the fields in one text box
    list_tag: str = "li"  # the root of a list record: li or article
    list_box: str = "ul"  # the box around list records: ul, ol or div
    fields_as: str = "spans"  # the fields of a card or list record: spans in a box, a list (ul, an li each)
    #   rows (a line each with an icon before the value), dl (each field's name and value) or cells (the
    #   same as a small table: a th and a td a row)
    title_tag: str = "h3"  # the heading around a card's title
    list_heading: str = ""  # the heading around a list record's title (none: the bare link)
    list_shape: str = "row"  # a list record as a row (photo | text | buttons) or a stack (a title bar over
    #   the photo, the fields and the buttons)
    table_box: str = "div"  # the box around a table: div, or figure (with what it shows in a figcaption)
    caption: bool = False  # tables carry a caption
    colgroup: bool = False  # tables carry a colgroup


@dataclasses.dataclass(frozen=True)
class Skeleton:
    """The blocks of a page and how they are built.

    A block is named ``"block"`` or ``"block:form"``; ``"@content"`` stands for the
    row with the side column(s) and the main area.
    """

    name: str
    blocks: tuple  # the body, top to bottom
    frame: str = "left"  # around the main area: single, left, right, both or table (the old way)
    side: tuple = ("filters",)  # side blocks, stacked (frame "both": the first on the left, the rest on the right)
    main: tuple = ("heading", "above", "content", "pager", "rails")  # the main area, top to bottom
    above: str = "sort"  # above the list: sort, tabs, count, chips, summary, tools or none
    below: str = "pager"  # below the list: pager, or pager-search (a board's search form under the pages)
    rails: str = "below"  # where the look-alike lists sit: below, above (before the list), side or foot
    tags: str = "semantic"  # semantic (header, nav, main, aside, footer), div (ids only) or mixed
    wraps: tuple = ()  # boxes around the inside of the main area, outermost first
    record: RecordForm = RecordForm()
    root: Optional[str] = None  # id of one box around the whole body (an app's mount point, a site's #wrap)
    table_paths: tuple = ()  # pages under these paths are laid out the old way: the whole page in one table
    sprite: str = "start"  # the icon sprite: start or end of the body, end of the root box, "file" (not in the page)
    #   or "inline" (no sprite: every icon is written out in its own svg)
    # How the look-alike lists are drawn: tiles, cards, links or strip; "-dated" tiles and cards show a day
    # (a story's, an event's) where the others show a price.
    rail_form: str = "tiles"

    def form(self, block: str) -> Optional[str]:
        """The form a block takes, '' for its plain form, None when the page has no such block."""
        for b in self.blocks:
            name, _, form = b.partition(":")
            if name == block:
                return form
        return None

    def has(self, block: str) -> bool:
        return self.form(block) is not None

    def names(self) -> tuple:
        return tuple(b.partition(":")[0] for b in self.blocks)


def relaunch(sk: Skeleton) -> Skeleton:
    """The site after a relaunch (A6): the same brand on a new platform's template.

    One compact header row, the menu moved into a panel at the end of the page, a
    single column of cards, the look-alike lists above the footer; landmark tags
    where the old site wrote divs and the other way round. Built only of blocks
    every site has words for. The records and their values stay what they were.
    """
    return Skeleton(
        name=f"{sk.name}-relaunch",
        blocks=("skip", "header", "@content", "rails", "footer", "menu:panel"),
        frame="single",
        side=(),
        main=("crumbs-inline", "heading", "content", "pager"),
        above="none",
        rails="foot",
        tags="div" if sk.tags == "semantic" else "semantic",
        record=RecordForm(card_tag="section", card_list="div", photo_first=False),
        root=None if sk.root else "platform",
        sprite=sk.sprite,
    )


def classic(side: str = "filters") -> Skeleton:
    """The one template every site used before skeletons: kept to check the frame draws the same bytes."""
    return Skeleton(
        name="classic",
        blocks=(
            "skip",
            "topbar",
            "header",
            "menu",
            "notice",
            "crumbs",
            "hero",
            "@content",
            "trending",
            "newsletter",
            "footer",
            "cookie",
            "chat",
        ),
        side=(side,),
    )
