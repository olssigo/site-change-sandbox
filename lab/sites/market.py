"""An open marketplace in Thai: a product grid, a flash sale, a seller's shop and a product page.

Thai runs its words together without spaces; dates use the Buddhist year; some counts are written
in Thai digits.
"""

from __future__ import annotations

from .. import data as D
from .frame import Look, palette
from .skeleton import RecordForm, Skeleton
from .model import Field, Page, Site

SITE = Site("market", "ตลาดแล็บ", "th", "เว็บไซต์ทดสอบ · ข้อมูลสมมติ ไม่มีร้านค้าจริง", "/i/", style="module")

THAI = 'system-ui,-apple-system,"Thonburi","Noto Sans Thai","Leelawadee UI",Tahoma,sans-serif'

TITLE = Field("title", {"th": "ชื่อสินค้า"}, "title")
PRICE = Field("price", {"th": "ราคา"}, "amt", numeric=True)
LIST_PRICE = Field("list_price", {"th": "ราคาปกติ"}, "amt", numeric=True)
SOLD = Field("sold", {"th": "ยอดขาย"}, "count")
PLACE = Field("place", {"th": "ส่งจาก"}, "place")
RATING = Field("rating", {"th": "คะแนน"}, "score", numeric=True)
LEFT = Field("left", {"th": "คงเหลือ"}, "stock")  # written in Thai digits
ENDS = Field("ends", {"th": "สิ้นสุดใน"}, "time", numeric=True)
LISTED = Field("listed", {"th": "วางขายเมื่อ"}, "when", numeric=True)
SHOP = Field("shop", {"th": "ร้านค้า"}, "who")
WARRANTY = Field("warranty", {"th": "การรับประกัน"}, "note")


def _title(r) -> str:
    return f"{r.choice(D.TH_THINGS)}{r.choice(D.TH_FEATURES)}{r.choice(D.TH_COLORS)}{r.choice(D.TH_SIZES)}"


def _shop_name(r) -> str:
    return f"ร้าน{r.choice(D.TH_SHOP_A)}{r.choice(D.TH_SHOP_B)}"


def _item(r, today, taken):
    title = D.unique(_title, r, taken)
    price = r.randint(39, 2490)
    sold = r.randint(12, 9800)
    return {
        "title": title,
        "title_long": f"{title}พร้อมส่งของแท้100%",
        "price": D.Money(price, "THB"),
        "list_price": D.Money(price + r.choice([60, 100, 150, 300, 500]), "THB"),
        "sold": f"ขายแล้ว {D.fmt_int(sold, 'th')} ชิ้น",
        "place": r.choice(D.TH_PLACES),
        "rating": f"{r.randint(38, 50) / 10:.1f}",
        "left": f"เหลือ {D.thai_digits(str(r.randint(2, 40)))} ชิ้น",
        "ends": f"{r.randint(0, 5):02d}:{r.randint(0, 59):02d}:{r.randint(0, 59):02d}",
        "listed": D.days_ago(today, r, 0, 60),
        "shop": _shop_name(r),
        "warranty": f"รับประกัน {r.choice([7, 15, 30])} วัน",
    }


def _lookalike(r, today, taken):
    """A product in a side list: same shape as a record, never one of them."""
    title = D.unique(_title, r, taken)
    return {"title": title, "price": D.fmt_money(D.Money(r.randint(39, 2490), "THB")), "rating": r.randint(38, 50) / 10}


SKELETON = Skeleton(
    name="marketplace",
    blocks=("promo", "header:market", "@content", "footer:market", "tabbar"),
    frame="single",
    side=(),
    main=(
        "category-bar",
        "banner",
        "flash",
        "rails",
        "crumbs-inline",
        "heading",
        "above",
        "content",
        "pager",
        "discover",
    ),
    above="sort",
    rails="above",
    tags="mixed",
    wraps=("mk-col",),
    record=RecordForm(link_all=True, list_tag="div", list_box="div"),
    sprite="inline",
    rail_form="strip",
)


LOOK = Look(
    palette=palette(
        "#0b7a75",
        "#f76707",
        font=THAI,
        size="14px",
        ink="#212529",
        muted="#6c757d",
        bg="#f5f5f5",
        soft="#e6f4f3",
        line="#e3e3e3",
        radius=4,
        top=("#0b7a75", "#e6f4f3"),
        foot=("#1d2b2a", "#c9d6d5"),
        head_bg="#0e8d87",
        menu=("#fff", "#212529"),
        star="#f76707",
    ),
    categories=("แฟชั่น", "ของใช้ในบ้าน", "อิเล็กทรอนิกส์", "ความงาม", "กีฬา", "แม่และเด็ก", "อาหาร", "สัตว์เลี้ยง"),
    words=tuple(D.TH_THINGS),
    brands=tuple(f"ร้าน{a}{b}" for a in D.TH_SHOP_A[:4] for b in D.TH_SHOP_B[:2]),
    swatches=(("สีดำ", "#222"), ("สีขาว", "#fff"), ("สีครีม", "#f3e9d2"), ("สีชมพู", "#f4a6c1"), ("สีเทา", "#adb5bd")),
    lookalike=_lookalike,
    skeleton=SKELETON,
    hero_pages=("market/products", "market/flash"),
    filter_pages=("market/products", "market/flash", "market/shop", "market/product"),
    logo_color="#fff",
    extra_css="""
.{header}{color:#fff}
.{hdr-action}{color:#fff}
.{search}{border-color:#fff}
.{amt}{color:var(--accent);font-weight:700}
.{stock}{color:#c92a2a;font-size:12.5px}
.{time}{font-variant-numeric:tabular-nums;background:#212529;color:#fff;border-radius:3px;padding:0 .3rem}
.{card} .{pic},.{card} .{photo}{aspect-ratio:1/1;object-fit:cover}
""",
)


PAGES = [
    Page(
        "market/products",
        "market",
        "/products",
        "th",
        "สินค้าแนะนำวันนี้",
        "cards",
        (TITLE, PRICE, SOLD, PLACE, RATING),
        _item,
        count=12,
        droppable="place",
        extra=SHOP,
        targets=("price",),
        image="picture",
    ),
    Page(
        "market/flash",
        "market",
        "/flash-sale",
        "th",
        "แฟลชเซลล์",
        "list",
        (TITLE, PRICE, LIST_PRICE, LEFT, ENDS),
        _item,
        count=10,
        pair=("price", "list_price"),
        paginated=True,
        droppable="left",
        extra=SOLD,
        targets=("price", "ends"),
        image="lazy",
    ),
    Page(
        "market/shop",
        "market",
        "/shop/baan-suay",
        "th",
        "ร้านบ้านสวยช็อป",
        "list",
        (TITLE, PRICE, LISTED, SOLD),
        _item,
        count=10,
        date_field="listed",
        sidebar="สินค้าจากร้านอื่น",
        main_heading="สินค้าทั้งหมดในร้าน",
        droppable="sold",
        extra=RATING,
        targets=("price", "listed"),
        image="plain",
    ),
    Page(
        "market/product",
        "market",
        "/product/kaew-nam",
        "th",
        "รายละเอียดสินค้า",
        "detail",
        (TITLE, PRICE, LIST_PRICE, SOLD, SHOP, RATING),
        _item,
        count=1,
        pair=("price", "list_price"),
        who_field="shop",
        droppable="rating",
        extra=WARRANTY,
        targets=("price",),
        image="sized",
    ),
]
