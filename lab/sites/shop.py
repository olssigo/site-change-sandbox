"""A shop: product grid, a paginated sale list, a product page, a comparison table and reviews."""

from __future__ import annotations

from .. import data as D
from .frame import Look
from .skeleton import RecordForm, Skeleton
from .model import Field, Page, Site

SITE = Site("shop", "Labmart", "en", "Everyday goods at made-up prices", "/p/", style="utility")

TITLE = Field("title", {"en": "Product", "de": "Produkt"}, "title")
PRICE = Field("price", {"en": "Now", "de": "Jetzt"}, "amt", numeric=True, labeled=True)
LIST_PRICE = Field("list_price", {"en": "Was", "de": "Vorher"}, "amt", numeric=True, labeled=True)
SELLER = Field("seller", {"en": "Sold by", "de": "Verkauft von"}, "who")
RATING = Field("rating", {"en": "Rating", "de": "Bewertung"}, "score", numeric=True)
STOCK = Field("stock", {"en": "In stock", "de": "Auf Lager"}, "stock", numeric=True)
ENDS = Field("ends", {"en": "Ends", "de": "Endet"}, "when", numeric=True)
SKU = Field("sku", {"en": "SKU", "de": "Artikelnummer"}, "code")
SHIPPING = Field("shipping", {"en": "Shipping", "de": "Versand"}, "note")
WEIGHT = Field("weight", {"en": "Weight", "de": "Gewicht"}, "measure", numeric=True)
BATTERY = Field("battery", {"en": "Battery", "de": "Akku"}, "measure", numeric=True)
WARRANTY = Field("warranty", {"en": "Warranty", "de": "Garantie"}, "measure")
REVIEWER = Field("reviewer", {"en": "By", "de": "Von"}, "who")
STARS = Field("stars", {"en": "Stars", "de": "Sterne"}, "score", numeric=True)
DATE = Field("date", {"en": "Date", "de": "Datum"}, "when", numeric=True)
HELPFUL = Field("helpful", {"en": "Helpful", "de": "Hilfreich"}, "count", numeric=True)
VERIFIED = Field("verified", {"en": "Purchase", "de": "Kauf"}, "flag")

EXTRAS = ["gift box edition", "two-pack", "with travel pouch", "2027 model in recycled materials", "limited color run"]


def _name(r):
    return f"{r.choice(D.EN_ADJ)} {r.choice(D.EN_PRODUCT)} {r.choice('KLMRSTV')}-{r.randint(100, 999)}"


def _priced(r, today, taken):
    title = D.unique(_name, r, taken)
    price = D.usd(r, 9, 240)
    list_price = D.Money(round(price.amount * r.choice([1.2, 1.3, 1.5])) + 0.99, "USD")
    return {
        "title": title,
        "title_long": f"{title}, {r.choice(EXTRAS)}",
        "price": price,
        "list_price": list_price,
        "seller": f"{D.made_up_word(r)} {r.choice(D.EN_SELLERS_SUFFIX)}",
        "rating": f"{r.randint(30, 50) / 10:.1f}",
        "stock": r.randint(0, 240),
        "ends": D.days_ahead(today, r, 1, 14),
        "sku": f"LM-{r.randint(10000, 99999)}",
        "shipping": r.choice(["Ships in 1–2 days", "Ships in 3–5 days", "Ships next week"]),
        "weight": f"{r.randint(2, 40) / 10:.1f} kg",
        "battery": f"{r.randint(4, 40)} h",
        "warranty": r.choice(["1 year", "2 years", "3 years"]),
    }


def _review(r, today, taken):
    title = D.unique(
        lambda r: f"{r.choice(D.EN_REVIEW)}: {r.choice(D.EN_PRODUCT).lower()} {r.randint(2, 99)}", r, taken
    )
    return {
        "title": title,
        "title_long": f"{title} (long review, photos inside)",
        "reviewer": D.byline(r),
        "stars": f"{r.randint(1, 5)}/5",
        "date": D.days_ago(today, r, 0, 60),
        "helpful": r.randint(0, 3400),
        "verified": r.choice(["Verified purchase", "Gift"]),
    }


def _lookalike(r, today, taken):
    """A product in a "customers also viewed" row: same shape as a record, never one of them."""
    return {
        "title": D.unique(_name, r, taken),
        "price": D.fmt_money(D.usd(r, 9, 240)),
        "rating": f"{r.randint(30, 50) / 10:.1f}",
    }


