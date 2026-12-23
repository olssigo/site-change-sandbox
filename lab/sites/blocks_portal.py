"""Search-first portals: a job board, a property portal and a rental search.

A portal puts its search form at the top of every page and keeps its menus
short; the work happens beside the list (filter forms, a map, recommendations)
and in a footer of links by place and by kind. Drawn from the seed, the site
and the page (never the step); none of it is a record.
"""

from __future__ import annotations

from .. import data as D
from .. import images
from ..html import el, esc, void
from . import frame as F
from . import layers as L
from .text import FOOTER_NOTE

SKELETONS = ("portal", "property", "rental")

_JOBS_EN = {
    "menu": [
        ("Find jobs", "/jobs"),
        ("Companies", "/companies"),
        ("Salaries", "/salaries"),
        ("Career advice", "/advice"),
        ("For employers", "/employers"),
    ],
    "post": "Post a job",
    "what": "What",
    "where": "Where",
    "distance": "Distance",
    "distances": ["Exact location", "within 5 km", "within 10 km", "within 25 km", "within 50 km", "Anywhere"],
    "find": "Find jobs",
    "recent": "Recent searches",
    "filter_groups": [
        ("Job type", "type", ["Full-time", "Part-time", "Contract", "Temporary", "Internship"]),
        ("Experience", "level", ["Entry level", "Mid level", "Senior level", "Lead", "Director"]),
        ("Workplace", "place", ["On-site", "Hybrid", "Remote"]),
        ("Salary", "pay", ["$40k+", "$60k+", "$80k+", "$100k+", "$120k+", "$150k+"]),
    ],
    "posted": "Date posted",
    "posted_opts": ["Last 24 hours", "Last 3 days", "Last 7 days", "Last 14 days", "Any time"],
    "show": "Show jobs",
    "reset": "Reset",
    "reco": "Recommended for you",
    "reco_note": "Based on your searches",
    "to_top": "Back to top",
    "by_city": "Jobs by city",
    "explore": "Explore jobs",
    "explore_tabs": ["By location", "Salaries", "Companies hiring"],
    "salary_cols": ["Role", "Average pay", "Range", "Trend"],
    "salary_note": "Yearly pay from {n} listings in the last 90 days",
    "open_roles": "{n} open roles",
    "by_kind": "Jobs by category",
    "by_company": "Top companies",
    "in": "{role} jobs",
    "city": "Jobs in {city}",
}
_JOBS_DE = {
    "menu": [
        ("Jobs finden", "/jobs"),
        ("Unternehmen", "/companies"),
        ("Gehälter", "/salaries"),
        ("Karriere-Tipps", "/advice"),
        ("Für Arbeitgeber", "/employers"),
    ],
    "post": "Stelle ausschreiben",
    "what": "Was",
    "where": "Wo",
    "distance": "Umkreis",
    "distances": ["Genauer Ort", "5 km", "10 km", "25 km", "50 km", "Überall"],
    "find": "Jobs finden",
    "recent": "Letzte Suchen",
    "filter_groups": [
        ("Anstellungsart", "type", ["Vollzeit", "Teilzeit", "Befristet", "Aushilfe", "Praktikum"]),
        ("Berufserfahrung", "level", ["Einstieg", "Mit Erfahrung", "Senior", "Teamleitung", "Direktion"]),
        ("Arbeitsort", "place", ["Vor Ort", "Hybrid", "Remote"]),
        ("Gehalt", "pay", ["40k $+", "60k $+", "80k $+", "100k $+", "120k $+", "150k $+"]),
    ],
    "posted": "Veröffentlicht",
    "posted_opts": ["Letzte 24 Stunden", "Letzte 3 Tage", "Letzte 7 Tage", "Letzte 14 Tage", "Jederzeit"],
    "show": "Jobs anzeigen",
    "reset": "Zurücksetzen",
    "reco": "Für Sie empfohlen",
    "reco_note": "Passend zu Ihren Suchen",
    "to_top": "Nach oben",
    "by_city": "Jobs nach Stadt",
    "explore": "Jobs entdecken",
    "explore_tabs": ["Nach Ort", "Gehälter", "Diese Firmen stellen ein"],
    "salary_cols": ["Beruf", "Durchschnitt", "Spanne", "Trend"],
    "salary_note": "Jahresgehalt aus {n} Anzeigen der letzten 90 Tage",
    "open_roles": "{n} offene Stellen",
    "by_kind": "Jobs nach Bereich",
    "by_company": "Top-Unternehmen",
    "in": "{role} Jobs",
    "city": "Jobs in {city}",
}
_ESTATE = {
    "hotline": "Hotline 1900 0000",
    "top_links": [("Tải ứng dụng", "/app"), ("Hỗ trợ", "/help"), ("Đăng nhập", "/login"), ("Đăng ký", "/join")],
    "post": "Đăng tin",
    "saved": "Tin đã lưu",
    "tabs": ["Nhà đất bán", "Nhà đất cho thuê", "Dự án"],
    "keyword": "Nhập địa điểm, dự án hoặc từ khóa",
    "province": "Trên toàn quốc",
    "provinces": [
        "Hà Nội",
        "TP. Hồ Chí Minh",
        "Đà Nẵng",
        "Hải Phòng",
        "Cần Thơ",
        "Huế",
        "Khánh Hòa",
        "Lâm Đồng",
        "Đồng Nai",
        "Quảng Ninh",
        "Nghệ An",
        "Thanh Hóa",
        "Bắc Ninh",
        "An Giang",
        "Gia Lai",
        "Đắk Lắk",
    ],
    "price": "Mức giá",
    "prices": [
        "Tất cả mức giá",
        "Dưới 3 triệu",
        "3 - 5 triệu",
        "5 - 10 triệu",
        "10 - 20 triệu",
        "20 - 40 triệu",
        "Trên 40 triệu",
    ],
    "area": "Diện tích",
    "areas": [
        "Tất cả diện tích",
        "Dưới 30 m²",
        "30 - 50 m²",
        "50 - 80 m²",
        "80 - 100 m²",
        "100 - 150 m²",
        "Trên 150 m²",
    ],
    "find": "Tìm kiếm",
    "chips": ["Tất cả", "Chung cư", "Nhà riêng", "Nhà phố", "Phòng trọ", "Văn phòng"],
    "areas_title": "Bất động sản theo tỉnh thành",
    "area_kinds": ["Bán căn hộ", "Bán nhà riêng", "Bán đất", "Cho thuê căn hộ", "Cho thuê nhà", "Cho thuê phòng trọ"],
    "listings_n": "{n} tin",
    "popular": "Tìm kiếm nhiều",
    "projects": "Dự án nổi bật",
    "project_kinds": ["Căn hộ chung cư", "Khu đô thị", "Nhà ở xã hội", "Biệt thự"],
    "units": "{n} căn",
    "loan": "Dự toán vay mua nhà",
    "loan_value": "Giá trị nhà (triệu đồng)",
    "loan_share": "Tỉ lệ vay (%)",
    "loan_years": "Thời hạn vay",
    "loan_rate": "Lãi suất (%/năm)",
    "loan_go": "Tính",
    "loan_years_n": "{n} năm",
    "loan_first": "Trả tháng đầu: {x} triệu đồng",
    "loan_cols": ["Kỳ", "Gốc", "Lãi", "Còn lại"],
    "loan_note": "Bảng chỉ để tham khảo, trả gốc đều hằng tháng.",
    "sort": "Sắp xếp",
    "sorts": ["Thông thường", "Tin mới nhất", "Giá thấp đến cao", "Giá cao đến thấp", "Diện tích lớn nhất"],
    "map": "Bản đồ",
    "map_note": "Di chuyển bản đồ để xem tin trong khu vực",
    "zoom_in": "Phóng to",
    "zoom_out": "Thu nhỏ",
    "by_place": "Nhà đất theo tỉnh thành",
    "by_kind": "Nhà đất theo loại",
    "listing_in": "{kind} tại {place}",
    "company": "Công ty Cổ phần {brand} · Số 1 Đường Ví Dụ, Quận Mẫu · Điện thoại 000 0000 0000",
}
_STAY = {
    "util": [("お気に入り", "/favorites"), ("閲覧履歴", "/history"), ("会員登録", "/join"), ("ログイン", "/login")],
    "search_title": "条件を指定して探す",
    "pref": "都道府県",
    "prefs": [
        "北海道",
        "青森県",
        "岩手県",
        "宮城県",
        "秋田県",
        "山形県",
        "福島県",
        "茨城県",
        "栃木県",
        "群馬県",
        "埼玉県",
        "千葉県",
        "東京都",
        "神奈川県",
        "新潟県",
        "富山県",
        "石川県",
        "福井県",
        "山梨県",
        "長野県",
        "岐阜県",
        "静岡県",
        "愛知県",
        "三重県",
        "滋賀県",
        "京都府",
        "大阪府",
        "兵庫県",
        "奈良県",
        "和歌山県",
        "鳥取県",
        "島根県",
        "岡山県",
        "広島県",
        "山口県",
        "徳島県",
        "香川県",
        "愛媛県",
        "高知県",
        "福岡県",
        "佐賀県",
        "長崎県",
        "熊本県",
        "大分県",
        "宮崎県",
        "鹿児島県",
        "沖縄県",
    ],
    "rent": "賃料",
    "rent_min": "下限なし",
    "rent_max": "上限なし",
    "rents": ["3万円", "4万円", "5万円", "6万円", "7万円", "8万円", "9万円", "10万円", "12万円", "15万円"],
    "layout": "間取り",
    "walk": "駅徒歩",
    "walks": ["指定しない", "1分以内", "5分以内", "10分以内", "15分以内"],
    "find": "この条件で検索",
    "count": "該当物件",
    "count_unit": "件",
    "change": "条件を追加・変更",
    "lines": "沿線・駅",
    "features": "こだわり条件",
    "close": "閉じる",
    "clear": "条件をクリア",
    "line_suffix": "線",
    "station_ends": ["", "東", "西", "南口", "北", "中央", "本町", "台", "が丘", "公園前", "大橋", "新町"],
    "feature_names": [
        "バス・トイレ別",
        "2階以上",
        "駐車場あり",
        "室内洗濯機置場",
        "エアコン付き",
        "オートロック",
        "フローリング",
        "ペット相談",
        "敷金なし",
        "礼金なし",
        "角部屋",
        "南向き",
        "独立洗面台",
        "追い焚き機能",
        "浴室乾燥機",
        "システムキッチン",
        "ガスコンロ対応",
        "IHコンロ",
        "宅配ボックス",
        "インターネット無料",
        "最上階",
        "温水洗浄便座",
        "ウォークインクローゼット",
        "ロフト付き",
        "バルコニー付き",
        "専用庭",
        "楽器相談",
        "女性限定",
        "二人入居可",
        "高齢者歓迎",
        "フリーレント",
        "家具家電付き",
        "駅徒歩5分以内",
        "築5年以内",
        "防犯カメラ",
        "TVモニタ付インターホン",
        "エレベーター",
        "管理人常駐",
        "24時間ゴミ出し可",
        "都市ガス",
    ],
    "sort": "並び替え",
    "sorts": ["おすすめ順", "新着順", "賃料が安い順", "賃料が高い順", "駅から近い順", "広い順"],
    "map": "地図で見る",
    "map_note": "地図上の物件をクリックすると詳細が表示されます",
    "legend": [("i-pin", "賃貸物件"), ("i-home", "売買物件"), ("i-tag", "値下げ物件")],
    "regions": [
        ("北海道・東北", 0, 7),
        ("関東", 7, 14),
        ("甲信越・北陸", 14, 20),
        ("東海", 20, 24),
        ("関西", 24, 30),
        ("中国", 30, 35),
        ("四国", 35, 39),
        ("九州・沖縄", 39, 47),
    ],
    "by_area": "エリアから探す",
    "cookie_title": "Cookieについて",
}

