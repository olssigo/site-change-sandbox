"""Build styles: how a site writes its class names.

Real sites write class names the way their build tools do: utility classes,
BEM blocks and elements, CSS-module hashes, CSS-in-JS hashes, a grid
framework, hand-written names from an old table layout, or a blog engine's
block classes. The renderer asks for *logical* names ("card", "amt"); a style
turns each one into the classes written into the page.

Every logical name has one *hook*: a class only that name carries. Stylesheets
select by the hook, a rename changes only the hook, and a new build changes
every class while keeping the style (a new prefix, or new hashes).
"""

from __future__ import annotations

import hashlib
import re
from typing import Optional

from .data import token

_SPECIAL = re.compile(r"([^A-Za-z0-9_-])")
_LETTERS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
_BASE64 = _LETTERS + "0123456789-_"


def css_escape(name: str) -> str:
    """A class name as it must be written in a selector."""
    return _SPECIAL.sub(r"\\\1", name)


def _chars(alphabet: str, n: int, *parts: object) -> str:
    digest = hashlib.sha256("|".join(str(p) for p in parts).encode("utf-8")).digest()
    return "".join(alphabet[b % len(alphabet)] for b in digest[:n])


def _dedupe(names: list) -> list:
    seen, out = set(), []
    for n in names:
        if n not in seen:
            seen.add(n)
            out.append(n)
    return out


class Style:
    """The plain style: logical names are written as they are (the default)."""

    kind = "plain"

    def __init__(
        self,
        site: str,
        renames: Optional[dict] = None,
        salt: Optional[str] = None,
        per_request: bool = False,
        prefix: Optional[str] = None,
    ) -> None:
        self.site = site
        self.renames = dict(renames or {})
        self.salt = salt
        self.per_request = per_request
        self.prefix = prefix
        self._memo: dict = {}

    # --- what subclasses define --------------------------------------------------

    def base(self, logical: str) -> tuple:
        """(shared classes, hook) before any rename or new build."""
        return [], logical

    def rename_hook(self, hook: str, logical: str, key: str) -> str:
        return key

    def deploy(self, cls: str, logical: str, is_hook: bool) -> str:
        return (self.prefix or "css-") + token(self.salt, logical, length=6)

    def rules(self) -> dict:
        """Framework classes and their declarations (the shared classes' stylesheet)."""
        return {}

    # --- the mapper -------------------------------------------------------------------

    def parts(self, logical: str) -> tuple:
        if logical in self._memo:
            return self._memo[logical]
        shared, hook = self.base(logical)
        if self.salt is not None:
            shared = [self.deploy(c, logical, False) for c in shared]
            hook = self.deploy(hook, logical, True)
        elif logical in self.renames:
            hook = self.rename_hook(hook, logical, self.renames[logical])
        result = (list(shared), hook)
        self._memo[logical] = result
        return result

    def hook(self, logical: str) -> str:
        return self.parts(logical)[1]

    def name(self, logical: str) -> str:
        shared, hook = self.parts(logical)
        return " ".join(_dedupe(shared + [hook]))

    def __call__(self, *logical: Optional[str]) -> Optional[str]:
        names: list = []
        for n in logical:
            if n:
                shared, hook = self.parts(n)
                names += shared + [hook]
        return " ".join(_dedupe(names)) if names else None

    def css(self, template: str) -> str:
        """Replace ``.{name}`` in a stylesheet with a selector for the name's hook."""
        return re.sub(r"\.\{([A-Za-z0-9_-]+)\}", lambda m: "." + css_escape(self.hook(m.group(1))), template)

    def sheet(self) -> str:
        """The framework stylesheet: one rule per shared class (responsive and hover ones in place)."""
        rules = self.rules()
        if not rules:
            return ""
        plain, media = [], {}
        for cls, decl in rules.items():
            written = self.deploy(cls, "", False) if self.salt is not None else cls
            sel = "." + css_escape(written)
            variant = cls.split(":")[0] if ":" in cls else None
            if variant == "hover":
                plain.append(f"{sel}:hover{{{decl}}}")
            elif variant in BREAKPOINTS:
                media.setdefault(variant, []).append(f"{sel}{{{decl}}}")
            else:
                plain.append(f"{sel}{{{decl}}}")
        out = "\n".join(plain)
        for bp, items in media.items():
            out += f"\n@media (min-width:{BREAKPOINTS[bp]}px){{" + "".join(items) + "}"
        return out

    # --- variants of this style ------------------------------------------------------

    def _copy(self, **kw: object) -> "Style":
        args = dict(renames=self.renames, salt=self.salt, per_request=self.per_request, prefix=self.prefix)
        args.update(kw)
        return type(self)(self.site, **args)  # type: ignore[arg-type]

    def with_renames(self, renames: dict) -> "Style":
        return self._copy(renames=dict(renames))

    def deployed(self, salt: str, per_request: bool = False, prefix: Optional[str] = None) -> "Style":
        """Every class changes, the way a new build (or a build per request) writes them."""
        return self._copy(renames={}, salt=salt, per_request=per_request, prefix=prefix)

    @property
    def key(self) -> tuple:
        return (self.kind, self.site, tuple(sorted(self.renames.items())), self.salt, self.per_request, self.prefix)


