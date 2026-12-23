"""The schedule: which change happens on which page, and when.

The schedule is built from the settings alone, so the same settings always give
the same schedule, and changing an interval rebuilds it under the same rules:

* every kind of change lands on several different pages (``pages_per_kind``,
  at least two), never twice on one page, and only where it fits;
* on one page, changes are at least ``change_every_minutes`` apart (the gradual
  change spans ``gradual_steps`` steps; the gap counts from its last step), and
  the return to normal after a temporary change counts as a change too;
* pages are staggered so that something changes somewhere every few minutes;
* the control pages only ever get new posts.

The changelog and the truth come only from here.
"""

from __future__ import annotations

import dataclasses
import random
from typing import Optional

from . import changes as ch
from .config import Config
from .data import rng
from .engine import moved_path
from .sites import PAGE_BY_KEY, PAGES
from .sites.model import Page
from .sites.traits import Traits

ATTEMPTS = 200


@dataclasses.dataclass(frozen=True)
class Event:
    id: str
    kind: str
    page: str
    at: int  # the step (minute) the change starts
    until: Optional[int] = None  # temporary changes end at this step
    span: int = 1  # steps the change takes (the gradual change takes several)
    flavor: str = ""

    @property
    def last_step(self) -> int:
        return self.at + self.span - 1


class Schedule:
    def __init__(self, config: Config, events: tuple) -> None:
        self.config = config
        self.events = events
        self._by_page: dict = {p.key: [] for p in PAGES}
        for e in events:
            self._by_page[e.page].append(e)

    def for_page(self, key: str) -> list:
        return list(self._by_page[key])

    def traits(self, page: Page, step: int) -> Traits:
        return ch.traits_at(page, self._by_page[page.key], step, self.config.seed)

    def changelog(self) -> list:
        """Every change and every return to normal, in time order."""
        c = self.config
        out = []
        for e in self.events:
            page = PAGE_BY_KEY[e.page]
            kind = ch.KINDS[e.kind]
            base = {
                "id": e.id,
                "page": e.page,
                "site": page.site,
                "url": f"http://{c.host}:{c.site_ports[page.site]}{page.path}",
                "kind": e.kind,
                "family": kind.family,
                "family_name": ch.FAMILIES[kind.family],
                "change": kind.name,
                "flavor": e.flavor,
                "lasting": "temporary" if kind.temporary else "permanent",
                "until": e.until,
                "steps": list(range(e.at, e.last_step + 1)),
                "expected": kind.expected,
                "expected_text": ch.EXPECTED[kind.expected],
            }
            if e.kind == "C1":
                base["moved_to"] = f"http://{c.host}:{c.site_ports[page.site]}{moved_path(page)}"
            out.append({"event": "change", "at": e.at, **base})
            if e.until is not None:
                out.append({"event": "restore", "at": e.until, **base})
        out.sort(key=lambda x: (x["at"], x["event"] != "restore", x["id"]))
        return out


def build(config: Config) -> Schedule:
    best: Optional[tuple] = None
    for attempt in range(ATTEMPTS):
        events = _attempt(config, rng(config.seed, "schedule", config.change_every_minutes, attempt))
        if events is None:
            continue
        gap = _largest_gap(events)
        if best is None or gap < best[0]:
            best = (gap, events)
        if gap <= config.change_every_minutes:
            break
    if best is None:
        raise ValueError("no schedule fits these settings; try a shorter interval or fewer pages per kind")
    return Schedule(config, best[1])


def _largest_gap(events: tuple) -> int:
    minutes = sorted({e.at for e in events})
    return max((b - a for a, b in zip(minutes, minutes[1:], strict=False)), default=0)


def _occupancy(kind: str, config: Config) -> int:
    """Minutes a change keeps a page busy before the next change may start."""
    if kind == "A10":
        return config.gradual_steps - 1 + config.change_every_minutes
    if ch.KINDS[kind].temporary:
        return config.temporary_minutes + config.change_every_minutes
    return config.change_every_minutes