WORDS = {"jobs": _JOBS_EN, "jobs@de": _JOBS_DE, "estate": _ESTATE, "stay": _STAY}


def words(v) -> dict:
    return WORDS.get(f"{v.site.name}@{v.lang}") or WORDS[v.site.name]


def _logo(v, cls: str) -> str:
    return el(
        "a",
        v.c(cls),
        images.logo_svg(v.site.brand, v.site.name, v.look.logo_color),
        href="/",
        aria_label=v.site.brand,
    )


def _options(names, selected=None) -> str:
    return "".join(
        el("option", None, esc(n), value=str(i), selected=(n == selected) or None) for i, n in enumerate(names)
    )


def _small_print(v, extra: str = "", opener: str = "") -> str:
    c, t = v.c, v.ft
    company = extra or t["company"].format(brand=v.site.brand)
    return (
        el("p", None, esc(company))
        + el("p", None, esc(t["rights"].format(brand=v.site.brand)) + (" · " + opener if opener else ""))
        + el("p", c("lab-note"), FOOTER_NOTE + " · " + esc(v.site.tagline))
    )


def _link_groups(v, cls: str) -> str:
    c, t = v.c, v.ft
    return "".join(
        el(
            "div",
            c(cls),
            el("h3", None, esc(title))
            + el("ul", None, "".join(el("li", None, el("a", None, esc(x), href=f"/info/{F.slug(x)}")) for x in links)),
        )
        for title, links in t["foot_groups"]
    )


# --- the job board ------------------------------------------------------------------------------


def jobs_header(v, sk, m, with_side) -> str:
    """Logo, the portal's few menus (three open a list), the reader's links."""
    c, t, w = v.c, v.ft, words(v)
    r = D.rng(v.seed, v.site.name, "menu")
    lists = (
        [F.slug(x) for x in v.look.categories],
        list(v.look.brands),
        list(r.sample(v.look.words, 10)),
    )
    items = []
    for i, (name, href) in enumerate(w["menu"]):
        inner = el("a", c("pm-link"), esc(name), href=href)
        if i < 3:
            drop = "".join(
                el(
                    "li",
                    None,
                    el("a", None, esc(x.replace("-", " ").title() if i == 0 else x), href=f"{href}/{F.slug(x)}"),
                )
                for x in lists[i]
            )
            inner += el("div", c("pm-drop"), el("ul", None, drop))
        items.append(el("li", c("pm-item"), inner))
    menu = el("div", c("pm"), el("ul", c("pm-list"), "".join(items)), id="main-menu")
    user = el(
        "div",
        c("pm-user"),
        el("a", c("pm-sign"), F.use(c, "i-user") + esc(t["sign_in"]), href="/login")
        + el("a", c("pm-post"), esc(w["post"]), href="/employers/post"),
    )
    toggle = el(
        "button",
        c("btn-icon", "pm-toggle"),
        F.use(c, "i-menu") + el("span", c("sr-only"), esc(t["menu"])),
        type="button",
        aria_controls="main-menu",
        aria_expanded="false",
    )
    return el(
        "div",
        c("portal-head"),
        el("div", c("shell-row", "ph-row"), toggle + _logo(v, "ph-logo") + menu + user),
        id="header",
    )


def jobs_search(v, sk, m, with_side) -> str:
    """What and where: the job board's first screen on every page."""
    c, w = v.c, words(v)
    r = D.rng(v.seed, v.site.name, "recent")
    places = "".join(el("option", None, value=x) for x in D.EN_CITIES)
    form = el(
        "form",
        c("js-form"),
        el(
            "div",
            c("js-field"),
            el("label", None, esc(w["what"]), for_="js-q")
            + void("input", None, type="search", id="js-q", name="q", placeholder=v.ft["search_hint"]),
        )
        + el(
            "div",
            c("js-field"),
            el("label", None, esc(w["where"]), for_="js-l")
            + void("input", None, type="text", id="js-l", name="l", list="js-places", autocomplete="off")
            + el("datalist", None, places, id="js-places"),
        )
        + el(
            "div",
            c("js-field", "js-narrow"),
            el("label", None, esc(w["distance"]), for_="js-r")
            + el("select", None, _options(w["distances"]), id="js-r", name="radius"),
        )
        + el("button", c("js-go"), esc(w["find"]), type="submit"),
        action="/search",
        role="search",
    )
    recent = el(
        "p",
        c("js-recent"),
        el("span", None, esc(w["recent"]) + ":")
        + "".join(el("a", None, esc(x), href=f"/search?q={F.slug(x)}") for x in r.sample(v.look.words, 4)),
    )
    return el("div", c("job-search"), el("div", c("shell-row"), form + recent))