BREAKPOINTS = {"sm": 640, "md": 768, "lg": 1024, "xl": 1280}


class _Prefixed(Style):
    """Styles with readable names: a new build adds a prefix to every class."""

    stem = "x"
    joiner = "-"
    alternates = ("alt", "new", "main", "box", "wrap", "inner", "v2", "item")

    def prefix_text(self) -> str:
        if self.per_request:
            return self.stem + token(self.salt, length=4) + self.joiner
        return self.stem + self.joiner

    def deploy(self, cls: str, logical: str, is_hook: bool) -> str:
        return self.prefix_text() + cls

    def rename_hook(self, hook: str, logical: str, key: str) -> str:
        alt = self.alternates[int(token(key, length=4), 16) % len(self.alternates)]
        return f"{hook}-{alt}"


# --- utility classes (Tailwind-like) ---------------------------------------------------

_SPACE = {
    "0": "0",
    "0.5": ".125rem",
    "1": ".25rem",
    "1.5": ".375rem",
    "2": ".5rem",
    "2.5": ".625rem",
    "3": ".75rem",
    "4": "1rem",
    "5": "1.25rem",
    "6": "1.5rem",
    "8": "2rem",
    "10": "2.5rem",
    "12": "3rem",
}
_SPACE_PROPS = {
    "p": ["padding"],
    "px": ["padding-left", "padding-right"],
    "py": ["padding-top", "padding-bottom"],
    "pt": ["padding-top"],
    "pb": ["padding-bottom"],
    "m": ["margin"],
    "mx": ["margin-left", "margin-right"],
    "my": ["margin-top", "margin-bottom"],
    "mt": ["margin-top"],
    "mb": ["margin-bottom"],
    "gap": ["gap"],
    "gap-x": ["column-gap"],
    "gap-y": ["row-gap"],
}
_GRAYS = {"50": "#f9fafb", "100": "#f3f4f6", "200": "#e5e7eb", "300": "#d1d5db", "400": "#9ca3af"}
_INKS = {"500": "#6b7280", "600": "#4b5563", "700": "#374151", "900": "#111827"}


