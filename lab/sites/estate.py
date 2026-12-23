"""Rentals and second-hand goods in Vietnamese: listing cards, a list beside a map and a listing page.

The map page sends letters with tone marks decomposed (Unicode NFD), as some real sites do.
"""

from __future__ import annotations

from .. import data as D
from .frame import Look, palette
from .skeleton import RecordForm, Skeleton
from .model import Field, Page, Site

SITE = Site(
    "estate", "Nhà Lab", "vi", "Trang thử nghiệm · dữ liệu giả lập, không có tin đăng thật", "/tin/", style="cssinjs"
)

TITLE = Field("title", {"vi": "Tiêu đề"}, "title")
PRICE = Field("price", {"vi": "Giá thuê"}, "amt", numeric=True, labeled=True)
OLD_PRICE = Field("list_price", {"vi": "Giá cũ"}, "amt", numeric=True, labeled=True)
PRICE_PLAIN = Field("price", {"vi": "Giá thuê"}, "amt", numeric=True)
AREA = Field("area", {"vi": "Diện tích"}, "measure", numeric=True)
PLACE = Field("place", {"vi": "Khu vực"}, "place")
POSTED = Field("posted", {"vi": "Ngày đăng"}, "when", numeric=True)
ROOMS = Field("rooms", {"vi": "Phòng ngủ"}, "count", numeric=True)
FACING = Field("facing", {"vi": "Hướng nhà"}, "note")


def _title(r) -> str:
    kind = r.choice(D.VI_KINDS)
    return f"Cho thuê {kind} {r.choice(D.VI_FEATURES)}, {r.choice(D.VI_PLACES)}"


def _home(r, today, taken):
    title = D.unique(_title, r, taken)
    rent = r.randint(15, 250) * 100_000
    return {
        "title": title,
        "title_long": f"{title} (chính chủ, vào ở ngay)",
        "price": D.Money(rent, "VND"),
        "list_price": D.Money(rent + r.choice([300_000, 500_000, 1_000_000]), "VND"),
        "area": D.Area(r.randint(18, 120)),
        "place": r.choice(D.VI_PLACES),
        "posted": D.days_ago(today, r, 0, 30),
        "rooms": f"{r.randint(1, 4)} PN",
        "facing": f"Hướng {r.choice(['Đông', 'Tây', 'Nam', 'Bắc', 'Đông Nam', 'Tây Bắc'])}",
    }


def _lookalike(r, today, taken):
    """Second-hand goods in a side list: shaped like a listing, never one of them."""
    title = D.unique(lambda r: f"{r.choice(D.VI_GOODS)} {r.choice(D.VI_GOODS_NOTE)}", r, taken)
    return {"title": title, "price": D.fmt_money(D.Money(r.randint(3, 90) * 50_000, "VND"))}


SKELETON = Skeleton(
    name="property",
    blocks=(
        "topbar:estate",
        "skip",
        "header:estate",
        "search:estate",
        "crumbs",
        "@content",
        "areas:estate",
        "footer:estate",
        "chat",
    ),
    frame="left",
    side=("estate-map",),
    main=("heading", "above", "content", "pager", "e-loan", "rails"),
    above="chips",
    rails="below",
    tags="mixed",
    record=RecordForm(link_all=True, list_tag="div", list_box="div", fields_as="rows", list_heading="h4"),
    sprite="inline",
    rail_form="cards",
)


LOOK = Look(
    palette=palette(
        "#1f6f50",
        "#e67700",
        size="15px",
        ink="#1b1e21",
        muted="#6b7280",
        bg="#f4f6f5",
        soft="#e7f2ec",
        line="#dfe5e2",
        radius=10,
        top=("#163d2e", "#cfe3d8"),
        foot=("#14261f", "#c3d1ca"),
        menu=("#fff", "#1b1e21"),
    ),
    categories=("Nhà đất bán", "Nhà đất cho thuê", "Dự án", "Phòng trọ", "Đồ cũ", "Xe cộ", "Nội thất", "Tin tức"),
    words=tuple(D.VI_FEATURES) + tuple(D.VI_GOODS),
    brands=tuple(D.VI_PLACES),
    swatches=(),
    lookalike=_lookalike,
    skeleton=SKELETON,
    hero_pages=("estate/listings",),
    filter_pages=("estate/listings", "estate/map"),
    logo_color="#1f6f50",
    cart=False,
    primary=("add_to_cart", "i-chat"),
    rating_filter=False,
    extra_css="""
.{amt}{color:#c92a2a;font-weight:700}
.{measure}{font-weight:600}
.{card} .{pic},.{card} .{photo}{aspect-ratio:4/3;object-fit:cover}
.{map}{background-size:cover;background-position:center;border-radius:var(--radius);min-height:300px}
""",
)


PAGES = [
    Page(
        "estate/listings",
        "estate",
        "/cho-thue",
        "vi",
        "Nhà đất cho thuê",
        "cards",
        (TITLE, PRICE, AREA, PLACE, POSTED),
        _home,
        count=12,
        date_field="posted",
        paginated=True,
        droppable="place",
        extra=ROOMS,
        targets=("price", "area"),
        image="picture",
    ),
    Page(
        "estate/map",
        "estate",
        "/ban-do",
        "vi",
        "Tìm theo bản đồ",
        "list",
        (TITLE, PRICE_PLAIN, AREA, PLACE),
        _home,
        count=10,
        sidebar="Tin đã xem gần đây",
        main_heading="Tin đăng trong khu vực",
        droppable="place",
        extra=POSTED,
        targets=("price",),
        image="lazy",
        map=True,
        nfd=True,
    ),
    Page(
        "estate/listing",
        "estate",
        "/chi-tiet/can-ho-lac-hong",
        "vi",
        "Chi tiết tin đăng",
        "detail",
        (TITLE, PRICE, OLD_PRICE, AREA, PLACE, ROOMS, POSTED),
        _home,
        count=1,
        pair=("price", "list_price"),
        date_field="posted",
        droppable="rooms",
        extra=FACING,
        targets=("price", "area"),
        image="sized",
    ),
]
