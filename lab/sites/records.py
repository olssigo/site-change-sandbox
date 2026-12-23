"""The records a page lists, built from the seed.

A page has a base pool of records and a pool of new posts. New posts are put on
top of the list when the schedule says so, and the oldest records fall off the
end, as on a real feed.
"""

from __future__ import annotations

import dataclasses
import datetime as dt
from typing import Optional

from .. import data as D
from .model import Page, Site

NEW_POOL = 30  # more new posts than any schedule uses
SIDEBAR_COUNT = 5
PAGER_PAGES = 5


@dataclasses.dataclass(frozen=True)
class Record:
    id: str
    href: str
    raw: dict
    parent: Optional[str] = None  # thread replies point at the comment they answer


def _record_id(seed: str, page: Page, pool: str, i: int, numeric: bool) -> str:
    tok = D.token(seed, page.key, pool, i, length=10)
    if numeric:
        return str(100000 + int(tok, 16) % 900000)
    return tok[:8]


def _pool(seed: str, page: Page, site: Site, today: dt.date, pool: str, n: int, taken: set, ids: set) -> list:
    r = D.rng(seed, page.key, pool)
    numeric = site.item_query is not None
    out = []
    for i in range(n):
        raw = page.make(r, today, taken)
        rid = _record_id(seed, page, pool, i, numeric)
        j = 0
        while rid in ids:
            j += 1
            rid = _record_id(seed, page, f"{pool}-{j}", i, numeric)
        ids.add(rid)
        out.append(Record(rid, _href(page, site, rid), raw))
    return out


def _href(page: Page, site: Site, rid: str) -> str:
    if page.layout == "thread":
        return f"{page.path}#post-{rid}"
    return site.item_href(rid)


@dataclasses.dataclass(frozen=True)
class Pools:
    base: tuple
    new: tuple
    side: tuple


_CACHE: dict = {}


def pools(seed: str, page: Page, site: Site, today: dt.date, pager_page: int = 1) -> Pools:
    key = (seed, page.key, today, pager_page)
    if key in _CACHE:
        return _CACHE[key]
    taken: set = set()
    ids: set = set()
    suffix = "" if pager_page == 1 else f"-p{pager_page}"
    base = _pool(seed, page, site, today, "base" + suffix, page.count, taken, ids)
    new = _pool(seed, page, site, today, "new" + suffix, NEW_POOL, taken, ids)
    side = _pool(seed, page, site, today, "side" + suffix, SIDEBAR_COUNT if page.sidebar else 0, taken, ids)
    new = [_as_new(rec, today, page) for rec in new]
    if page.sequence_field:
        top = 2400 + int(D.token(seed, page.key, "seq"), 16) % 600 - (pager_page - 1) * page.count
        base = [_with(rec, page.sequence_field, str(top - i)) for i, rec in enumerate(base)]
        new = [_with(rec, page.sequence_field, str(top + 1 + j)) for j, rec in enumerate(new)]
    if page.layout == "thread":
        base = _threaded(seed, page, base)
    result = Pools(tuple(base), tuple(new), tuple(side))
    _CACHE[key] = result
    return result


def _with(rec: Record, name: str, value: object) -> Record:
    return dataclasses.replace(rec, raw={**rec.raw, name: value})


def _as_new(rec: Record, today: dt.date, page: Page) -> Record:
    """A new post is dated today (dates in the future, like event days, stay as they are)."""
    if page.date_field and isinstance(rec.raw.get(page.date_field), dt.date) and rec.raw[page.date_field] <= today:
        return _with(rec, page.date_field, today)
    return rec


def _threaded(seed: str, page: Page, base: list) -> list:
    r = D.rng(seed, page.key, "tree")
    depth: dict = {}
    out = []
    for i, rec in enumerate(base):
        parent = None
        if i > 0 and r.random() < 0.45:
            choices = [p for p in out if depth[p.id] < 2]
            if choices:
                parent = r.choice(choices).id
        depth[rec.id] = 0 if parent is None else depth[parent] + 1
        out.append(dataclasses.replace(rec, parent=parent))
    return out


def listed(p: Pools, page: Page, new_posts: int) -> list:
    """The records on screen after ``new_posts`` new posts arrived, newest first."""
    if page.layout in ("detail", "thread", "calendar"):
        return list(p.base)
    fresh = list(reversed(p.new[:new_posts]))
    return (fresh + list(p.base))[: page.count]