def _utility_rules() -> dict:
    r: dict = {}
    for name, props in _SPACE_PROPS.items():
        for step, value in _SPACE.items():
            r[f"{name}-{step}"] = ";".join(f"{p}:{value}" for p in props)
    for step, value in _SPACE.items():
        r[f"space-y-{step}"] = f"--sy:{value}"
    r.update(
        {
            "flex": "display:flex",
            "inline-flex": "display:inline-flex",
            "grid": "display:grid",
            "block": "display:block",
            "inline-block": "display:inline-block",
            "hidden": "display:none",
            "contents": "display:contents",
            "flex-col": "flex-direction:column",
            "flex-wrap": "flex-wrap:wrap",
            "flex-1": "flex:1 1 0%",
            "grow": "flex-grow:1",
            "shrink-0": "flex-shrink:0",
            "items-center": "align-items:center",
            "items-start": "align-items:flex-start",
            "items-baseline": "align-items:baseline",
            "justify-between": "justify-content:space-between",
            "justify-center": "justify-content:center",
            "justify-end": "justify-content:flex-end",
            "relative": "position:relative",
            "absolute": "position:absolute",
            "sticky": "position:sticky",
            "fixed": "position:fixed",
            "top-0": "top:0",
            "top-2": "top:.5rem",
            "left-2": "left:.5rem",
            "right-2": "right:.5rem",
            "bottom-4": "bottom:1rem",
            "right-4": "right:1rem",
            "inset-x-0": "left:0;right:0",
            "bottom-0": "bottom:0",
            "z-10": "z-index:10",
            "z-40": "z-index:40",
            "z-50": "z-index:50",
            "w-full": "width:100%",
            "h-full": "height:100%",
            "w-4": "width:1rem",
            "h-4": "height:1rem",
            "w-5": "width:1.25rem",
            "h-5": "height:1.25rem",
            "w-8": "width:2rem",
            "h-8": "height:2rem",
            "w-10": "width:2.5rem",
            "h-10": "height:2.5rem",
            "w-20": "width:5rem",
            "h-20": "height:5rem",
            "w-64": "width:16rem",
            "min-w-0": "min-width:0",
            "max-w-7xl": "max-width:80rem",
            "max-w-md": "max-width:28rem",
            "mx-auto": "margin-left:auto;margin-right:auto",
            "ml-auto": "margin-left:auto",
            "overflow-hidden": "overflow:hidden",
            "overflow-x-auto": "overflow-x:auto",
            "truncate": "overflow:hidden;text-overflow:ellipsis;white-space:nowrap",
            "line-clamp-2": "overflow:hidden;display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2",
            "aspect-square": "aspect-ratio:1/1",
            "aspect-video": "aspect-ratio:16/9",
            "object-cover": "object-fit:cover",
            "object-contain": "object-fit:contain",
            "rounded": "border-radius:.25rem",
            "rounded-md": "border-radius:.375rem",
            "rounded-lg": "border-radius:.5rem",
            "rounded-xl": "border-radius:.75rem",
            "rounded-2xl": "border-radius:1rem",
            "rounded-full": "border-radius:9999px",
            "border": "border-width:1px;border-style:solid;border-color:#e5e7eb",
            "border-t": "border-top:1px solid #e5e7eb",
            "border-b": "border-bottom:1px solid #e5e7eb",
            "divide-y": "--divide:1",
            "shadow-sm": "box-shadow:0 1px 2px rgba(0,0,0,.05)",
            "shadow": "box-shadow:0 1px 3px rgba(0,0,0,.1),0 1px 2px rgba(0,0,0,.06)",
            "shadow-lg": "box-shadow:0 10px 15px -3px rgba(0,0,0,.1),0 4px 6px -4px rgba(0,0,0,.1)",
            "bg-white": "background-color:#fff",
            "text-white": "color:#fff",
            "text-xs": "font-size:.75rem;line-height:1rem",
            "text-sm": "font-size:.875rem;line-height:1.25rem",
            "text-base": "font-size:1rem;line-height:1.5rem",
            "text-lg": "font-size:1.125rem;line-height:1.75rem",
            "text-xl": "font-size:1.25rem;line-height:1.75rem",
            "text-2xl": "font-size:1.5rem;line-height:2rem",
            "text-3xl": "font-size:1.875rem;line-height:2.25rem",
            "text-center": "text-align:center",
            "text-left": "text-align:left",
            "font-normal": "font-weight:400",
            "font-medium": "font-weight:500",
            "font-semibold": "font-weight:600",
            "font-bold": "font-weight:700",
            "font-extrabold": "font-weight:800",
            "leading-tight": "line-height:1.25",
            "leading-relaxed": "line-height:1.625",
            "tracking-tight": "letter-spacing:-.025em",
            "tracking-wide": "letter-spacing:.025em",
            "uppercase": "text-transform:uppercase",
            "underline": "text-decoration-line:underline",
            "no-underline": "text-decoration-line:none",
            "hover:underline": "text-decoration-line:underline",
            "hover:shadow-lg": "box-shadow:0 10px 15px -3px rgba(0,0,0,.1)",
            "line-through": "text-decoration-line:line-through",
            "tabular-nums": "font-variant-numeric:tabular-nums",
            "whitespace-nowrap": "white-space:nowrap",
            "list-none": "list-style-type:none",
            "cursor-pointer": "cursor:pointer",
            "select-none": "user-select:none",
            "transition": "transition-property:color,background-color,border-color,box-shadow;transition-duration:.15s",
            "antialiased": "-webkit-font-smoothing:antialiased",
            "sr-only": (
                "position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;"
                "clip:rect(0,0,0,0);white-space:nowrap;border-width:0"
            ),
            "fill-current": "fill:currentColor",
            "opacity-90": "opacity:.9",
        }
    )
    for k, v in _GRAYS.items():
        r[f"bg-gray-{k}"] = f"background-color:{v}"
        r[f"border-gray-{k}"] = f"border-color:{v}"
    for k, v in _INKS.items():
        r[f"text-gray-{k}"] = f"color:{v}"
    for n in range(1, 7):
        r[f"grid-cols-{n}"] = f"grid-template-columns:repeat({n},minmax(0,1fr))"
        for bp in ("sm", "md", "lg"):
            r[f"{bp}:grid-cols-{n}"] = f"grid-template-columns:repeat({n},minmax(0,1fr))"
    for bp in ("sm", "md", "lg"):
        r[f"{bp}:flex"] = "display:flex"
        r[f"{bp}:block"] = "display:block"
        r[f"{bp}:hidden"] = "display:none"
        r[f"{bp}:px-6"] = "padding-left:1.5rem;padding-right:1.5rem"
        r[f"{bp}:text-3xl"] = "font-size:1.875rem;line-height:2.25rem"
    return r