def jobs_filters(v, m) -> str:
    """The filters as a form of checkbox groups (a portal's left column)."""
    c, t, w = v.c, v.ft, words(v)
    r = D.rng(v.seed, v.page.key, "jf")
    groups = ""
    for legend, name, options in w["filter_groups"]:
        boxes = "".join(
            el(
                "label",
                c("jf-opt"),
                void("input", None, type="checkbox", name=name, value=F.slug(o))
                + el("span", None, esc(o))
                + el("span", c("jf-n"), D.fmt_int(r.randint(3, 900), v.lang)),
            )
            for o in options
        )
        groups += el("fieldset", c("jf-set"), el("legend", None, esc(legend)) + boxes)
    posted = "".join(
        el(
            "label",
            c("jf-opt"),
            void("input", None, type="radio", name="posted", value=str(i), checked=(i == 4) or None)
            + el("span", None, esc(o)),
        )
        for i, o in enumerate(w["posted_opts"])
    )
    groups += el("fieldset", c("jf-set"), el("legend", None, esc(w["posted"])) + posted)
    head = el("div", c("jf-head"), el("h2", None, esc(t["filters"])) + el("a", None, esc(w["reset"]), href=v.page.path))
    return el(
        "form",
        c("jf"),
        head + groups + el("button", c("jf-go"), esc(w["show"]), type="submit"),
        action=v.page.path,
        aria_label=t["filters"],
    )


def recommended(v, m) -> str:
    c, w = v.c, words(v)
    items = "".join(
        el(
            "li",
            c("rc-item"),
            el(
                "a",
                c("rc-link"),
                el("strong", None, esc(item["title"])) + el("small", None, esc(item["price"])),
                href=href,
            ),
        )
        for _, href, item in F.lookalikes(v, "recommended", 6)
    )
    return el(
        "section",
        c("rc"),
        el("h2", None, esc(w["reco"])) + el("p", c("rc-note"), esc(w["reco_note"])) + el("ul", c("rc-list"), items),
    )


def to_top(v, sk, m, with_side) -> str:
    c, w = v.c, words(v)
    return el(
        "a",
        c("to-top"),
        F.use(c, "i-chevron") + el("span", c("sr-only"), esc(w["to_top"])),
        href="#top",
        title=w["to_top"],
    )


def jobs_explore(v, sk, m, with_side) -> str:
    """The portal's browse hub over the footer, in tabs: jobs by place, pay by role, companies hiring."""
    c, w = v.c, words(v)
    r = D.rng(v.seed, v.site.name, "explore")
    places = "".join(
        el("dt", None, el("a", None, esc(w["city"].format(city=city)), href=f"/jobs/{F.slug(city)}"))
        + el(
            "dd",
            None,
            " · ".join(
                el("a", None, esc(role), href=f"/jobs/{F.slug(city)}/q-{F.slug(role)}")
                for role in r.sample(v.look.words, min(12, len(v.look.words)))
            ),
        )
        for city in D.EN_CITIES
    )
    rows = []
    for role in r.sample(v.look.words, min(30, len(v.look.words))):
        mid = r.randint(45, 160)
        up = r.random() < 0.6
        rows.append(
            el(
                "tr",
                None,
                el("th", None, el("a", None, esc(role), href=f"/salaries/{F.slug(role)}"), scope="row")
                + el("td", None, f"${mid}k")
                + el("td", None, f"${mid - r.randint(8, 25)}k–${mid + r.randint(8, 40)}k")
                + el("td", c("ex-up" if up else "ex-down"), F.use(c, "i-chevron") + f"{r.randint(1, 9)}%"),
            )
        )
    pay = el(
        "table",
        c("ex-pay"),
        el("caption", None, esc(w["salary_note"].format(n=D.fmt_int(r.randint(20_000, 90_000), v.lang))))
        + el("thead", None, el("tr", None, "".join(el("th", None, esc(x), scope="col") for x in w["salary_cols"])))
        + el("tbody", None, "".join(rows)),
    )
    firms = "".join(
        el(
            "li",
            None,
            el(
                "a",
                c("ex-firm"),
                void(
                    "img",
                    None,
                    src=f"/static/avatar/{D.token(v.seed, 'firm', name, length=10)}.svg",
                    alt="",
                    width="40",
                    height="40",
                )
                + el("span", c("ex-firm-name"), esc(name))
                + el("span", c("ex-firm-count"), esc(w["open_roles"].format(n=r.randint(3, 240)))),
                href=f"/companies/{F.slug(name)}",
            ),
        )
        for name in sorted({D.company(r) for _ in range(24)})
    )
    tabs = "".join(
        el(
            "button",
            c("ex-tab"),
            esc(name),
            type="button",
            role="tab",
            id=f"ex-tab-{i}",
            aria_controls=f"ex-panel-{i}",
            aria_selected="true" if i == 0 else "false",
        )
        for i, name in enumerate(w["explore_tabs"])
    )
    panels = [el("dl", c("ex-places"), places), pay, el("ul", c("ex-firms"), firms)]
    body = "".join(
        el(
            "div",
            c("ex-panel"),
            inner,
            role="tabpanel",
            id=f"ex-panel-{i}",
            aria_labelledby=f"ex-tab-{i}",
            hidden=None if i == 0 else "hidden",
        )
        for i, inner in enumerate(panels)
    )
    return el(
        "section",
        c("explore"),
        el(
            "div",
            c("shell-row"),
            el("h2", None, esc(w["explore"])) + el("div", c("ex-tabs"), tabs, role="tablist") + body,
        ),
        aria_label=w["explore"],
    )


def estate_areas(v, sk, m, with_side) -> str:
    """The portal's place directory over the footer: each province with its count and kinds, searches people
    make often, and the projects it is selling."""
    c, w = v.c, words(v)
    r = D.rng(v.seed, v.site.name, "areas")
    places = "".join(
        el(
            "div",
            c("e-area"),
            el("a", c("e-area-name"), esc(p), href=f"/nha-dat/{F.slug(p)}")
            + el("span", c("e-area-count"), esc(w["listings_n"].format(n=D.fmt_int(r.randint(800, 90_000), "vi"))))
            + el(
                "p",
                None,
                "".join(el("a", None, esc(f"{k} {p}"), href=f"/{F.slug(k)}-{F.slug(p)}") for k in w["area_kinds"]),
            ),
        )
        for p in w["provinces"]
    )
    searches = ", ".join(
        el("a", None, esc(f"{r.choice(w['chips'][1:])} {p}".lower()), href=f"/tim-kiem/{i}")
        for i, p in enumerate(r.sample(w["provinces"] * 2, 24))
    )
    projects = "".join(
        el(
            "a",
            c("e-proj"),
            void(
                "img",
                None,
                src=images.photo_url("sized", D.token(v.seed, "proj", str(i), length=8), 320, 200),
                alt="",
                loading="lazy",
                width="320",
                height="200",
            )
            + el(
                "div",
                None,
                el("b", None, esc(f"{D.made_up_word(r)} {r.choice(('Riverside', 'Garden', 'Park', 'Tower', 'City'))}"))
                + el("span", None, esc(f"{r.choice(w['project_kinds'])} · {r.choice(w['provinces'])}"))
                + el("span", None, esc(w["units"].format(n=D.fmt_int(r.randint(120, 4000), "vi")))),
            ),
            href=f"/du-an/{i + 1}",
        )
        for i in range(8)
    )
    return el(
        "section",
        c("e-areas"),
        el(
            "div",
            c("shell-row"),
            el("h2", None, esc(w["projects"]))
            + el("div", c("e-projs"), projects)
            + el("h2", None, esc(w["areas_title"]))
            + el("div", c("e-area-grid"), places)
            + el("h3", None, esc(w["popular"]))
            + el("p", c("e-popular"), searches),
        ),
    )


