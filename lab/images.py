"""Made-up images, drawn from the seed and the address alone.

Photos are PNG files written byte by byte (``zlib`` and ``struct``): a soft
background, a surface, an object with a highlight and a shadow, so a page of
them reads like product or room photos. Avatars are initials in a circle (no
faces), logos are a shape and a word, banners are gradients and shapes, maps
are streets and pins. Icons live in one SVG sprite of ``<symbol>`` elements.

The same address always gives the same bytes, and nothing is fetched from
anywhere else.
"""

from __future__ import annotations

import functools
import math
import re
import struct
import zlib
from typing import Optional

from .data import rng
from .html import esc

PHOTO_DEFAULT = 600
SIZE_RANGE = (16, 1600)
_HEX_KEY = r"[0-9a-f]{6,16}"
_WORD_KEY = r"[0-9a-z]{1,16}"


# --- PNG -------------------------------------------------------------------------------


def _chunk(kind: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def encode_png(width: int, height: int, rows: list) -> bytes:
    """An 8-bit RGB PNG from rows of ``3 * width`` bytes."""
    raw = b"".join(b"\x00" + bytes(row) for row in rows)
    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", header) + _chunk(b"IDAT", zlib.compress(raw, 6)) + _chunk(b"IEND", b"")
    )


def _mix(a: tuple, b: tuple, t: float) -> tuple:
    return tuple(int(round(x + (y - x) * t)) for x, y in zip(a, b, strict=True))