_UTILITY_RULES = _utility_rules()

# Shared utilities per logical name (the hook is added to these).
_UTILITY = {
    "page": "min-h-full bg-gray-50 text-gray-900 antialiased",
    "main": "mx-auto w-full max-w-7xl px-4 md:px-6",
    "heading": "text-2xl font-bold tracking-tight md:text-3xl",
    "sub": "text-lg font-semibold",
    "grid": "grid grid-cols-2 gap-4 md:grid-cols-3 lg:grid-cols-4",
    "card": "relative flex flex-col overflow-hidden rounded-xl border bg-white transition hover:shadow-lg",
    "card-link": "block no-underline",
    "card-title": "line-clamp-2 text-sm font-medium leading-tight",
    "card-body": "flex flex-col gap-1 px-3 pb-3 text-sm",
    "card-foot": "border-t px-3 py-2",
    "list": "list-none p-0",
    "item": "flex gap-4 py-4",
    "item-link": "font-semibold hover:underline",
    "item-meta": "flex flex-wrap gap-x-4 gap-y-1 text-sm text-gray-600",
    "tbl": "w-full text-sm",
    "tbl-wrap": "overflow-x-auto rounded-lg border bg-white",
    "subject": "font-medium hover:underline",
    "detail": "grid gap-6 md:grid-cols-2",
    "detail-title": "text-2xl font-bold leading-tight",
    "price-box": "flex items-baseline gap-3",
    "specs": "grid grid-cols-2 gap-x-4 gap-y-2 text-sm",
    "spec": "contents",
    "group-head": "text-sm font-semibold uppercase tracking-wide text-gray-500",
    "badge": "absolute left-2 top-2 z-10 rounded px-1.5 py-0.5 text-xs font-bold",
    "btn": "inline-flex items-center justify-center gap-1 rounded-lg px-3 py-2 text-sm font-medium cursor-pointer",
    "btn-ghost": "inline-flex items-center gap-1 rounded-full p-2 cursor-pointer",
    "sr-only": "sr-only",
    "photo": "aspect-square w-full object-cover",
    "stars": "inline-flex items-center gap-1 text-xs",
    "amt": "font-semibold tabular-nums",
    "lbl": "text-xs text-gray-500",
    "num": "tabular-nums",
    "who": "truncate text-gray-600",
    "score": "tabular-nums",
    "menu": "flex items-center gap-6 text-sm font-medium",
    "foot": "border-t bg-white text-sm text-gray-600",
    "pager": "flex items-center justify-center gap-2",
    "shuffled": "grid",
    "promo": "rounded-xl border p-4",
    "topbar": "text-xs text-gray-600",
    "header": "sticky top-0 z-40 border-b bg-white",
    "search": "flex items-center gap-2 rounded-full border px-4 py-2",
    "crumbs": "flex flex-wrap gap-2 text-xs text-gray-500",
    "filters": "hidden w-64 shrink-0 md:block",
    "toolbar": "flex items-center justify-between gap-3 py-3 text-sm",
    "rail": "mt-8",
    "rail-track": "flex gap-4 overflow-x-auto",
    "tile": "relative flex flex-col gap-1 rounded-lg bg-white p-2",
    "cookie": "fixed inset-x-0 bottom-0 z-50 border-t bg-white p-4 shadow-lg",
    "chat": "fixed bottom-4 right-4 z-50 rounded-full shadow-lg",
}
_UTILITY_FAMILIES = ("bg", "text", "border", "ring", "outline", "decoration", "shadow", "fill", "stroke", "accent")