def estate_loan(v, m) -> str:
    """A loan calculator under a listing: what a buyer would pay back month by month (an example, not the price)."""
    if v.page.layout != "detail":
        return ""
    c, w = v.c, words(v)
    r = D.rng(v.seed, v.site.name, v.page.key, "loan")
    value, share, years, rate = r.choice((1800, 2400, 3200, 4500)), 70, 20, r.choice((7.5, 8.2, 9.0))
    loan = value * share / 100
    months = years * 12
    each = loan / months
    left = loan
    rows = []
    for k in range(1, 37):
        interest = left * rate / 100 / 12
        left -= each
        rows.append(
            el(
                "tr",
                None,
                el("td", None, str(k))
                + el("td", None, f"{each:,.1f}".replace(",", "#").replace(".", ",").replace("#", "."))
                + el("td", None, f"{interest:,.1f}".replace(",", "#").replace(".", ",").replace("#", "."))
                + el("td", None, D.fmt_int(round(left), "vi")),
            )
        )
    first = each + loan * rate / 100 / 12
    years_opts = "".join(
        el(
            "option",
            None,
            esc(w["loan_years_n"].format(n=n)),
            value=str(n),
            selected="selected" if n == years else None,
        )
        for n in (5, 10, 15, 20, 25)
    )
    form = el(
        "form",
        c("e-loan-form"),
        el("label", None, esc(w["loan_value"]) + void("input", None, type="number", name="value", value=str(value)))
        + el("label", None, esc(w["loan_share"]) + void("input", None, type="number", name="share", value=str(share)))
        + el("label", None, esc(w["loan_years"]) + el("select", None, years_opts, name="years"))
        + el("label", None, esc(w["loan_rate"]) + void("input", None, type="number", name="rate", value=str(rate)))
        + el("button", None, esc(w["loan_go"]), type="submit"),
        action="/vay",
    )
    table = el(
        "table",
        c("e-loan-plan"),
        el("thead", None, el("tr", None, "".join(el("th", None, esc(x)) for x in w["loan_cols"])))
        + el("tbody", None, "".join(rows)),
    )
    first_text = f"{first:,.1f}".replace(",", "#").replace(".", ",").replace("#", ".")
    return el(
        "section",
        c("e-loan"),
        el("h2", None, esc(w["loan"]))
        + form
        + el("p", c("e-loan-first"), esc(w["loan_first"].format(x=first_text)))
        + el("div", c("e-loan-scroll"), table)
        + el("p", c("e-loan-note"), esc(w["loan_note"])),
    )


def jobs_footer(v, sk, m, with_side) -> str:
    """Links by city, by kind and by company, the portal's own pages, the small print."""
    c, w = v.c, words(v)
    r = D.rng(v.seed, v.site.name, "foot")
    roles = r.sample(v.look.words, 10)
    cols = (
        (w["by_city"], [(w["city"].format(city=x), f"/jobs/{F.slug(x)}") for x in D.EN_CITIES]),
        (w["by_kind"], [(w["in"].format(role=x), f"/jobs/q-{F.slug(x)}") for x in roles]),
        (w["by_company"], [(x, f"/companies/{F.slug(x)}") for x in v.look.brands]),
    )
    seo = "".join(  # each list folds away under its title (open to start with)
        el(
            "details",
            c("fl-col", "fl-fold"),
            el("summary", None, esc(title))
            + el("ul", None, "".join(el("li", None, el("a", None, esc(name), href=href)) for name, href in links)),
            open="open",
        )
        for title, links in cols
    )
    return el(
        "div",
        c("portal-foot"),
        el(
            "div",
            c("shell-row"),
            el("div", c("fl-seo"), seo)
            + el("div", c("fl-groups"), _link_groups(v, "fl-col"))
            + el(
                "p",
                c("fl-follow"),
                "".join(
                    el("a", None, F.use(c, icon) + el("span", c("sr-only"), esc(name)), href=href)
                    for icon, name, href in (
                        ("i-feed", "RSS", "/rss"),
                        ("i-mail", "Email alerts", "/alerts"),
                        ("i-chat", "Community", "/community"),
                        ("i-phone", "App", "/app"),
                    )
                ),
            )
            + el("div", c("fl-legal"), _small_print(v, opener=L.privacy_page_link(v))),
        ),
        id="footer",
    )


# --- the property portal -------------------------------------------------------------------------


def estate_top(v, sk, m, with_side) -> str:
    c, w = v.c, words(v)
    links = "".join(el("a", None, esc(name), href=href) for name, href in w["top_links"])
    return el(
        "div",
        c("e-top"),
        el(
            "div",
            c("shell-row", "e-top-row"),
            el("span", c("e-hot"), F.use(c, "i-phone") + esc(w["hotline"])) + el("span", c("e-top-links"), links),
        ),
    )


def estate_header(v, sk, m, with_side) -> str:
    """Logo, the kinds of listing with what each holds, a saved-listings link and the post button."""
    c, t, w = v.c, v.ft, words(v)
    r = D.rng(v.seed, v.site.name, "menu")
    items = []
    for cat in v.look.categories[:6]:
        subs = "".join(  # each with how many listings it holds
            el(
                "li",
                None,
                el(
                    "a",
                    None,
                    esc(f"{x} {cat.lower()}") + el("span", c("e-count"), D.fmt_int(r.randint(40, 9000), v.lang)),
                    href=f"/{F.slug(cat)}/{F.slug(x)}",
                ),
            )
            for x in r.sample(v.look.words, 6)
        )
        items.append(
            el("li", c("e-item"), el("a", c("e-link"), esc(cat), href=f"/{F.slug(cat)}") + el("ul", c("e-sub"), subs))
        )
    nav = el(
        F.landmark(v, "nav"), c("e-nav"), el("ul", c("e-list"), "".join(items)), id="main-menu", aria_label=t["menu"]
    )
    acts = el(
        "div",
        c("e-acts"),
        el("a", c("btn-icon"), F.use(c, "i-heart") + el("span", c("sr-only"), esc(w["saved"])), href="/saved")
        + el("a", c("e-post"), esc(w["post"]), href="/post"),
    )
    toggle = el(
        "button",
        c("btn-icon", "e-toggle"),
        F.use(c, "i-menu") + el("span", c("sr-only"), esc(t["menu"])),
        type="button",
        aria_controls="main-menu",
        aria_expanded="false",
    )
    return el(
        F.landmark(v, "header"),
        c("e-head"),
        el("div", c("shell-row", "e-row"), toggle + _logo(v, "e-logo") + nav + acts),
    )


def estate_search(v, sk, m, with_side) -> str:
    """Kind tabs over one search row: keyword, province, price and size."""
    c, w = v.c, words(v)
    tabs = "".join(
        el("button", c("e-tab"), esc(name), type="button", role="tab", aria_selected="true" if i == 0 else "false")
        for i, name in enumerate(w["tabs"])
    )
    row = (
        el(
            "div",
            c("e-kw"),
            F.use(c, "i-search")
            + void("input", None, type="search", name="q", placeholder=v.ft["search_hint"], aria_label=w["keyword"]),
        )
        + el(
            "select", c("e-sel"), _options([w["province"]] + w["provinces"]), name="province", aria_label=w["province"]
        )
        + el("select", c("e-sel"), _options(w["prices"]), name="price", aria_label=w["price"])
        + el("select", c("e-sel"), _options(w["areas"]), name="area", aria_label=w["area"])
        + el("button", c("e-go"), esc(w["find"]), type="submit")
    )
    return el(
        "div",
        c("e-search"),
        el(
            "div",
            c("shell-row"),
            el("div", c("e-tabs"), tabs, role="tablist")
            + el("form", c("e-form"), row, action="/search", role="search"),
        ),
    )


def estate_chips(v, total) -> str:
    """The kinds as chips above the list, then the count and the order."""
    c, w = v.c, words(v)
    chips = "".join(
        el(
            "a",
            c("e-chip", "is-on" if i == 0 else None),
            esc(x),
            href=f"{v.page.path}?kind={i}",
            aria_current="true" if i == 0 else None,
        )
        for i, x in enumerate(w["chips"])
    )
    order = el(
        "label",
        c("e-order"),
        esc(w["sort"]) + el("select", None, _options(w["sorts"]), name="sort"),
    )
    return el(
        "div",
        c("e-bar"),
        el("div", c("e-chips"), chips)
        + el("p", c("e-count"), esc(v.ft["results"].format(n=D.fmt_int(total, v.lang))))
        + order,
    )


