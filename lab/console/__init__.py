"""The console: a status screen, the changelog, the truth, and the start and reset buttons.

Its data comes out as JSON first (``/state.json``, ``/changelog.json``, ``/truth``);
the status screen only draws that JSON.
"""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path
from typing import Callable, Optional

from ..changes import FAMILIES
from ..clock import STEP_SECONDS, Clock
from ..engine import Lab, Response, moved_path
from ..html import el, esc
from ..sites import PAGE_BY_KEY, PAGES, SITE_BY_NAME

STATIC = Path(__file__).resolve().parent / "static"
ASSETS = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/console.js": ("console.js", "text/javascript; charset=utf-8"),
    "/console.css": ("console.css", "text/css; charset=utf-8"),
}


def _iso(ts: Optional[float]) -> Optional[str]:
    if ts is None:
        return None
    return dt.datetime.fromtimestamp(ts, dt.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


class Console:
    def __init__(self, lab: Lab, clock: Clock, counters, site_base: Optional[Callable[[str], str]] = None) -> None:
        self.lab = lab
        self.clock = clock
        self.counters = counters
        c = lab.config
        self.site_base = site_base or (lambda site: f"http://{c.host}:{c.site_ports[site]}")
        self.log = lab.schedule.changelog() if lab.schedule is not None else []
        self._by_page: dict = {p.key: [x for x in self.log if x["page"] == p.key] for p in PAGES}

    # --- routing ----------------------------------------------------------------

    def respond(self, method: str, path: str, query: dict, body: bytes) -> Response:
        if path in ("/start", "/reset"):
            if method != "POST":
                return self._text(405, "use POST\n", {"Allow": "POST"})
            if path == "/start":
                self.clock.start()
            else:
                self.clock.reset()
                self.counters.reset()
            return self._json(self.clock_state())
        if method != "GET":
            return self._text(405, "GET only\n", {"Allow": "GET, HEAD"})
        if path == "/state.json":
            return self._json(self.state())
        if path == "/changelog.json":
            return self._json(self.changelog())
        if path == "/changelog":
            return self._html(self.changelog_page())
        if path == "/truth":
            return self.truth(query)
        if path in ASSETS:
            name, ctype = ASSETS[path]
            return Response(200, {"Content-Type": ctype, "Cache-Control": "no-store"}, (STATIC / name).read_bytes())
        return self._text(404, "not found\n")

    # --- data -------------------------------------------------------------------------

    def clock_state(self) -> dict:
        c = self.lab.config
        return {
            "started": self.clock.started,
            "started_at": _iso(self.clock.started_at),
            "now": _iso(self.clock.now()),
            "step": self.clock.step(),
            "last_step": c.last_step,
            "step_seconds": STEP_SECONDS,
            "elapsed_seconds": self.clock.elapsed_seconds(),
            "remaining_seconds": self.clock.remaining_seconds(),
        }

    def page_url(self, key: str, step: int) -> str:
        page = PAGE_BY_KEY[key]
        moved = self.lab.traits(page, step).status == "moved"
        return self.site_base(page.site) + (moved_path(page) if moved else page.path)

    def state(self) -> dict:
        c = self.lab.config
        clock = self.clock_state()
        step = clock["step"]
        rows = []
        for page in PAGES:
            entries = self._by_page[page.key]
            done = [x for x in entries if x["at"] <= step]
            todo = [x for x in entries if x["at"] > step]
            url = self.page_url(page.key, step)
            rows.append(
                {
                    "page": page.key,
                    "site": page.site,
                    "brand": SITE_BY_NAME[page.site].brand,
                    "heading": page.heading,
                    "lang": page.lang,
                    "control": page.control,
                    "url": url,
                    "step_url": f"{url}?step={step}",
                    "step": step,
                    "status": self.lab.truth(page.key, step)["status"],
                    "last_change": self._brief(done[-1], step) if done else None,
                    "next_change": self._brief(todo[0], step) if todo else None,
                }
            )
        return {
            "seed": c.seed,
            "run_minutes": c.run_minutes,
            "tail_minutes": c.tail_minutes,
            "first_change_minute": c.first_change_minute,
            "change_every_minutes": c.change_every_minutes,
            "refresh_seconds": c.refresh_seconds,
            "families": FAMILIES,
            "clock": clock,
            "pages": rows,
            "timeline": [
                {"id": e.id, "at": e.at, "until": e.until, "span": e.span, "page": e.page, "kind": e.kind}
                for e in (self.lab.schedule.events if self.lab.schedule is not None else ())
            ],
        }

    def _brief(self, entry: dict, step: int) -> dict:
        keys = ("id", "event", "at", "kind", "family", "change", "flavor", "lasting", "until", "expected")
        out = {k: entry[k] for k in keys}
        if entry["at"] > step:
            out["in_seconds"] = self.clock.seconds_until_step(entry["at"])
        return out

    def changelog(self) -> dict:
        c = self.lab.config
        return {
            "seed": c.seed,
            "step_seconds": STEP_SECONDS,
            "first_change_minute": c.first_change_minute,
            "change_every_minutes": c.change_every_minutes,
            "run_minutes": c.run_minutes,
            "tail_minutes": c.tail_minutes,
            "families": FAMILIES,
            "entries": self.log,
        }

    def truth(self, query: dict) -> Response:
        key = query.get("page", "")
        if key not in PAGE_BY_KEY:
            return self._json({"error": "unknown page", "pages": [p.key for p in PAGES]}, status=400)
        try:
            step = int(query["step"]) if "step" in query else self.clock.step()
            n = int(query.get("n", "1"))
        except ValueError:
            return self._json({"error": "step and n must be whole numbers"}, status=400)
        return self._json(self.lab.truth(key, step, max(1, n)))

    # --- the changelog page ----------------------------------------------------------

    def changelog_page(self) -> str:
        head = "".join(
            el("th", None, esc(h))
            for h in ("Minute", "Id", "Event", "Page", "Kind", "Change", "Flavor", "Lasting", "Correct result")
        )
        rows = []
        for x in self.log:
            until = f" (until {x['until']})" if x["until"] is not None else ""
            cells = [
                str(x["at"]),
                x["id"],
                x["event"],
                x["page"],
                x["kind"],
                x["change"],
                x["flavor"],
                x["lasting"] + until,
                x["expected_text"],
            ]
            rows.append(el("tr", f"fam-{x['family']} ev-{x['event']}", "".join(el("td", None, esc(v)) for v in cells)))
        table = el("table", "log", el("thead", None, el("tr", None, head)) + el("tbody", None, "".join(rows)))
        return (
            '<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><title>Changelog · Site Change Sandbox</title>'
            '<link rel="stylesheet" href="/console.css"></head><body class="console">'
            '<header class="bar"><h1>Changelog</h1><nav><a href="/">Status</a> · '
            '<a href="/changelog.json">JSON</a></nav></header>'
            f"<main>{table}</main></body></html>"
        )

    # --- responses ----------------------------------------------------------------------

    @staticmethod
    def _json(data: object, status: int = 200) -> Response:
        body = json.dumps(data, ensure_ascii=False, indent=1).encode("utf-8")
        return Response(status, {"Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store"}, body)

    @staticmethod
    def _html(text: str) -> Response:
        return Response(200, {"Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store"}, text.encode())

    @staticmethod
    def _text(status: int, text: str, extra: Optional[dict] = None) -> Response:
        return Response(status, {"Content-Type": "text/plain; charset=utf-8", **(extra or {})}, text.encode())