class UtilityStyle(Style):
    kind = "utility"

    def base(self, logical: str) -> tuple:
        shared = _UTILITY.get(logical, "").split()
        return shared, self._arbitrary(self.site, logical)

    @staticmethod
    def _arbitrary(*parts: object) -> str:
        tok = token(*parts, length=8)
        family = _UTILITY_FAMILIES[int(tok[:2], 16) % len(_UTILITY_FAMILIES)]
        return f"{family}-[#{tok[2:8]}]"

    def rename_hook(self, hook: str, logical: str, key: str) -> str:
        return self._arbitrary(self.site, logical, "rename", key)

    def deploy(self, cls: str, logical: str, is_hook: bool) -> str:
        prefix = "tw" + (token(self.salt, length=4) if self.per_request else "") + "-"
        variants, _, root = cls.rpartition(":")
        return f"{variants}:{prefix}{root}" if variants else prefix + root

    def rules(self) -> dict:
        return _UTILITY_RULES


# --- BEM -------------------------------------------------------------------------------

# Logical name -> (block, element); None as element means the block itself.
_BEM = {
    "page": ("page", None),
    "main": ("page", "main"),
    "heading": ("page", "title"),
    "sub": ("section", "title"),
    "grid": ("listing-grid", None),
    "card": ("listing-card", None),
    "card-link": ("listing-card", "link"),
    "card-title": ("listing-card", "title"),
    "card-body": ("listing-card", "body"),
    "card-foot": ("listing-card", "footer"),
    "list": ("listing-list", None),
    "item": ("listing-row", None),
    "item-link": ("listing-row", "link"),
    "item-meta": ("listing-row", "meta"),
    "tbl": ("data-table", None),
    "tbl-wrap": ("data-table", "scroll"),
    "subject": ("data-table", "subject"),
    "detail": ("property", None),
    "detail-title": ("property", "title"),
    "price-box": ("property", "price"),
    "badge": ("badge", None),
    "btn": ("button", None),
    "photo": ("media", "image"),
    "stars": ("rating", None),
    "menu": ("main-nav", None),
    "foot": ("site-footer", None),
    "pager": ("pagination", None),
}
_STATES = {"shuffled", "out", "active", "open", "sale", "sold-out"}


class BemStyle(_Prefixed):
    kind = "bem"
    stem = "c"

    def base(self, logical: str) -> tuple:
        if logical in _STATES:
            return [], f"is-{logical}"
        if logical == "sr-only":
            return [], "visually-hidden"
        block, element = _BEM.get(logical, ("listing", logical))
        return [], block if element is None else f"{block}__{element}"


# --- CSS modules -----------------------------------------------------------------------

_COMPONENTS = {
    "card": "ProductCard",
    "item": "ListItem",
    "tbl": "DataTable",
    "grid": "Grid",
    "list": "List",
    "detail": "Detail",
    "post": "Post",
    "cal": "Calendar",
    "page": "Pagination",
    "group": "Group",
    "price": "PriceBox",
    "amt": "Price",
    "who": "Byline",
    "score": "Rating",
    "when": "Date",
    "stars": "Rating",
    "btn": "Button",
    "badge": "Badge",
    "photo": "Media",
    "menu": "Nav",
    "foot": "Footer",
}


def _camel(words: list) -> str:
    if not words:
        return "root"
    return words[0] + "".join(w[:1].upper() + w[1:] for w in words[1:])


class ModuleStyle(Style):
    kind = "module"

    def _local(self, logical: str) -> tuple:
        words = [w for w in re.split(r"[-_]", logical) if w]
        component = _COMPONENTS.get(words[0]) if words else None
        if component is None:
            component = words[0][:1].upper() + words[0][1:] if words else "Page"
            return component, _camel(words[1:])
        return component, _camel(words[1:])

    def _write(self, logical: str, *salt: object) -> str:
        component, local = self._local(logical)
        return f"{component}_{local}__{_chars(_BASE64, 5, self.site, logical, *salt)}"

    def base(self, logical: str) -> tuple:
        return [], self._write(logical)

    def rename_hook(self, hook: str, logical: str, key: str) -> str:
        return self._write(logical, "rename", key)

    def deploy(self, cls: str, logical: str, is_hook: bool) -> str:
        return self._write(logical, "build", self.salt)


# --- CSS-in-JS (styled components) ---------------------------------------------------------


class CssInJsStyle(Style):
    kind = "cssinjs"

    def _component(self, logical: str, *salt: object) -> str:
        return "sc-" + _chars(_LETTERS, 6, self.site, logical.split("-")[0], *salt)

    def _hash(self, logical: str, *salt: object) -> str:
        return _chars(_LETTERS, 6, self.site, "style", logical, *salt)

    def base(self, logical: str) -> tuple:
        return [self._component(logical)], self._hash(logical)

    def rename_hook(self, hook: str, logical: str, key: str) -> str:
        return self._hash(logical, "rename", key)

    def deploy(self, cls: str, logical: str, is_hook: bool) -> str:
        if is_hook:
            return self._hash(logical, "build", self.salt)
        return self._component(logical, "build", self.salt)