def _hsl(h: float, s: float, light: float) -> tuple:
    c = (1 - abs(2 * light - 1)) * s
    x = c * (1 - abs((h / 60) % 2 - 1))
    m = light - c / 2
    r, g, b = [(c, x, 0), (x, c, 0), (0, c, x), (0, x, c), (x, 0, c), (c, 0, x)][int(h // 60) % 6]
    return tuple(int(round((v + m) * 255)) for v in (r, g, b))


def _fill(row: bytearray, x0: float, x1: float, color: tuple, width: int) -> None:
    a, b = max(0, int(x0)), min(width, int(math.ceil(x1)))
    if b > a:
        row[a * 3 : b * 3] = bytes(color) * (b - a)


def _ellipse_span(y: int, cx: float, cy: float, rx: float, ry: float) -> Optional[tuple]:
    dy = (y + 0.5 - cy) / ry
    if abs(dy) > 1:
        return None
    dx = rx * math.sqrt(1 - dy * dy)
    return cx - dx, cx + dx


def _rounded_span(y: int, x0: float, y0: float, x1: float, y1: float, rad: float) -> Optional[tuple]:
    yy = y + 0.5
    if yy < y0 or yy > y1:
        return None
    inset = 0.0
    if yy < y0 + rad:
        d = y0 + rad - yy
        inset = rad - math.sqrt(max(0.0, rad * rad - d * d))
    elif yy > y1 - rad:
        d = yy - (y1 - rad)
        inset = rad - math.sqrt(max(0.0, rad * rad - d * d))
    return x0 + inset, x1 - inset


@functools.lru_cache(maxsize=1024)
def photo_png(seed: str, key: str, width: int, height: int) -> bytes:
    """A photo-like picture of one made-up object on a surface."""
    r = rng(seed, "photo", key)
    hue = r.uniform(0, 360)
    wall_top = _hsl(hue, r.uniform(0.15, 0.35), r.uniform(0.86, 0.94))
    wall_bottom = _hsl(hue, r.uniform(0.1, 0.3), r.uniform(0.72, 0.84))
    floor_top = _hsl((hue + 30) % 360, r.uniform(0.1, 0.25), r.uniform(0.62, 0.74))
    floor_bottom = _hsl((hue + 30) % 360, r.uniform(0.1, 0.25), r.uniform(0.48, 0.6))
    body = _hsl((hue + r.uniform(120, 240)) % 360, r.uniform(0.45, 0.8), r.uniform(0.38, 0.58))
    shade = _mix(body, (0, 0, 0), 0.28)
    light = _mix(body, (255, 255, 255), 0.45)
    shape = r.choice(["round", "box", "pill", "stack", "bottle"])
    w, h = float(width), float(height)
    floor_y = h * r.uniform(0.62, 0.74)
    cx = w * r.uniform(0.42, 0.58)
    size = min(w, h) * r.uniform(0.22, 0.32)
    base_y = floor_y + h * 0.06
    rows = []
    for y in range(height):
        if y < floor_y:
            bg = _mix(wall_top, wall_bottom, y / max(1.0, floor_y))
        else:
            bg = _mix(floor_top, floor_bottom, (y - floor_y) / max(1.0, h - floor_y))
        row = bytearray(bytes(bg) * width)
        span = _ellipse_span(y, cx, base_y, size * 1.25, size * 0.22)
        if span:
            _fill(row, *span, _mix(bg, (0, 0, 0), 0.22), width)
        spans = []
        if shape == "round":
            spans.append(_ellipse_span(y, cx, base_y - size, size, size))
        elif shape == "box":
            spans.append(_rounded_span(y, cx - size, base_y - size * 1.6, cx + size, base_y, size * 0.12))
        elif shape == "pill":
            spans.append(_rounded_span(y, cx - size * 0.55, base_y - size * 2.2, cx + size * 0.55, base_y, size * 0.55))
        elif shape == "stack":
            spans.append(_rounded_span(y, cx - size * 1.1, base_y - size * 0.7, cx + size * 1.1, base_y, size * 0.1))
            spans.append(
                _rounded_span(y, cx - size * 0.8, base_y - size * 1.4, cx + size * 0.8, base_y - size * 0.7, size * 0.1)
            )
        else:
            spans.append(_rounded_span(y, cx - size * 0.6, base_y - size * 1.5, cx + size * 0.6, base_y, size * 0.25))
            spans.append(
                _rounded_span(
                    y, cx - size * 0.22, base_y - size * 2.3, cx + size * 0.22, base_y - size * 1.4, size * 0.08
                )
            )
        for s in spans:
            if s:
                x0, x1 = s
                _fill(row, x0, x1, body, width)
                _fill(row, x0 + (x1 - x0) * 0.72, x1, shade, width)
        hl = _ellipse_span(y, cx - size * 0.35, base_y - size * 1.25, size * 0.18, size * 0.3)
        if hl and any(s and s[0] <= hl[0] and hl[1] <= s[1] for s in spans):
            _fill(row, *hl, light, width)
        rows.append(row)
    return encode_png(width, height, rows)


# --- SVG ---------------------------------------------------------------------------------


def _hex(color: tuple) -> str:
    return "#%02x%02x%02x" % color


def avatar_svg(seed: str, key: str, initials: str) -> str:
    """Initials in a colored circle. No faces."""
    r = rng(seed, "avatar", key)
    bg = _hex(_hsl(r.uniform(0, 360), 0.45, 0.55))
    text = esc(initials[:3]) if initials else "·"
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">'
        f'<circle cx="32" cy="32" r="32" fill="{bg}"/>'
        f'<text x="32" y="33" text-anchor="middle" dominant-baseline="middle" fill="#fff" '
        f'font-family="system-ui,sans-serif" font-size="24" font-weight="600">{text}</text></svg>'
    )


def logo_svg(brand: str, key: str, color: str = "#111827") -> str:
    """A made-up mark (a shape) and the brand name."""
    r = rng("logo", key)
    mark = r.choice(
        [
            '<rect x="2" y="6" width="24" height="24" rx="7" fill="{c}"/><circle cx="14" cy="18" r="6" fill="#fff"/>',
            '<circle cx="14" cy="18" r="12" fill="{c}"/><rect x="9" y="13" width="10" height="10" rx="2" fill="#fff"/>',
            '<polygon points="14,4 26,30 2,30" fill="{c}"/><circle cx="14" cy="22" r="4" fill="#fff"/>',
        ]
    ).format(c=color)
    width = 40 + 14 * len(brand)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 36" width="{width}" height="36" role="img" '
        f'aria-label="{esc(brand)}">{mark}<text x="34" y="25" font-family="system-ui,sans-serif" font-size="20" '
        f'font-weight="800" fill="{color}">{esc(brand)}</text></svg>'
    )


