"""Rentals and stays in Japanese: listing cards, a list next to a map and an inn table."""

from __future__ import annotations

from .. import data as D
from .frame import SERIF, CJK, Look, palette  # noqa: F401
from .skeleton import RecordForm, Skeleton
from .model import Field, Page, Site

SITE = Site("stay", "ラボ不動産", "ja", "架空の物件情報です（実在しません）", "/bukken/", style="bem")

TITLE = Field("title", {"ja": "物件名"}, "title")
RENT = Field("price", {"ja": "賃料"}, "amt", numeric=True, labeled=True)
OLD_RENT = Field("list_price", {"ja": "値下げ前"}, "amt", numeric=True, labeled=True)
AREA = Field("area", {"ja": "面積"}, "measure", numeric=True)
STATION = Field("station", {"ja": "最寄り駅"}, "place")
WALK = Field("walk", {"ja": "駅から"}, "place", numeric=True)
RENT_PLAIN = Field("price", {"ja": "賃料"}, "amt", numeric=True)
NIGHT = Field("price", {"ja": "1泊"}, "amt", numeric=True)
RATING = Field("rating", {"ja": "評価"}, "score", numeric=True)
ROOMS = Field("rooms", {"ja": "残り部屋"}, "count", numeric=True)
BUILT = Field("built", {"ja": "築年数"}, "measure", numeric=True)
CHECKIN = Field("checkin", {"ja": "チェックイン"}, "note", numeric=True)


def _home(r, today, taken):
    station = r.choice(D.JA_STATIONS)
    walk = r.randint(2, 18)
    title = D.unique(
        lambda r: f"{r.choice(D.JA_STATIONS)}{r.choice(D.JA_LAYOUTS)}{r.choice(D.JA_KINDS)} {r.randint(101, 912)}号室",
        r,
        taken,
    )
    rent = r.randint(48, 190) * 1000
    return {
        "title": title,
        "title_long": f"{title}（ペット相談・南向き）",
        "price": D.Money(rent, "JPY"),
        "list_price": D.Money(rent + r.choice([3000, 5000, 8000]), "JPY"),
        "area": D.Area(r.randint(180, 720) / 10),
        "station": f"{station}駅",
        "walk": f"徒歩{walk}分",
        "built": f"築{r.randint(1, 40)}年",
    }


def _inn(r, today, taken):
    title = D.unique(
        lambda r: f"{r.choice(D.JA_HOTEL_NAMES)}{r.choice(D.JA_HOTELS)} {r.choice(D.JA_STATIONS)}", r, taken
    )
    return {
        "title": title,
        "title_long": f"{title}（朝食付きプランあり）",
        "price": D.Money(r.randint(45, 380) * 100, "JPY"),
        "rating": f"{r.randint(30, 50) / 10:.1f}",
        "rooms": r.randint(1, 12),
        "checkin": f"{r.choice([14, 15, 16])}:00",
    }


def _lookalike(r, today, taken):
    """A home in a side list: same shape as a record, never one of them."""
    title = D.unique(
        lambda r: f"{r.choice(D.JA_STATIONS)}{r.choice(D.JA_LAYOUTS)}{r.choice(D.JA_KINDS)} {r.randint(101, 912)}号室",
        r,
        taken,
    )
    return {"title": title, "price": D.fmt_money(D.Money(r.randint(48, 190) * 1000, "JPY"))}


SKELETON = Skeleton(
    name="rental",
    blocks=(
        "skip",
        "header:tabs",
        "crumbs",
        "search:rental",
        "@content",
        "footer:rental",
        "cookie:center",
        "layer:conditions",
    ),
    frame="right",
    side=("stay-map",),
    main=("heading", "above", "content", "pager", "rails"),
    above="summary",
    rails="below",
    tags="div",
    wraps=("result", "result-body"),
    root="container",
    record=RecordForm(
        card_tag="article",
        card_list="div",
        list_tag="li",
        list_box="ol",
        list_shape="stack",
        fields_as="cells",
        table_box="figure",
    ),
    sprite="start",
    rail_form="strip",
)


LOOK = Look(
    palette=palette(
        "#e8590c",
        "#2b8a3e",
        font=CJK,
        size="14px",
        ink="#333",
        muted="#777",
        bg="#fbf8f4",
        soft="#fff4e6",
        line="#eadfd2",
        radius=6,
        top=("#fff4e6", "#7a4a1d"),
        foot=("#3b2a1a", "#eadfd2"),
        menu=("#e8590c", "#fff"),
    ),
    categories=("賃貸", "売買", "新築マンション", "中古マンション", "一戸建て", "土地", "店舗・事務所", "特集"),
    words=tuple(D.JA_STATIONS) + tuple(D.JA_LAYOUTS),
    brands=tuple(f"{s}駅" for s in D.JA_STATIONS[:8]),
    swatches=(),
    lookalike=_lookalike,
    skeleton=SKELETON,
    hero_pages=("stay/listings",),
    filter_pages=("stay/listings", "stay/map"),
    logo_color="#e8590c",
    cart=False,
    primary=("add_to_cart", "i-mail"),
    rating_filter=False,
    extra_css="""
.{menu-link}{color:#fff}
.{menu-top}:hover>.{menu-link}{color:#fff;text-decoration:underline}
.{card} .{pic},.{card} .{photo}{aspect-ratio:4/3;object-fit:cover}
.{amt}{color:#d6336c;font-size:1.05em}
.{map}{background-size:cover;background-position:center;border-radius:var(--radius);min-height:280px}
""",
)


PAGES = [
    Page(
        "stay/listings",
        "stay",
        "/chintai",
        "ja",
        "賃貸物件一覧",
        "cards",
        (TITLE, RENT, OLD_RENT, AREA, STATION),
        _home,
        count=12,
        pair=("price", "list_price"),
        droppable="station",
        extra=BUILT,
        targets=("price", "area"),
        image="picture",
    ),
    Page(
        "stay/map",
        "stay",
        "/map",
        "ja",
        "地図から探す",
        "list",
        (TITLE, RENT_PLAIN, AREA, WALK),
        _home,
        count=10,
        sidebar="最近見た物件",
        main_heading="この地域の物件",
        droppable="walk",
        extra=BUILT,
        targets=("price",),
        image="lazy",
        map=True,
    ),
    Page(
        "stay/hotels",
        "stay",
        "/yado",
        "ja",
        "宿を探す",
        "table",
        (Field("title", {"ja": "宿名"}, "title"), NIGHT, RATING, ROOMS),
        _inn,
        count=10,
        swap_columns=("price", "rating"),
        droppable="rooms",
        extra=CHECKIN,
        targets=("price", "rating"),
    ),
]