# --- a grid framework (Bootstrap-like) --------------------------------------------------------


def _grid_rules() -> dict:
    sizes = {"0": "0", "1": ".25rem", "2": ".5rem", "3": "1rem", "4": "1.5rem", "5": "3rem"}
    r: dict = {}
    for k, v in sizes.items():
        for name, props in {
            "p": ["padding"],
            "px": ["padding-left", "padding-right"],
            "py": ["padding-top", "padding-bottom"],
            "m": ["margin"],
            "mb": ["margin-bottom"],
            "mt": ["margin-top"],
            "me": ["margin-right"],
            "ms": ["margin-left"],
            "gap": ["gap"],
            "g": ["--gutter"],
        }.items():
            r[f"{name}-{k}"] = ";".join(f"{p}:{v}" for p in props)
    r.update(
        {
            "container": "width:100%;max-width:1140px;margin-left:auto;margin-right:auto;padding:0 .75rem",
            "container-fluid": "width:100%;padding:0 .75rem",
            "row": "display:flex;flex-wrap:wrap",
            "col": "flex:1 0 0%",
            "col-12": "flex:0 0 auto;width:100%",
            "col-md-8": "flex:0 0 auto",
            "col-md-4": "flex:0 0 auto",
            "col-lg-3": "flex:0 0 auto",
            "col-lg-9": "flex:0 0 auto",
            "row-cols-1": "--cols:1",
            "row-cols-2": "--cols:2",
            "row-cols-md-3": "--cols-md:3",
            "row-cols-lg-4": "--cols-lg:4",
            "card": "position:relative;display:flex;flex-direction:column;min-width:0;background:#fff",
            "card-body": "flex:1 1 auto;padding:1rem",
            "card-title": "margin-bottom:.5rem",
            "card-text": "margin-bottom:0",
            "card-img-top": "width:100%",
            "card-footer": "padding:.5rem 1rem",
            "h-100": "height:100%",
            "w-100": "width:100%",
            "d-flex": "display:flex",
            "d-block": "display:block",
            "d-none": "display:none",
            "d-md-block": "display:block",
            "flex-column": "flex-direction:column",
            "flex-wrap": "flex-wrap:wrap",
            "align-items-center": "align-items:center",
            "justify-content-between": "justify-content:space-between",
            "border": "border:1px solid #dee2e6",
            "border-0": "border:0",
            "border-bottom": "border-bottom:1px solid #dee2e6",
            "border-top": "border-top:1px solid #dee2e6",
            "rounded": "border-radius:.375rem",
            "rounded-3": "border-radius:.5rem",
            "shadow-sm": "box-shadow:0 .125rem .25rem rgba(0,0,0,.075)",
            "bg-white": "background-color:#fff",
            "bg-light": "background-color:#f8f9fa",
            "bg-dark": "background-color:#212529",
            "bg-danger": "background-color:#dc3545",
            "text-muted": "color:#6c757d",
            "text-white": "color:#fff",
            "text-body": "color:#212529",
            "text-danger": "color:#dc3545",
            "text-decoration-none": "text-decoration:none",
            "text-truncate": "overflow:hidden;text-overflow:ellipsis;white-space:nowrap",
            "text-end": "text-align:right",
            "fw-bold": "font-weight:700",
            "fw-semibold": "font-weight:600",
            "fs-5": "font-size:1.25rem",
            "fs-6": "font-size:1rem",
            "small": "font-size:.875em",
            "lead": "font-size:1.25rem;font-weight:300",
            "h3": "font-size:1.75rem;font-weight:500;line-height:1.2",
            "h5": "font-size:1.25rem;font-weight:500;line-height:1.2",
            "h6": "font-size:1rem;font-weight:500;line-height:1.2",
            "display-6": "font-size:2.5rem;font-weight:300",
            "list-unstyled": "padding-left:0;list-style:none",
            "list-inline": "padding-left:0;list-style:none",
            "list-inline-item": "display:inline-block",
            "table": "width:100%;margin-bottom:1rem;vertical-align:top",
            "table-hover": "--hover:1",
            "table-sm": "--sm:1",
            "align-middle": "vertical-align:middle",
            "table-responsive": "overflow-x:auto",
            "badge": "display:inline-block;padding:.35em .65em;font-size:.75em;font-weight:700;border-radius:.375rem",
            "btn": "display:inline-block;padding:.375rem .75rem;border:1px solid transparent;border-radius:.375rem",
            "btn-primary": "color:#fff;background-color:#0d6efd",
            "btn-outline-secondary": "color:#6c757d;border-color:#6c757d",
            "btn-sm": "padding:.25rem .5rem;font-size:.875rem",
            "nav": "display:flex;flex-wrap:wrap;padding-left:0;list-style:none",
            "nav-link": "display:block;padding:.5rem 1rem",
            "navbar": "position:relative;display:flex;flex-wrap:wrap;align-items:center",
            "breadcrumb": "display:flex;flex-wrap:wrap;list-style:none;padding:0",
            "breadcrumb-item": "display:flex",
            "pagination": "display:flex;list-style:none;padding-left:0",
            "page-item": "display:block",
            "page-link": "display:block;padding:.375rem .75rem",
            "visually-hidden": (
                "position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;"
                "clip:rect(0,0,0,0);white-space:nowrap;border:0"
            ),
            "img-fluid": "max-width:100%;height:auto",
            "ratio": "position:relative;width:100%",
            "ratio-4x3": "--ratio:75%",
            "object-fit-cover": "object-fit:cover",
            "position-relative": "position:relative",
            "position-absolute": "position:absolute",
            "top-0": "top:0",
            "start-0": "left:0",
            "sticky-top": "position:sticky;top:0;z-index:1020",
            "fixed-bottom": "position:fixed;right:0;bottom:0;left:0;z-index:1030",
            "form-control": "display:block;width:100%;padding:.375rem .75rem;border:1px solid #dee2e6",
            "form-check": "display:block",
            "form-check-input": "margin-right:.25rem",
            "input-group": "display:flex;align-items:stretch",
            "dropdown-menu": "position:absolute;z-index:1000",
            "alert": "padding:1rem;border:1px solid transparent;border-radius:.375rem",
            "carousel": "position:relative",
        }
    )
    return r


