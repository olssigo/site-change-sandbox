"""Small HTML helpers: escaping, elements and class names that a redesign can rename."""

from __future__ import annotations

import html
import re
from typing import Optional

from .data import token


def esc(text: object) -> str:
    return html.escape(str(text), quote=True)


def attrs(**kw: object) -> str:
    """Render attributes; ``class_`` becomes ``class``, ``data_x`` becomes ``data-x``; None is skipped."""
    out = []
    for key, value in kw.items():
        if value is None or value is False:
            continue
        name = key.rstrip("_").replace("_", "-")
        out.append(f" {name}" if value is True else f' {name}="{esc(value)}"')
    return "".join(out)


class Classes:
    """Maps the logical class names the renderer uses to the names written into the page.

    ``renames`` changes single names; ``salt`` replaces every name with a hash,
    the way build tools generate class names that change with each deploy.
    """

    def __init__(self, renames: Optional[dict] = None, salt: Optional[str] = None, prefix: str = "css-") -> None:
        self.renames = dict(renames or {})
        self.salt = salt
        self.prefix = prefix

    def name(self, logical: str) -> str:
        if self.salt is not None:
            return self.prefix + token(self.salt, logical, length=6)
        return self.renames.get(logical, logical)

    def __call__(self, *logical: Optional[str]) -> Optional[str]:
        names = [self.name(n) for n in logical if n]
        return " ".join(names) if names else None

    def css(self, template: str) -> str:
        """Replace ``.{name}`` in a stylesheet with the written class name."""
        return re.sub(r"\.\{([A-Za-z0-9_-]+)\}", lambda m: "." + self.name(m.group(1)), template)


RIGHT_TO_LEFT = ("ar",)


def html_open(lang: str) -> str:
    """The root tag: the language, and its writing direction."""
    return f'<html lang="{lang}" dir="{"rtl" if lang in RIGHT_TO_LEFT else "ltr"}">'


def el(tag: str, cls: Optional[str], inner: str = "", **kw: object) -> str:
    """An element; ``cls`` is the already-written class attribute (from Classes)."""
    return f"<{tag}{attrs(class_=cls, **kw)}>{inner}</{tag}>"


def void(tag: str, cls: Optional[str], **kw: object) -> str:
    """An element with no content and no end tag (img, input, source)."""
    return f"<{tag}{attrs(class_=cls, **kw)}>"