def banner_svg(seed: str, key: str, width: int, height: int) -> str:
    """A wide gradient with soft shapes: the picture behind a banner's own text."""
    r = rng(seed, "banner", key)
    hue = r.uniform(0, 360)
    a, b = _hex(_hsl(hue, 0.6, 0.55)), _hex(_hsl((hue + 50) % 360, 0.65, 0.42))
    shapes = []
    for _ in range(6):
        x, y = r.uniform(0.45, 1.0) * width, r.uniform(-0.2, 1.1) * height
        rad = r.uniform(0.1, 0.45) * height
        shapes.append(
            f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rad:.0f}" fill="#fff" fill-opacity="{r.uniform(0.06, 0.2):.2f}"/>'
        )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
        'preserveAspectRatio="xMidYMid slice"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient></defs>'
        f'<rect width="{width}" height="{height}" fill="url(#g)"/>{"".join(shapes)}</svg>'
    )


PIN = "M12 2C8 2 5 5 5 9c0 5 7 13 7 13s7-8 7-13c0-4-3-7-7-7z"


def map_svg(seed: str, key: str, pins: int) -> str:
    """Streets, a river, a park and pins. Not a real place."""
    r = rng(seed, "map", key)
    w, h = 800, 480
    parts = [f'<rect width="{w}" height="{h}" fill="#eef0ea"/>']
    parts.append(
        f'<rect x="{r.randint(40, 500)}" y="{r.randint(40, 300)}" width="180" height="110" rx="12" fill="#d5e8cf"/>'
    )
    y0 = r.randint(80, 400)
    parts.append(
        f'<path d="M0 {y0} C {w * 0.3:.0f} {y0 - 90} {w * 0.6:.0f} {y0 + 90} {w} {y0 - 30}" '
        'stroke="#b9d3e8" stroke-width="22" fill="none"/>'
    )
    for x in range(60, w, r.randint(90, 130)):
        parts.append(f'<line x1="{x}" y1="0" x2="{x + r.randint(-40, 40)}" y2="{h}" stroke="#fff" stroke-width="6"/>')
    for y in range(50, h, r.randint(80, 110)):
        parts.append(f'<line x1="0" y1="{y}" x2="{w}" y2="{y + r.randint(-30, 30)}" stroke="#fff" stroke-width="5"/>')
    for _ in range(max(0, min(40, pins))):
        x, y = r.randint(20, w - 40), r.randint(10, h - 40)
        pin = f'<path d="{PIN}" fill="#d94a38"/><circle cx="12" cy="9" r="3" fill="#fff"/>'
        parts.append(f'<g transform="translate({x} {y})">{pin}</g>')
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{"".join(parts)}</svg>'
    )


