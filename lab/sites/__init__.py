"""The eleven sites and their pages."""

from __future__ import annotations

from . import board, control, estate, events, forum, gazette, jobs, market, news, shop, stay
from .model import Field, Page, Site

_MODULES = (shop, news, board, jobs, forum, stay, events, control, market, estate, gazette)

SITES: tuple = tuple(m.SITE for m in _MODULES)
PAGES: tuple = tuple(p for m in _MODULES for p in m.PAGES)
SITE_BY_NAME: dict = {s.name: s for s in SITES}
PAGE_BY_KEY: dict = {p.key: p for p in PAGES}
# Sites drawn as real sites: their look (furniture, palette). The others use the plain frame.
LOOKS: dict = {m.SITE.name: m.LOOK for m in _MODULES if hasattr(m, "LOOK")}

__all__ = ["Field", "Page", "Site", "SITES", "PAGES", "SITE_BY_NAME", "PAGE_BY_KEY", "LOOKS"]