def _map_box(v, cls: str, pins: int, note: str, legend: str = "") -> str:
    c = v.c
    key = f"{v.site.name}side"
    zoom = el("button", c("mz"), F.use(c, "i-plus"), type="button") + el(
        "button", c("mz"), F.use(c, "i-minus"), type="button"
    )
    return el(
        "div",
        c(cls),
        el(
            "div",
            c("map-canvas"),
            el("div", c("map-zoom"), zoom),
            style=f"background-image:url(/static/map/{key}.svg?n={pins})",
        )
        + el("p", c("map-note"), esc(note))
        + legend,
    )


def estate_map(v, m) -> str:
    """The map beside the list (left); a page that is a map already has none."""
    if v.page.map:
        return ""
    w = words(v)
    return el(
        "div", v.c("e-map"), el("h2", v.c("sr-only"), esc(w["map"])) + _map_box(v, "e-map-box", 14, w["map_note"])
    )


def estate_footer(v, sk, m, with_side) -> str:
    c, w = v.c, words(v)
    r = D.rng(v.seed, v.site.name, "foot")
    kinds = ("Căn hộ chung cư", "Nhà riêng", "Nhà mặt phố", "Đất nền")
    places = "".join(
        el(
            "li",
            None,
            el("a", None, esc(w["listing_in"].format(kind=r.choice(kinds), place=p)), href=f"/nha-dat/{F.slug(p)}"),
        )
        for p in w["provinces"]
    )
    kinds_list = "".join(el("li", None, el("a", None, esc(k), href=f"/loai/{F.slug(k)}")) for k in kinds)
    badges = el("div", c("e-badges"), F._badge(c, v.ft["app_a"], "phone") + F._badge(c, v.ft["app_b"], "tablet"))
    return el(
        F.landmark(v, "footer"),
        c("e-foot"),
        el(
            "div",
            c("shell-row"),
            el(
                "div",
                c("e-foot-top"),
                el("div", c("e-places"), el("h3", None, esc(w["by_place"])) + el("ul", None, places))
                + el("div", None, el("h3", None, esc(w["by_kind"])) + el("ul", None, kinds_list) + badges),
            )
            + el("div", c("e-groups"), _link_groups(v, "e-group"))
            + el("div", c("e-legal"), _small_print(v, w["company"].format(brand=v.site.brand), L.privacy_page_link(v))),
        ),
    )


# --- the rental search ----------------------------------------------------------------------------


def stay_header(v, sk, m, with_side) -> str:
    """Logo and the member's links, then the kinds of home as tabs, each with its own short list."""
    c, t, w = v.c, v.ft, words(v)
    r = D.rng(v.seed, v.site.name, "menu")
    util = el("ul", c("st-util"), "".join(el("li", None, el("a", None, esc(n), href=h)) for n, h in w["util"]))
    tabs = []
    for i, cat in enumerate(v.look.categories):
        panel = "".join(
            el("li", None, el("a", None, esc(f"{x}の{cat}"), href=f"/{F.slug(cat)}/{F.slug(x)}"))
            for x in r.sample(v.look.words, 5)
        )
        tabs.append(
            el(
                "li",
                c("st-tab", "is-on" if i == 0 else None),
                el("a", None, esc(cat), href=f"/k/{i}") + el("ul", c("st-panel"), panel),
            )
        )
    nav = el(
        F.landmark(v, "nav"),
        c("st-tabs"),
        el("ul", c("shell-row", "st-tab-list"), "".join(tabs)),
        id="main-menu",
        aria_label=t["menu"],
    )
    toggle = el(
        "button",
        c("btn-icon", "st-toggle"),
        F.use(c, "i-menu") + el("span", c("sr-only"), esc(t["menu"])),
        type="button",
        aria_controls="main-menu",
        aria_expanded="false",
    )
    free = el(  # the free-word box every page keeps in its head
        "form",
        c("st-free"),
        void("input", None, type="search", name="fw", placeholder=t["search_hint"], aria_label=t["search"])
        + el("button", c("btn-icon"), F.use(c, "i-search") + el("span", c("sr-only"), esc(t["search"])), type="submit"),
        action="/search",
        role="search",
    )
    return el(
        F.landmark(v, "header"),
        c("st-head"),
        el("div", c("shell-row", "st-row"), toggle + _logo(v, "st-logo") + free + util) + nav,
    )


def stay_search(v, sk, m, with_side) -> str:
    """The search box of a rental site: prefecture, rent, layout and the walk to the station (not on the map
    page, where the map is the search)."""
    c, w = v.c, words(v)
    if getattr(v.page, "map", False):
        return ""
    rent = (
        el(
            "select",
            None,
            el("option", None, esc(w["rent_min"]), value="") + _options(w["rents"]),
            name="rent_min",
            aria_label=w["rent_min"],
        )
        + el("span", None, "〜")
        + el(
            "select",
            None,
            el("option", None, esc(w["rent_max"]), value="") + _options(w["rents"]),
            name="rent_max",
            aria_label=w["rent_max"],
        )
    )
    layouts = "".join(
        el("label", c("st-check"), void("input", None, type="checkbox", name="madori", value=x) + esc(x))
        for x in ("ワンルーム", "1K", "1DK", "1LDK", "2K", "2DK", "2LDK", "3LDK以上")
    )
    walks = "".join(
        el(
            "label",
            c("st-check"),
            void("input", None, type="radio", name="walk", value=str(i), checked=(i == 0) or None) + esc(x),
        )
        for i, x in enumerate(w["walks"])
    )
    form = el(
        "form",
        c("st-form"),
        el("h2", c("st-form-title"), esc(w["search_title"]))
        + el(
            "dl",
            c("st-conds"),
            el("dt", None, esc(w["pref"]))
            + el("dd", None, el("select", None, _options(w["prefs"], "東京都"), name="pref", aria_label=w["pref"]))
            + el("dt", None, esc(w["rent"]))
            + el("dd", c("st-rent"), rent)
            + el("dt", None, esc(w["layout"]))
            + el("dd", c("st-checks"), layouts)
            + el("dt", None, esc(w["walk"]))
            + el("dd", c("st-checks"), walks),
        )
        + el("button", c("st-go"), F.use(c, "i-search") + esc(w["find"]), type="submit"),
        action="/search",
        role="search",
    )
    return el("section", c("shell-row", "st-search"), form, aria_label=w["search_title"])


def stay_summary(v, total) -> str:
    c, w = v.c, words(v)
    count = el(
        "p", c("st-count"), esc(w["count"]) + el("strong", None, D.fmt_int(total, v.lang)) + esc(w["count_unit"])
    )
    order = el("select", c("st-order"), _options(w["sorts"]), name="sort", aria_label=w["sort"])
    change = el(
        "button", c("st-change"), F.use(c, "i-filter") + esc(w["change"]), type="button", aria_controls="conditions"
    )
    return el("div", c("st-summary"), count + change + order)