_GRID_RULES = _grid_rules()
_GRID = {
    "main": "container py-3",
    "heading": "h3 mb-3",
    "sub": "h5 mb-2",
    "grid": "row row-cols-2 row-cols-md-3 g-3",
    "card": "card h-100 border-0 shadow-sm",
    "card-link": "text-decoration-none text-body",
    "card-title": "card-title h6",
    "card-body": "card-body small",
    "card-foot": "card-footer bg-white",
    "list": "list-unstyled",
    "item": "d-flex gap-3 py-3 border-bottom",
    "item-link": "fw-semibold text-decoration-none",
    "item-meta": "small text-muted d-flex flex-wrap gap-3",
    "tbl": "table table-hover align-middle",
    "tbl-wrap": "table-responsive",
    "subject": "text-decoration-none",
    "detail": "row g-4",
    "detail-title": "display-6",
    "badge": "badge bg-danger",
    "btn": "btn btn-primary btn-sm",
    "sr-only": "visually-hidden",
    "photo": "img-fluid object-fit-cover w-100",
    "menu": "nav",
    "foot": "bg-dark text-white py-5",
    "pager": "pagination",
    "crumbs": "breadcrumb",
    "lbl": "text-muted",
    "group-head": "h6 text-muted",
    "price-box": "d-flex align-items-center gap-3",
    "spec": "d-flex",
}


class GridStyle(_Prefixed):
    kind = "grid"
    stem = "bs"

    @property
    def custom(self) -> str:
        return (re.sub(r"[^a-z]", "", self.site.lower()) + "xx")[:2]

    def base(self, logical: str) -> tuple:
        return _GRID.get(logical, "").split(), f"{self.custom}-{logical}"

    def rules(self) -> dict:
        return _GRID_RULES


# --- old hand-written table layout -------------------------------------------------------------

_LEGACY = {
    "main": "contents",
    "heading": "tit",
    "sub": "stit",
    "tbl": "bbs_list",
    "tbl-wrap": "bbs_wrap",
    "subject": "subject",
    "list": "list_type",
    "item": "list_item",
    "item-link": "list_tit",
    "item-meta": "list_info",
    "grid": "photo_list",
    "card": "photo_box",
    "card-title": "photo_tit",
    "card-body": "photo_info",
    "card-link": "photo_link",
    "photo-link": "thumb_link",
    "pager": "paging",
    "menu": "gnb",
    "foot": "footer",
    "crumbs": "location",
    "sr-only": "blind",
    "btn": "btn_type",
}