# Outline icons on a 24-unit grid (drawn here, not copied from an icon set).
ICONS = {
    "i-star": '<path d="M12 2.5l2.9 6 6.6.9-4.8 4.6 1.2 6.5L12 17.4l-5.9 3.1 1.2-6.5L2.5 9.4l6.6-.9z" '
    'fill="currentColor"/>',
    "i-heart": '<path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/>',
    "i-cart": '<path d="M3 4h2l2.4 10.4a1 1 0 0 0 1 .8h8.9a1 1 0 0 0 1-.8L20 8H6.2"/><circle cx="9" cy="19" r="1.4"/>'
    '<circle cx="17" cy="19" r="1.4"/>',
    "i-search": '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/>',
    "i-user": '<circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/>',
    "i-menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
    "i-chevron": '<path d="M9 5l7 7-7 7"/>',
    "i-pin": f'<path d="{PIN}"/><circle cx="12" cy="9" r="2.5"/>',
    "i-bell": '<path d="M6 16V11a6 6 0 0 1 12 0v5l1.5 2h-15z"/><path d="M10 20.5a2 2 0 0 0 4 0"/>',
    "i-close": '<path d="M6 6l12 12M18 6L6 18"/>',
    "i-truck": '<path d="M3 6h11v10H3zM14 10h4l3 3v3h-7"/><circle cx="7" cy="18" r="1.6"/>'
    '<circle cx="17" cy="18" r="1.6"/>',
    "i-shield": '<path d="M12 3l7 3v5c0 5-3.5 8.5-7 10-3.5-1.5-7-5-7-10V6z"/>',
    "i-globe": '<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c3 3 3 14 0 17M12 3.5c-3 3-3 14 0 17"/>',
    "i-chat": '<path d="M4 5h16v11H9l-5 4z"/>',
    "i-share": '<circle cx="6" cy="12" r="2.2"/><circle cx="18" cy="6" r="2.2"/><circle cx="18" cy="18" r="2.2"/>'
    '<path d="M8 11l8-4M8 13l8 4"/>',
    "i-filter": '<path d="M4 5h16l-6 7.5V19l-4 2v-8.5z"/>',
    "i-clock": '<circle cx="12" cy="12" r="8.5"/><path d="M12 7v5l3.5 2"/>',
    "i-check": '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    "i-phone": '<rect x="7" y="2.5" width="10" height="19" rx="2"/><path d="M11 18.5h2"/>',
    "i-mail": '<rect x="3" y="5.5" width="18" height="13" rx="1.5"/><path d="M3.5 6.5l8.5 7 8.5-7"/>',
    "i-camera": '<rect x="3" y="7" width="18" height="13" rx="2"/><circle cx="12" cy="13.5" r="3.5"/>'
    '<path d="M8 7l1.5-2.5h5L16 7"/>',
    "i-play": '<rect x="2.5" y="5" width="19" height="14" rx="3.5"/><path d="M10 9v6l5-3z" fill="currentColor"/>',
    "i-feed": '<path d="M5 5a14 14 0 0 1 14 14M5 11a8 8 0 0 1 8 8"/><circle cx="6" cy="18" r="1.4"/>',
    "i-grid": '<rect x="4" y="4" width="7" height="7"/><rect x="13" y="4" width="7" height="7"/>'
    '<rect x="4" y="13" width="7" height="7"/><rect x="13" y="13" width="7" height="7"/>',
    "i-list": '<path d="M9 6h11M9 12h11M9 18h11M4.5 6h.5M4.5 12h.5M4.5 18h.5"/>',
    "i-home": '<path d="M4 11l8-6.5 8 6.5V20h-5v-5H9v5H4z"/>',
    "i-plus": '<path d="M12 5v14M5 12h14"/>',
    "i-minus": '<path d="M5 12h14"/>',
    "i-eye": '<path d="M2.5 12s3.5-6.5 9.5-6.5 9.5 6.5 9.5 6.5-3.5 6.5-9.5 6.5S2.5 12 2.5 12z"/>'
    '<circle cx="12" cy="12" r="2.8"/>',
    "i-tag": '<path d="M3.5 12.5V4h8.5l8.5 8.5-8.5 8.5z"/><circle cx="8" cy="8.5" r="1.4"/>',
}


@functools.lru_cache(maxsize=1)
def sprite() -> str:
    """All icons as ``<symbol>`` elements, used with ``<svg><use href="#i-star"/></svg>``."""
    symbols = "".join(
        f'<symbol id="{name}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
        f'stroke-linecap="round" stroke-linejoin="round">{body}</symbol>'
        for name, body in ICONS.items()
    )
    return f'<svg xmlns="http://www.w3.org/2000/svg" style="display:none" aria-hidden="true">{symbols}</svg>'


ICON_ATTRS = (
    'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
    'stroke-linecap="round" stroke-linejoin="round"'
)


def inline_icon(name: str) -> str:
    """One icon's shapes, to be written straight into an ``<svg>`` (a site without a sprite)."""
    return ICONS[name]


def favicon_svg() -> str:
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="8" '
        'fill="#111827"/><circle cx="16" cy="16" r="7" fill="#fff"/></svg>'
    )


# --- addresses ---------------------------------------------------------------------------------