def stay_conditions(v, sk, m, with_side) -> str:
    """The panel the 'change the search' button opens: stations along each line, and every feature to tick."""
    c, w = v.c, words(v)
    r = D.rng(v.seed, v.site.name, "conditions")
    lines = []
    for i in range(16):
        line = f"{r.choice(D.JA_STATIONS)}{r.choice(('', '本', '新', '東', '西'))}{w['line_suffix']}"
        names = []
        while len(names) < 10:
            x = r.choice(D.JA_STATIONS) + r.choice(w["station_ends"])
            if x not in names:
                names.append(x)
        boxes = "".join(
            el(
                "li",
                None,
                el(
                    "label",
                    None,
                    void("input", None, type="checkbox", name="eki", value=f"{i + 1}-{k + 1}")
                    + el("span", None, esc(x)),
                ),
            )
            for k, x in enumerate(names)
        )
        lines.append(el("fieldset", c("sc-line"), el("legend", None, esc(line)) + el("ul", c("sc-boxes"), boxes)))
    feats = "".join(
        el(
            "li",
            None,
            el(
                "label",
                None,
                void("input", None, type="checkbox", name="kodawari", value=str(k + 1)) + el("span", None, esc(x)),
            ),
        )
        for k, x in enumerate(w["feature_names"])
    )
    close = el(
        "button",
        c("sc-close"),
        F.use(c, "i-close") + el("span", c("sr-only"), esc(w["close"])),
        type="button",
        aria_controls="conditions",
    )
    form = el(
        "form",
        c("sc-form"),
        el("section", c("sc-sec"), el("h3", None, esc(w["lines"])) + "".join(lines))
        + el("section", c("sc-sec"), el("h3", None, esc(w["features"])) + el("ul", c("sc-boxes", "sc-feats"), feats))
        + el(
            "div",
            c("sc-foot"),
            el("button", c("btn", "btn-line"), esc(w["clear"]), type="reset")
            + el("button", c("btn"), esc(w["find"]), type="submit"),
        ),
        action="/search",
    )
    panel = el("div", c("sc-panel"), el("h2", None, esc(w["change"])) + close + form)
    return el(
        "div", c("sc"), panel, id="conditions", role="dialog", aria_label=w["change"], hidden="hidden", data_layer=""
    )


def stay_map(v, m) -> str:
    """The map to the right of the list, with what its pins mean."""
    if v.page.map:
        return ""
    c, w = v.c, words(v)
    legend = el("ul", c("st-legend"), "".join(el("li", None, F.use(c, icon) + esc(name)) for icon, name in w["legend"]))
    return el(
        "section",
        c("st-map"),
        el("h2", c("st-map-title"), esc(w["map"])) + _map_box(v, "st-map-box", 18, w["map_note"], legend),
    )


def stay_footer(v, sk, m, with_side) -> str:
    """Every prefecture by region, the site's pages, the small print."""
    c, w = v.c, words(v)
    regions = "".join(
        el("dt", None, esc(name))
        + el(
            "dd",
            None,
            "".join(el("a", None, esc(p), href=f"/area/{i + start}") for i, p in enumerate(w["prefs"][start:end])),
        )
        for name, start, end in w["regions"]
    )
    return el(
        F.landmark(v, "footer"),
        c("st-foot"),
        el(
            "div",
            c("shell-row"),
            el("section", c("st-areas"), el("h2", None, esc(w["by_area"])) + el("dl", None, regions))
            + el("div", c("st-groups"), _link_groups(v, "st-group"))
            + el("div", c("st-legal"), _small_print(v)),
        ),
        id="footer",
    )


BLOCKS = {
    ("header", "portal"): jobs_header,
    ("search", "jobs"): jobs_search,
    ("totop", ""): to_top,
    ("explore", "jobs"): jobs_explore,
    ("areas", "estate"): estate_areas,
    ("footer", "portal"): jobs_footer,
    ("topbar", "estate"): estate_top,
    ("header", "estate"): estate_header,
    ("search", "estate"): estate_search,
    ("footer", "estate"): estate_footer,
    ("header", "tabs"): stay_header,
    ("search", "rental"): stay_search,
    ("footer", "rental"): stay_footer,
    ("layer", "conditions"): stay_conditions,
}
SIDE = {"job-filters": jobs_filters, "recommended": recommended, "estate-map": estate_map, "stay-map": stay_map}
MAIN = {"e-loan": estate_loan}
ABOVE = {"chips": estate_chips, "summary": stay_summary}