class LegacyStyle(_Prefixed):
    kind = "legacy"
    stem = "n"
    joiner = "_"

    def base(self, logical: str) -> tuple:
        return [], _LEGACY.get(logical, logical.replace("-", "_"))

    def rename_hook(self, hook: str, logical: str, key: str) -> str:
        return f"{hook}{2 + int(token(key, length=4), 16) % 8}"


# --- a blog engine's block classes (WordPress-like) ------------------------------------------------

_WP_RULES = {
    "wp-block-group": "box-sizing:border-box",
    "is-layout-flow": "--layout:flow",
    "is-layout-flex": "display:flex;flex-wrap:wrap;align-items:center;gap:.5em",
    "is-layout-grid": "display:grid;gap:1.25em",
    "is-layout-constrained": "--layout:constrained",
    "has-small-font-size": "font-size:.875rem",
    "has-medium-font-size": "font-size:1.125rem",
    "has-large-font-size": "font-size:1.5rem",
    "has-x-large-font-size": "font-size:2rem",
    "has-text-color": "--has-color:1",
    "has-background": "padding:1.25em 2.375em",
    "has-link-color": "--has-link:1",
    "hentry": "word-wrap:break-word",
    "type-post": "--type:post",
    "status-publish": "--status:publish",
    "format-standard": "--format:standard",
    "wp-element-button": "cursor:pointer",
    "alignwide": "max-width:1200px",
    "screen-reader-text": (
        "border:0;clip:rect(1px,1px,1px,1px);height:1px;margin:-1px;overflow:hidden;"
        "padding:0;position:absolute;width:1px;word-wrap:normal"
    ),
    "wp-block-navigation__container": "display:flex;flex-wrap:wrap;gap:1em;list-style:none;padding:0",
    "wp-block-post-date": "font-size:.875rem",
    "wp-block-buttons": "display:flex;gap:.5em",
    "wp-block-image": "margin:0 0 1em",
    "wp-block-columns": "display:flex;gap:2em",
    "wp-block-column": "flex-basis:0;flex-grow:1",
    "nav-links": "display:flex;gap:.5em",
    "page-numbers": "display:inline-block;padding:.25em .5em",
    "widget": "margin-bottom:1.5em",
    "menu-item": "display:inline-block",
}
_WORDPRESS = {
    "page": ("wp-site-blocks", ""),
    "main": ("site-main", "wp-block-group is-layout-constrained"),
    "heading": ("wp-block-query-title", "has-x-large-font-size"),
    "sub": ("wp-block-heading", "has-large-font-size"),
    "grid": ("wp-block-post-template", "is-layout-grid"),
    "list": ("wp-block-latest-posts__list", ""),
    "card": ("wp-block-post", "hentry type-post status-publish format-standard"),
    "item": ("wp-block-latest-posts__item", "hentry"),
    "card-title": ("wp-block-post-title", "has-medium-font-size"),
    "item-link": ("wp-block-latest-posts__post-title", ""),
    "card-link": ("entry-link", ""),
    "post": ("comment-body", "wp-block-comment-content"),
    "card-body": ("entry-summary", "wp-block-group is-layout-flow"),
    "item-meta": ("entry-meta", "wp-block-group is-layout-flex"),
    "card-foot": ("entry-footer", ""),
    "tbl": ("wp-block-table", ""),
    "tbl-wrap": ("wp-block-table-wrap", ""),
    "subject": ("entry-title", ""),
    "btn": ("wp-block-button__link", "wp-element-button"),
    "photo": ("wp-post-image", ""),
    "sr-only": ("screen-reader-text", ""),
    "menu": ("wp-block-navigation", ""),
    "foot": ("site-footer", "wp-block-group has-background"),
    "pager": ("wp-block-query-pagination", "nav-links"),
    "group-head": ("wp-block-heading-date", "has-medium-font-size"),
    "badge": ("wp-block-post-terms", "has-small-font-size"),
}


class WordpressStyle(_Prefixed):
    kind = "wordpress"
    stem = "t"

    def base(self, logical: str) -> tuple:
        if logical in _WORDPRESS:
            hook, shared = _WORDPRESS[logical]
            return shared.split(), hook
        return [], f"wp-block-{logical}"

    def rules(self) -> dict:
        return _WP_RULES


STYLES = {
    "plain": Style,
    "utility": UtilityStyle,
    "bem": BemStyle,
    "module": ModuleStyle,
    "cssinjs": CssInJsStyle,
    "grid": GridStyle,
    "legacy": LegacyStyle,
    "wordpress": WordpressStyle,
}


def make_style(kind: str, site: str) -> Style:
    return STYLES[kind](site)