def photo_url(form: str, key: str, width: Optional[int] = None, height: Optional[int] = None) -> str:
    """A photo address in a common form: a plain static file, a sized file, or a CDN with a size query (two kinds)."""
    if form == "static":
        return f"/static/img/p/{key}.png"
    if form == "sized":
        return f"/static/img/p/{key}_{width}x{height or width}.png"
    if form == "cdn":
        query = f"w={width or PHOTO_DEFAULT}" + (f"&h={height}" if height else "") + "&q=80"
        return f"/cdn/i/{key[:2]}/{key}.png?{query}"
    if form == "media":  # an image service with named size parameters
        query = f"width={width or PHOTO_DEFAULT}" + (f"&height={height}" if height else "") + "&fit=cover"
        return f"/cdn/media/v2/{key}.png?{query}"
    raise ValueError(form)


def image_path(url: str) -> str:
    """The address without its size query: what a page shows, whatever size the browser picks."""
    return url.split("?", 1)[0]


def _size(value: object, default: int) -> Optional[int]:
    try:
        n = int(str(value)) if value is not None else default
    except ValueError:
        return None
    return n if SIZE_RANGE[0] <= n <= SIZE_RANGE[1] else None


_STATIC_PHOTO = re.compile(rf"^/static/img/p/({_HEX_KEY})(?:_(\d{{1,5}})x(\d{{1,5}}))?\.png$")
_CDN_PHOTO = re.compile(rf"^/cdn/i/([0-9a-f]{{2}})/({_HEX_KEY})\.png$")
_MEDIA_PHOTO = re.compile(rf"^/cdn/media/v2/({_HEX_KEY})\.png$")
_AVATAR = re.compile(rf"^/static/avatar/({_WORD_KEY})\.svg$")
_BANNER = re.compile(rf"^/static/banner/({_WORD_KEY})_(\d{{1,5}})x(\d{{1,5}})\.svg$")
_MAP = re.compile(rf"^/static/map/({_WORD_KEY})\.svg$")

PNG = "image/png"
SVG = "image/svg+xml"


def resolve(seed: str, path: str, query: dict) -> Optional[tuple]:
    """(content type, bytes) for an image address, or None when it is not one."""
    m = _STATIC_PHOTO.match(path)
    if m:
        key, w, h = m.group(1), m.group(2), m.group(3)
        if w is None:
            return PNG, photo_png(seed, key, PHOTO_DEFAULT, PHOTO_DEFAULT)
        width, height = _size(w, 0), _size(h, 0)
        return (PNG, photo_png(seed, key, width, height)) if width and height else None
    m = _CDN_PHOTO.match(path)
    if m:
        if m.group(2)[:2] != m.group(1):
            return None
        width = _size(query.get("w"), PHOTO_DEFAULT)
        height = _size(query.get("h"), width or PHOTO_DEFAULT)
        return (PNG, photo_png(seed, m.group(2), width, height)) if width and height else None
    m = _MEDIA_PHOTO.match(path)
    if m:
        width = _size(query.get("width"), PHOTO_DEFAULT)
        height = _size(query.get("height"), width or PHOTO_DEFAULT)
        return (PNG, photo_png(seed, m.group(1), width, height)) if width and height else None
    m = _AVATAR.match(path)
    if m:
        return SVG, avatar_svg(seed, m.group(1), str(query.get("i", ""))[:3]).encode("utf-8")
    m = _BANNER.match(path)
    if m:
        width, height = _size(m.group(2), 0), _size(m.group(3), 0)
        return (SVG, banner_svg(seed, m.group(1), width, height).encode("utf-8")) if width and height else None
    m = _MAP.match(path)
    if m:
        raw = str(query.get("n", "6"))
        pins = min(40, int(raw)) if raw.isdigit() else 6
        return SVG, map_svg(seed, m.group(1), pins).encode("utf-8")
    if path == "/static/icons.svg":
        return SVG, sprite().encode("utf-8")
    if path == "/favicon.svg":
        return SVG, favicon_svg().encode("utf-8")
    return None