CSS = """
.{portal-head}{background:#fff;border-bottom:1px solid var(--line);position:sticky;top:0;z-index:30}
.{ph-row}{display:flex;align-items:center;gap:1.5rem;min-height:64px}
.{ph-logo} svg{height:30px;width:auto}
.{pm-toggle}{display:none}
.{pm-list}{display:flex;gap:.3rem;list-style:none;margin:0;padding:0}
.{pm-item}{position:relative}
.{pm-link}{display:block;padding:1.3rem .7rem;color:var(--ink);text-decoration:none;font-weight:600;font-size:14.5px}
.{pm-drop}{display:none;position:absolute;top:100%;left:0;z-index:30;background:#fff;border:1px solid var(--line);
  border-radius:var(--radius);box-shadow:var(--shadow-lg);padding:.8rem 1rem;min-width:240px}
.{pm-drop} ul{list-style:none;margin:0;padding:0;display:grid;gap:.35rem}
.{pm-drop} a{color:var(--ink);text-decoration:none;font-size:14px}
.{pm-item}:hover>.{pm-drop},.{pm-item}:focus-within>.{pm-drop}{display:block}
.{pm-user}{margin-left:auto;display:flex;gap:1rem;align-items:center}
.{pm-sign}{display:inline-flex;gap:.3rem;align-items:center;color:var(--ink);text-decoration:none;font-weight:600}
.{pm-post}{border:1px solid var(--brand);color:var(--brand);border-radius:var(--radius);padding:.45rem .8rem;
  text-decoration:none;font-weight:600}
.{job-search}{background:var(--soft);border-bottom:1px solid var(--line);padding:1.25rem 0}
.{js-form}{display:grid;grid-template-columns:2fr 2fr 1fr auto;gap:.6rem;align-items:end}
.{js-field}{display:grid;gap:.25rem;font-size:13px;font-weight:600}
.{js-field} input,.{js-field} select{padding:.65rem .75rem;border:1px solid var(--line);border-radius:var(--radius);
  background:#fff;font-weight:400}
.{js-go}{background:var(--brand);color:#fff;border:0;border-radius:var(--radius);padding:.7rem 1.4rem;font-weight:700}
.{js-recent}{margin:.7rem 0 0;font-size:13px;display:flex;gap:.8rem;flex-wrap:wrap;color:var(--muted)}
.{layout}.{has-both}{display:grid;grid-template-columns:250px minmax(0,1fr) 260px;gap:1.5rem}
.{jf}{display:grid;gap:1rem;align-content:start}
.{jf-head}{display:flex;justify-content:space-between;align-items:baseline}
.{jf-head} h2{font-size:1.05rem;margin:0}
.{jf-set}{border:0;border-top:1px solid var(--line);margin:0;padding:.8rem 0 0;display:grid;gap:.4rem}
.{jf-set} legend{font-weight:700;padding:0 0 .3rem}
.{jf-opt}{display:grid;grid-template-columns:auto 1fr auto;gap:.5rem;align-items:center;font-size:14px}
.{jf-n}{color:var(--muted);font-size:12.5px}
.{jf-go}{background:var(--ink);color:#fff;border:0;border-radius:var(--radius);padding:.6rem}
.{rc}{border:1px solid var(--line);border-radius:var(--radius);padding:1rem;background:var(--card-bg);align-self:start}
.{rc} h2{font-size:1rem;margin:0}
.{rc-note}{margin:.2rem 0 .8rem;color:var(--muted);font-size:13px}
.{rc-list}{list-style:none;margin:0;padding:0;display:grid;gap:.8rem}
.{rc-link}{display:grid;gap:.15rem;color:var(--ink);text-decoration:none}
.{rc-link} small{color:var(--muted)}
.{to-top}{position:fixed;right:20px;bottom:24px;width:44px;height:44px;border-radius:50%;background:var(--ink);
  color:#fff;display:grid;place-items:center}
.{to-top} .{icon}{transform:rotate(-90deg)}
.{portal-foot}{background:var(--foot-bg);color:var(--foot-ink);margin-top:2.5rem;padding:2rem 0;font-size:13.5px}
.{portal-foot} a{color:inherit;text-decoration:none}
.{portal-foot} ul{list-style:none;margin:0;padding:0;display:grid;gap:.3rem}
.{portal-foot} h3,.{fl-fold} summary{font-size:14px;font-weight:700;margin:0 0 .5rem}
.{fl-fold} summary{cursor:pointer}
.{e-areas}{background:#fff;border-top:1px solid var(--line);padding:2rem 0}
.{e-areas} h2{font-size:18px;margin:0 0 .8rem}
.{e-projs}{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:.8rem;margin-bottom:2rem}
.{e-proj}{display:block;border:1px solid var(--line);border-radius:var(--radius);overflow:hidden;color:inherit;
  text-decoration:none}
.{e-proj} img{width:100%;height:auto;display:block}
.{e-proj} div{display:grid;padding:.5rem .7rem;font-size:13px}
.{e-proj} span{color:var(--muted);font-size:12px}
.{e-area-grid}{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:1rem 1.5rem}
.{e-area-name}{font-weight:700}
.{e-area-count}{margin-left:.4rem;color:var(--muted);font-size:12px}
.{e-area} p{margin:.3rem 0 0;display:grid;gap:.15rem;font-size:12.5px}
.{e-popular}{font-size:13px;line-height:1.8}
.{e-loan}{margin-top:2rem;padding:1rem;border:1px solid var(--line);border-radius:var(--radius);background:#fff}
.{e-loan} h2{font-size:18px;margin:0 0 .8rem}
.{e-loan-form}{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:.6rem;align-items:end}
.{e-loan-form} label{display:grid;gap:.2rem;font-size:12.5px;color:var(--muted)}
.{e-loan-form} input,.{e-loan-form} select{min-width:0}
.{e-loan-first}{font-weight:700;margin:1rem 0 .5rem}
.{e-loan-scroll}{max-height:320px;overflow:auto}
.{e-loan-plan}{width:100%;border-collapse:collapse;font-size:13px}
.{e-loan-plan} th,.{e-loan-plan} td{padding:.35rem .5rem;border-bottom:1px solid var(--line);text-align:right}
.{e-loan-note}{font-size:12px;color:var(--muted)}
.{explore}{background:#fff;border-top:1px solid var(--line);padding:2rem 0}
.{explore} h2{font-size:20px;margin:0 0 .8rem}
.{ex-tabs}{display:flex;gap:.3rem;border-bottom:1px solid var(--line);margin-bottom:1rem;overflow-x:auto}
.{ex-tab}{border:0;background:none;padding:.55rem .9rem;font:inherit;color:var(--muted);
  border-bottom:2px solid transparent}
.{ex-tab}[aria-selected=true]{color:var(--brand);border-bottom-color:var(--brand);font-weight:600}
.{ex-places}{display:grid;grid-template-columns:12rem minmax(0,1fr);gap:.5rem 1rem;margin:0;font-size:13.5px}
.{ex-places} dd{margin:0;color:var(--muted)}
.{ex-pay}{width:100%;border-collapse:collapse;font-size:13.5px}
.{ex-pay} caption{text-align:left;color:var(--muted);padding-bottom:.5rem}
.{ex-pay} th,.{ex-pay} td{padding:.45rem .6rem;border-bottom:1px solid var(--line);text-align:left}
.{ex-up} svg{transform:rotate(-90deg);color:#15803d}
.{ex-down} svg{transform:rotate(90deg);color:#b91c1c}
.{ex-firms}{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));
  gap:.6rem}
.{ex-firm}{display:grid;grid-template-columns:40px minmax(0,1fr);gap:0 .6rem;align-items:center;padding:.6rem;
  border:1px solid var(--line);border-radius:var(--radius);color:inherit;text-decoration:none}
.{ex-firm} img{grid-row:span 2;border-radius:8px}
.{ex-firm-count}{font-size:12px;color:var(--muted)}
@media (max-width:640px){.{ex-places}{grid-template-columns:1fr}.{ex-pay}{display:block;overflow-x:auto}}
.{fl-seo},.{fl-groups}{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:1.5rem;
  padding-bottom:1.5rem;margin-bottom:1.5rem;border-bottom:1px solid rgba(255,255,255,.15)}
.{fl-legal}{font-size:12.5px;opacity:.8}
.{fl-follow}{display:flex;gap:1rem;margin:0 0 1rem}
.{st-free}{display:flex;align-items:center;border:1px solid var(--line);border-radius:999px;padding:0 .3rem 0 .8rem;
  background:#fff;flex:1 1 220px;max-width:340px}
.{st-free} input{border:0;outline:0;flex:1;min-width:0;padding:.45rem 0;font:inherit;font-size:13px}
.{st-change}{display:inline-flex;align-items:center;gap:.3rem;border:1px solid var(--line);background:#fff;
  padding:.4rem .8rem;border-radius:var(--radius);cursor:pointer;font:inherit;font-size:13px}
.{sc}{position:fixed;inset:0;z-index:90;background:rgba(0,0,0,.5);display:grid;place-items:center;padding:1rem}
.{sc}[hidden]{display:none}
.{sc-panel}{background:#fff;width:min(820px,100%);max-height:88vh;overflow:auto;padding:1.25rem;position:relative;
  border-radius:var(--radius)}
.{sc-panel} h2{margin:0 2rem 1rem 0;font-size:18px}
.{sc-close}{position:absolute;top:1rem;right:1rem;border:0;background:none;cursor:pointer}
.{sc-sec} h3{font-size:15px;border-left:4px solid var(--brand);padding-left:.5rem}
.{sc-line}{border:1px solid var(--line);margin:0 0 .6rem;padding:.4rem .8rem}
.{sc-line} legend{font-weight:700;font-size:14px}
.{sc-boxes}{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));
  gap:.3rem .8rem;font-size:13px}
.{sc-boxes} label{display:flex;gap:.3rem;align-items:center}
.{sc-foot}{display:flex;justify-content:center;gap:.8rem;padding-top:1rem;position:sticky;bottom:0;background:#fff}
.{e-top}{background:var(--top-bg);color:var(--top-ink);font-size:12.5px}
.{e-top-row}{display:flex;justify-content:space-between;align-items:center;min-height:32px;gap:1rem}
.{e-hot}{display:inline-flex;gap:.3rem;align-items:center}
.{e-top-links}{display:flex;gap:1rem}
.{e-top-links} a{color:inherit;text-decoration:none}
.{e-head}{background:#fff;border-bottom:1px solid var(--line)}
.{e-row}{display:flex;align-items:center;gap:1.25rem;min-height:66px}
.{e-logo} svg{height:32px;width:auto}
.{e-toggle}{display:none}
.{e-list}{display:flex;list-style:none;margin:0;padding:0}
.{e-item}{position:relative}
.{e-link}{display:block;padding:1.4rem .65rem;color:var(--ink);text-decoration:none;font-weight:600;font-size:14px}
.{e-sub}{display:none;position:absolute;top:100%;left:0;z-index:30;list-style:none;margin:0;padding:.5rem 0;
  background:#fff;border:1px solid var(--line);box-shadow:var(--shadow-lg);min-width:230px}
.{e-sub} a{display:flex;justify-content:space-between;gap:1rem;padding:.4rem 1rem;color:var(--ink);
  text-decoration:none;font-size:14px}
.{e-count}{color:var(--muted);font-size:12px}
.{e-item}:hover>.{e-sub},.{e-item}:focus-within>.{e-sub}{display:block}
.{e-acts}{margin-left:auto;display:flex;gap:.6rem;align-items:center}
.{e-post}{background:var(--accent);color:#fff;border-radius:var(--radius);padding:.55rem 1rem;text-decoration:none;
  font-weight:700}
.{e-search}{background:linear-gradient(180deg,var(--soft),#fff);padding:1.5rem 0}
.{e-tabs}{display:flex;gap:.2rem}
.{e-tab}{border:0;background:rgba(0,0,0,.06);padding:.55rem 1rem;border-radius:var(--radius) var(--radius) 0 0;
  font-weight:600;cursor:pointer}
.{e-tab}[aria-selected=true]{background:#fff;color:var(--brand)}
.{e-form}{display:grid;grid-template-columns:minmax(0,2fr) repeat(3,minmax(0,1fr)) auto;gap:.5rem;background:#fff;
  padding:.8rem;border-radius:0 var(--radius) var(--radius);box-shadow:var(--shadow)}
.{e-kw}{display:flex;align-items:center;gap:.4rem;border:1px solid var(--line);border-radius:var(--radius);
  padding:0 .6rem}
.{e-kw} input{border:0;flex:1;min-width:0;padding:.55rem 0;outline:0}
.{e-sel}{border:1px solid var(--line);border-radius:var(--radius);padding:.5rem;background:#fff;min-width:0}
.{e-go}{background:var(--brand);color:#fff;border:0;border-radius:var(--radius);padding:.55rem 1.2rem;font-weight:700}
.{e-bar}{display:flex;flex-wrap:wrap;align-items:center;gap:.6rem 1rem;margin-bottom:1rem}
.{e-chips}{display:flex;gap:.4rem;flex-wrap:wrap;flex-basis:100%}
.{e-chip}{border:1px solid var(--line);border-radius:999px;padding:.3rem .8rem;color:var(--ink);text-decoration:none;
  font-size:13.5px;background:#fff}
.{e-chip}.{is-on}{border-color:var(--brand);color:var(--brand);background:var(--soft)}
.{e-count}{margin:0;color:var(--muted)}
.{e-order}{margin-left:auto;display:flex;gap:.4rem;align-items:center;font-size:13.5px}
.{e-map},.{st-map}{position:sticky;top:1rem;align-self:start}
.{map-canvas}{position:relative;height:420px;border-radius:var(--radius);background-size:cover;background-position:center;
  border:1px solid var(--line)}
.{map-zoom}{position:absolute;right:10px;top:10px;display:grid;gap:4px}
.{mz}{width:32px;height:32px;border:1px solid var(--line);background:#fff;border-radius:4px;display:grid;
  place-items:center}
.{map-note}{font-size:12.5px;color:var(--muted);margin:.4rem 0 0}
.{e-foot}{background:#f3f4f6;margin-top:2.5rem;padding:2rem 0;font-size:13.5px}
.{e-foot} ul{list-style:none;margin:0;padding:0}
.{e-foot} a{color:var(--ink);text-decoration:none}
.{e-foot} h3{font-size:14px;margin:0 0 .6rem}
.{e-foot-top}{display:grid;grid-template-columns:2fr 1fr;gap:2rem;padding-bottom:1.5rem;
  border-bottom:1px solid var(--line)}
.{e-places} ul{columns:3;column-gap:1.5rem}
.{e-places} li{margin-bottom:.35rem;break-inside:avoid}
.{e-badges}{display:flex;gap:.5rem;flex-wrap:wrap;margin-top:1rem}
.{e-groups}{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:1.5rem;padding:1.5rem 0}
.{e-group} li{margin-bottom:.3rem}
.{e-legal}{font-size:12.5px;color:var(--muted)}
.{st-head}{background:#fff;border-bottom:3px solid var(--brand)}
.{st-row}{display:flex;align-items:center;gap:1rem;min-height:58px}
.{st-logo} svg{height:30px;width:auto}
.{st-toggle}{display:none}
.{st-util}{margin-left:auto;display:flex;gap:1rem;list-style:none;padding:0;font-size:13px}
.{st-util} a{color:var(--ink)}
.{st-tab-list}{display:flex;list-style:none;margin:0 auto;gap:.2rem}
.{st-tab}{position:relative}
.{st-tab}>a{display:block;padding:.6rem 1rem;border-radius:6px 6px 0 0;background:var(--soft);color:var(--ink);
  text-decoration:none;font-weight:700;font-size:14px}
.{st-tab}.{is-on}>a{background:var(--brand);color:#fff}
.{st-panel}{display:none;position:absolute;top:100%;left:0;z-index:30;list-style:none;margin:0;padding:.6rem 1rem;
  background:#fff;border:1px solid var(--line);min-width:200px}
.{st-tab}:hover>.{st-panel},.{st-tab}:focus-within>.{st-panel}{display:grid;gap:.3rem}
.{st-search}{margin-top:1.25rem;margin-bottom:1.25rem}
.{st-form}{border:2px solid var(--brand);border-radius:8px;background:#fff;padding:1rem 1.25rem;display:grid;gap:.8rem}
.{st-form-title}{font-size:1rem;margin:0;color:var(--brand)}
.{st-conds}{display:grid;grid-template-columns:7em minmax(0,1fr);margin:0;border-top:1px solid var(--line)}
.{st-conds} dt,.{st-conds} dd{margin:0;padding:.55rem .6rem;border-bottom:1px solid var(--line)}
.{st-conds} dt{background:var(--soft);font-weight:700;font-size:13.5px}
.{st-conds} select{padding:.3rem;max-width:100%}
.{st-rent}{display:flex;gap:.4rem;align-items:center;flex-wrap:wrap}
.{st-checks}{display:flex;gap:.4rem 1rem;flex-wrap:wrap}
.{st-check}{display:inline-flex;gap:.25rem;align-items:center;font-size:14px}
.{st-go}{justify-self:center;display:inline-flex;gap:.4rem;align-items:center;background:var(--accent);color:#fff;
  border:0;border-radius:6px;padding:.7rem 2.5rem;font-weight:700;font-size:15px}
.{st-summary}{display:flex;justify-content:space-between;align-items:center;gap:1rem;padding:.6rem .8rem;
  background:var(--soft);border-radius:6px;margin-bottom:1rem}
.{st-count}{margin:0}
.{st-count} strong{font-size:1.4rem;color:var(--accent);margin:0 .2rem}
.{st-map-title}{font-size:1rem;margin:0 0 .5rem}
.{st-legend}{list-style:none;margin:.5rem 0 0;padding:0;display:flex;gap:1rem;font-size:12.5px}
.{st-legend} li{display:inline-flex;gap:.25rem;align-items:center}
.{st-foot}{background:var(--soft);margin-top:2.5rem;padding:2rem 0;font-size:13.5px}
.{st-foot} a{color:var(--ink)}
.{st-areas} h2{font-size:1rem;margin:0 0 .8rem}
.{st-areas} dl{display:grid;grid-template-columns:10em minmax(0,1fr);margin:0;background:#fff;
  border:1px solid var(--line)}
.{st-areas} dt,.{st-areas} dd{margin:0;padding:.5rem .7rem;border-bottom:1px solid var(--line)}
.{st-areas} dt{font-weight:700;background:#fafafa}
.{st-areas} dd{display:flex;flex-wrap:wrap;gap:.3rem 1rem}
.{st-groups}{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:1.5rem;padding:1.5rem 0}
.{st-group} ul{list-style:none;margin:0;padding:0;display:grid;gap:.3rem}
.{st-group} h3{font-size:14px;margin:0 0 .5rem}
.{st-legal}{font-size:12.5px;color:var(--muted)}
.{cookie}.{cookie-center}{left:50%;top:50%;bottom:auto;right:auto;transform:translate(-50%,-50%);max-width:480px;
  flex-direction:column;align-items:stretch;box-shadow:0 0 0 100vmax rgba(0,0,0,.35)}
@media (max-width:900px){
.{layout}.{has-both}{grid-template-columns:minmax(0,1fr)}
.{layout}.{has-both}>.{side}{display:none}
.{pm}{display:none;flex-basis:100%}
.{pm}[data-open]{display:block}
.{ph-row}{flex-wrap:wrap}
.{pm-toggle},.{e-toggle},.{st-toggle}{display:inline-flex}
.{pm-list}{flex-direction:column}
.{pm-drop}{position:static;display:block;border:0;box-shadow:none;padding:0 0 .5rem 1rem}
.{js-form}{grid-template-columns:1fr 1fr}
.{e-nav}{display:none;flex-basis:100%}
.{e-nav}[data-open]{display:block}
.{e-row}{flex-wrap:wrap}
.{e-list}{flex-direction:column}
.{e-sub}{position:static;display:block;border:0;box-shadow:none}
.{e-form}{grid-template-columns:1fr 1fr}
.{e-kw}{grid-column:1/-1}
.{e-foot-top}{grid-template-columns:1fr}
.{e-places} ul{columns:2}
.{st-tabs}{display:none}
.{st-tabs}[data-open]{display:block}
.{st-tab-list}{flex-direction:column}
.{st-util}{display:none}
.{st-conds}{grid-template-columns:1fr}
.{st-areas} dl{grid-template-columns:1fr}
}
@media (max-width:640px){
.{js-form}{grid-template-columns:1fr}
.{e-form}{grid-template-columns:1fr}
.{e-top-links} a:nth-child(-n+2){display:none}
.{map-canvas}{height:260px}
}
"""