def _attempt(config: Config, r: random.Random) -> Optional[tuple]:
    pages = [p for p in PAGES if not p.control]
    window = config.run_minutes - config.first_change_minute
    assigned: dict = {p.key: [] for p in pages}
    order = sorted(ch.KINDS, key=lambda k: (sum(ch.KINDS[k].fits(p) for p in pages), r.random()))
    for kind in order:
        fits = [p for p in pages if ch.KINDS[kind].fits(p) and not any(ch.conflicts(kind, k) for k in assigned[p.key])]
        fits.sort(key=lambda p: (_load(assigned[p.key], config), r.random()))
        chosen = _choose(ch.KINDS[kind], fits, config.pages_per_kind)
        if len(chosen) < 2:
            return None
        for p in chosen:
            assigned[p.key].append(kind)
    _trim(assigned, config, window)
    if any(_load(kinds, config) > window for kinds in assigned.values()):
        return None

    flavor_count: dict = {}
    timed = []
    for key in sorted(assigned, key=lambda k: [p.key for p in pages].index(k)):
        kinds = sorted(assigned[key], key=ch.ORDER.index)
        busy = [_occupancy(k, config) for k in kinds]
        slack = window - sum(busy)
        cuts = sorted(r.randint(0, slack) for _ in range(len(kinds)))
        gaps = [cuts[0]] + [b - a for a, b in zip(cuts, cuts[1:], strict=False)]
        t = config.first_change_minute
        for kind, gap, occupied in zip(kinds, gaps, busy, strict=True):
            t += gap
            n = flavor_count.get(kind, 0)
            flavor_count[kind] = n + 1
            flavors = ch.KINDS[kind].flavors_on(PAGE_BY_KEY[key])
            timed.append(
                (
                    t,
                    key,
                    kind,
                    t + config.temporary_minutes if ch.KINDS[kind].temporary else None,
                    config.gradual_steps if kind == "A10" else 1,
                    flavors[n % len(flavors)],
                )
            )
            t += occupied
    controls = [p for p in PAGES if p.control]
    for i, p in enumerate(controls):
        t = config.first_change_minute + (i * config.change_every_minutes) % config.control_every_minutes
        while t < config.run_minutes:
            timed.append((t, p.key, "B1", None, 1, ""))
            t += max(config.control_every_minutes, config.change_every_minutes)
    timed.sort(key=lambda x: (x[0], x[1], x[2]))
    return tuple(
        Event(f"e{i + 1:03d}", kind, key, at, until, span, flavor)
        for i, (at, key, kind, until, span, flavor) in enumerate(timed)
    )


def _load(kinds: list, config: Config) -> int:
    return sum(_occupancy(k, config) for k in kinds)


def _choose(kind: ch.Kind, fits: list, count: int) -> list:
    """The first `count` fitting pages; when the page decides the flavor, every flavor gets a page first."""
    if kind.page_flavor is None:
        return fits[:count]
    chosen: list = []
    for flavor in kind.flavors:
        first = next((p for p in fits if kind.page_flavor(p) == flavor), None)
        if first is not None and len(chosen) < count:
            chosen.append(first)
    chosen += [p for p in fits if p not in chosen][: count - len(chosen)]
    return sorted(chosen, key=fits.index)


def _trim(assigned: dict, config: Config, window: int) -> None:
    """Drop extra copies of kinds (never below two pages) from pages that are too busy."""
    counts: dict = {}
    for kinds in assigned.values():
        for k in kinds:
            counts[k] = counts.get(k, 0) + 1
    for kinds in assigned.values():
        while _load(kinds, config) > window:
            spare = [k for k in kinds if counts[k] > 2]
            if not spare:
                break
            drop = max(spare, key=lambda k: (counts[k], ch.ORDER.index(k)))
            kinds.remove(drop)
            counts[drop] -= 1