_BRANDS = D.rng("shop", "brands")
# A shop built as one app: everything sits in the app's mount box; filters on the left, cards in a list.
SKELETON = Skeleton(
    name="store",
    blocks=(
        "skip",
        "topbar",
        "header",
        "menu",
        "notice",
        "crumbs",
        "hero",
        "@content",
        "trending",
        "newsletter",
        "footer",
        "cookie",
        "chat",
    ),
    frame="left",
    side=("filters",),
    main=("heading", "above", "content", "pager", "rails"),
    above="sort",
    rails="below",
    tags="semantic",
    wraps=("results",),
    record=RecordForm(card_tag="li", card_list="ul"),
    root="app",
    sprite="root-end",
)

LOOK = Look(
    palette={
        "--font": 'system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",sans-serif',
        "--size": "15px",
        "--ink": "#1f2328",
        "--muted": "#667085",
        "--bg": "#f6f7f9",
        "--card-bg": "#fff",
        "--soft": "#eef2f4",
        "--line": "#e4e7ec",
        "--line-strong": "#cfd4dc",
        "--link": "#0b5cad",
        "--brand": "#0f766e",
        "--accent": "#e8590c",
        "--star": "#f59f00",
        "--radius": "12px",
        "--radius-lg": "16px",
        "--btn-radius": "10px",
        "--pill": "999px",
        "--shadow": "0 1px 2px rgba(16,24,40,.06)",
        "--shadow-lg": "0 12px 32px rgba(16,24,40,.16)",
        "--top-bg": "#0b3d39",
        "--top-ink": "#d8f3ee",
        "--head-bg": "#fff",
        "--menu-bg": "#fff",
        "--menu-ink": "#1f2328",
        "--foot-bg": "#0d2321",
        "--foot-ink": "#cfe3df",
    },
    categories=("Electronics", "Home & Living", "Kitchen", "Fashion", "Beauty", "Sports & Outdoors", "Toys", "Garden"),
    words=tuple(D.EN_PRODUCT),
    brands=tuple(f"{D.made_up_word(_BRANDS)} {_BRANDS.choice(D.EN_SELLERS_SUFFIX)}" for _ in range(8)),
    swatches=(
        ("Black", "#1f2328"),
        ("White", "#f5f5f5"),
        ("Gray", "#9aa1ab"),
        ("Navy", "#1e3a8a"),
        ("Teal", "#0f766e"),
        ("Red", "#c92a2a"),
        ("Orange", "#e8590c"),
        ("Yellow", "#f2c94c"),
        ("Green", "#2b8a3e"),
        ("Pink", "#e64980"),
    ),
    lookalike=_lookalike,
    skeleton=SKELETON,
    hero_pages=("shop/products", "shop/sale"),
    filter_pages=("shop/products", "shop/sale", "shop/reviews"),
    logo_color="#0f766e",
)

PAGES = [
    Page(
        "shop/products",
        "shop",
        "/products",
        "en",
        "All products",
        "cards",
        (TITLE, PRICE, LIST_PRICE, SELLER, RATING),
        _priced,
        count=12,
        pair=("price", "list_price"),
        who_field="seller",
        droppable="rating",
        extra=STOCK,
        targets=("price",),
        image="picture",
    ),
    Page(
        "shop/sale",
        "shop",
        "/sale",
        "en",
        "On sale this week",
        "list",
        (TITLE, PRICE, LIST_PRICE, ENDS),
        _priced,
        count=10,
        pair=("price", "list_price"),
        date_field="ends",
        paginated=True,
        extra=SELLER,
        targets=("price", "ends"),
        image="lazy",
    ),
    Page(
        "shop/product",
        "shop",
        "/product/linen-throw",
        "en",
        "Product details",
        "detail",
        (TITLE, PRICE, LIST_PRICE, SKU, STOCK, SHIPPING),
        _priced,
        count=1,
        pair=("price", "list_price"),
        droppable="shipping",
        extra=WARRANTY,
        targets=("price", "stock"),
        image="sized",
    ),
    Page(
        "shop/compare",
        "shop",
        "/compare",
        "en",
        "Compare headphones",
        "table",
        (
            Field("title", {"en": "Model", "de": "Modell"}, "title"),
            Field("price", {"en": "Price", "de": "Preis"}, "amt", numeric=True),
            WEIGHT,
            BATTERY,
            RATING,
        ),
        _priced,
        count=10,
        swap_columns=("weight", "battery"),
        droppable="rating",
        extra=WARRANTY,
        targets=("price", "battery"),
    ),
    Page(
        "shop/reviews",
        "shop",
        "/reviews",
        "en",
        "Latest reviews",
        "list",
        (Field("title", {"en": "Review", "de": "Bewertung"}, "title"), REVIEWER, STARS, DATE, HELPFUL),
        _review,
        count=12,
        date_field="date",
        who_field="reviewer",
        droppable="stars",
        extra=VERIFIED,
        targets=("helpful", "date"),
    ),
]
