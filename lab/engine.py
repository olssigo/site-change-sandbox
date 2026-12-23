"""The lab as pure functions: (site, path, query, step, request number) -> response, and the truth.

Nothing here keeps state between calls. The server owns the clock and counts
requests; this module only turns those numbers into bytes.
"""

from __future__ import annotations

import dataclasses
import urllib.parse
from typing import Callable, Optional

from . import data as D
from . import images
from .config import Config
from .html import Classes, el, esc
from .sites import LOOKS, PAGE_BY_KEY, PAGES, SITE_BY_NAME
from .sites.model import Page
from .sites import frame as F
from .sites.render import UI, View, chrome, real_simple_page
from .sites.traits import Traits

MOVED_PREFIX = "/v2"
D_DELIVERY = ("fake", "stale", "preview", "reshaped")


@dataclasses.dataclass(frozen=True)
class Response:
    status: int
    headers: dict
    body: bytes

    @property
    def text(self) -> str:
        return self.body.decode("utf-8")


def moved_path(page: Page) -> str:
    return MOVED_PREFIX + page.path


class Lab:
    """Draws every page of every site, and says what is on each one.

    ``traits_at`` decides what a page looks like at a step; by default it comes
    from the schedule built from the settings.
    """

    def __init__(self, config: Config, traits_at: Optional[Callable[[Page, int], Traits]] = None) -> None:
        self.config = config
        self.schedule = None
        if traits_at is None:
            from .schedule import build

            self.schedule = build(config)
            traits_at = self.schedule.traits
        self._traits_at = traits_at

    # --- inputs -------------------------------------------------------------

    def traits(self, page: Page, step: int) -> Traits:
        return self._traits_at(page, step)

    def clamp(self, step: int) -> int:
        return max(0, min(self.config.last_step, step))

    def late_ms(self, page: Page) -> int:
        low, high = self.config.late_render_seconds
        frac = int(D.token(page.key, "late"), 16) / 16**6
        return int(round((low + (high - low) * frac) * 1000))

    def view(self, page: Page, step: int, variant: int = 0, pager_page: int = 1) -> View:
        c = self.config
        return View(
            site=SITE_BY_NAME[page.site],
            page=page,
            traits=self.traits(page, step),
            step=step,
            variant=variant,
            seed=c.seed,
            today=c.today,
            first_batch=c.first_batch,
            late_ms=self.late_ms(page),
            large_target=c.large_page_elements,
            pager_page=pager_page,
        )

    @staticmethod
    def variant_for(traits: Traits, request_no: int) -> int:
        if traits.per_request_classes:
            return request_no
        if traits.ab_test:
            return request_no % 2
        return 0

    def partial_path(self, page: Page) -> str:
        return f"/partials{page.path}"

    # --- responses ------------------------------------------------------------

    def get(self, site: str, path: str, query: dict, request_no: int, step: int) -> Response:
        """Answer one GET. ``step`` is the clock; ``?step=`` in the query wins over it."""
        if "step" in query:
            try:
                step = int(query["step"])
            except ValueError:
                pass
        step = self.clamp(step)
        explicit_variant: Optional[int] = None
        if "variant" in query:
            try:
                explicit_variant = max(0, int(query["variant"]))
            except ValueError:
                pass
        s = SITE_BY_NAME[site]
        if path == "/robots.txt":
            return self._plain(200, "User-agent: *\nAllow: /\n", step, 0)
        if path == "/":
            return self._html(200, self.home(site), step, 0)
        if path.startswith(("/static/", "/cdn/")) or path == "/favicon.svg":
            found = images.resolve(self.config.seed, path, query)
            if found is None:
                return self._html(404, self.not_found(site), step, 0)
            headers = self._headers(found[0], step, 0)
            headers["Cache-Control"] = "public, max-age=3600"
            return Response(200, headers, found[1])
        for prefix in ("/partials", "/embed"):
            if path.startswith(prefix + "/"):
                page = self._page_at(site, path[len(prefix) :])
                if page is None:
                    break
                t = self.traits(page, step)
                variant = explicit_variant if explicit_variant is not None else self.variant_for(t, request_no)
                v = self.view(page, step, variant, self._pager_page(query, t))
                body = (
                    F.icon_file(v, v.region(part=query.get("part", "all")))
                    if prefix == "/partials"
                    else v.embed_document()
                )
                return self._html(200, body, step, variant)
        for page in (p for p in PAGES if p.site == site):
            t = self.traits(page, step)
            variant = explicit_variant if explicit_variant is not None else self.variant_for(t, request_no)
            if path == page.path:
                if t.status == "moved":
                    target = moved_path(page) + (("?" + urllib.parse.urlencode(query)) if query else "")
                    return self._redirect(target, step, variant)
                return self._page(page, t, step, variant, query)
            if path == moved_path(page) and t.status == "moved":
                return self._page(page, t, step, variant, query)
        if path.startswith(s.item_prefix) or path == "/ads/click" or path == "/membership" or path.startswith("/c/"):
            return self._html(200, self.stub(site, path, query), step, 0)
        return self._html(404, self.not_found(site), step, 0)

    def _pager_page(self, query: dict, t: Traits) -> int:
        raw = query.get("p" if t.paging >= 2 else "page", "1")
        try:
            return max(1, min(5, int(raw)))
        except ValueError:
            return 1

    def _page_at(self, site: str, path: str) -> Optional[Page]:
        for page in PAGES:
            if page.site == site and path in (page.path, moved_path(page)):
                return page
        return None

    def _page(self, page: Page, t: Traits, step: int, variant: int, query: dict) -> Response:
        if t.status == "gone":
            return self._html(404, self.not_found(page.site), step, variant)
        if t.status == "maintenance":
            res = self._html(503, self.maintenance(page.site), step, variant)
            res.headers["Retry-After"] = str(self.config.temporary_minutes * 60)
            return res
        if t.status == "soft_error":
            return self._html(200, self.not_found(page.site), step, variant)
        v = self.view(page, step, variant, self._pager_page(query, t) if page.paginated else 1)
        return self._html(200, v.document(self.nav(page.site)), step, variant)

    def _headers(self, content_type: str, step: int, variant: int) -> dict:
        return {
            "Content-Type": content_type,
            "Cache-Control": "no-store",
            "X-Lab-Step": str(step),
            "X-Lab-Variant": str(variant),
        }

    def _html(self, status: int, body: str, step: int, variant: int) -> Response:
        return Response(status, self._headers("text/html; charset=utf-8", step, variant), body.encode("utf-8"))

    def _plain(self, status: int, body: str, step: int, variant: int) -> Response:
        return Response(status, self._headers("text/plain; charset=utf-8", step, variant), body.encode("utf-8"))

    def _redirect(self, location: str, step: int, variant: int) -> Response:
        headers = self._headers("text/html; charset=utf-8", step, variant)
        headers["Location"] = location
        return Response(301, headers, f'<!doctype html>\n<a href="{esc(location)}">Moved</a>'.encode("utf-8"))

    # --- simple pages -------------------------------------------------------------

    def nav(self, site: str) -> list:
        return [(p.path, p.heading) for p in PAGES if p.site == site]

    def _simple(self, site: str, title: str, inner: str, path: str = "/", nav: bool = True) -> str:
        """A page without records, in the site's own frame."""
        s = SITE_BY_NAME[site]
        if site in LOOKS:
            return real_simple_page(s, LOOKS[site], s.lang, self.config.seed, title, path, inner, self.config.today)
        c = Classes()
        body = el("main", c("main"), el("h1", c("heading"), esc(title)) + inner)
        return chrome(s, s.lang, title, body, c, self.nav(site) if nav else [], UI[s.lang])

    def home(self, site: str) -> str:
        s = SITE_BY_NAME[site]
        items = "".join(el("li", None, el("a", None, esc(text), href=href)) for href, text in self.nav(site))
        if site in LOOKS:
            return self._simple(site, s.brand, el("ul", None, items))
        c = Classes()
        body = el("main", c("main"), el("h1", c("heading"), esc(s.brand)) + el("ul", None, items))
        return chrome(s, s.lang, UI[s.lang]["home"], body, c, self.nav(site), UI[s.lang])

    def stub(self, site: str, path: str, query: dict) -> str:
        s = SITE_BY_NAME[site]
        ref = query.get(s.item_query, "") if s.item_query else path.rsplit("/", 1)[-1]
        if site in LOOKS:
            return self._simple(site, f"{s.brand} — {ref}", "", path)
        c = Classes()
        body = el("main", c("main"), el("h1", c("heading"), esc(f"{s.brand} — {ref}")))
        return chrome(s, s.lang, ref or s.brand, body, c, self.nav(site), UI[s.lang])

    def not_found(self, site: str) -> str:
        ui = UI[SITE_BY_NAME[site].lang]
        return self._simple(site, ui["not_found"], el("p", None, esc(ui["not_found_body"])), "/404")

    def maintenance(self, site: str) -> str:
        ui = UI[SITE_BY_NAME[site].lang]
        return self._simple(site, ui["maintenance"], el("p", None, esc(ui["maintenance_body"])), "/503", nav=False)

    # --- truth ----------------------------------------------------------------------

    def truth(self, page_key: str, step: int, n: int = 1) -> dict:
        """The records on screen for a page at a step, after any script has run."""
        page = PAGE_BY_KEY[page_key]
        step = self.clamp(step)
        t = self.traits(page, step)
        v = self.view(page, step, 0, n if page.paginated else 1)
        status = {"moved": "moved", "gone": "gone", "maintenance": "unavailable", "soft_error": "error_page"}.get(
            t.status or "", "ok"
        )
        if status == "ok" and t.empty:
            status = "empty"
        port = self.config.site_ports[page.site]
        path = moved_path(page) if t.status == "moved" else page.path
        shows_records = status in ("ok", "moved")
        records = [self._record(v, s) for s in v.records] if shows_records else []
        waits = shows_records and t.delivery in ("more", "scroll")
        served = v.served_records() if shows_records and t.delivery in D_DELIVERY else None
        return {
            "page": page.key,
            "site": page.site,
            "step": step,
            "pager_page": n,
            "url": f"http://{self.config.host}:{port}{path}",
            "status": status,
            "fields": v.field_names + (["image"] if v.has_image else []),
            "scopes": {**v.field_scopes, **({"image": "record"} if v.has_image else {})},
            "records": records,
            # Records the page fetches only after a click or a scroll: not on the first screen.
            "later": [s.record.id for s in v.records[self.config.first_batch :]] if waits else [],
            "not_records": [self._record(v, s) for s in v.ads()] if shows_records and t.sponsored else [],
            "served": [self._record(v, s) for s in served] if served is not None else None,
            # Letters with marks are sent decomposed: the values are the bytes on screen.
            **({"normalization": "NFD"} if page.nfd else {}),
        }

    @staticmethod
    def _record(v: View, s) -> dict:
        values = dict(s.texts)
        if v.has_image:
            values["image"] = v.image_path(s)  # an address, not text: the photo the record shows
        return {"id": s.record.id, "href": s.record.href, "title": s.texts["title"], "values": values}
