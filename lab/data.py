"""Generated data: names, titles, prices and dates in seven languages.

Everything comes from a seeded :class:`random.Random`, so the same seed always
gives the same records. Brand, shop and person names are made up from syllables
and word lists; none of them is meant to be a real name.
"""

from __future__ import annotations

import dataclasses
import datetime as dt
import hashlib
import random
from typing import Callable

# --- randomness -------------------------------------------------------------


def rng(*parts: object) -> random.Random:
    """A generator seeded by the joined parts (stable across runs and machines)."""
    return random.Random("|".join(str(p) for p in parts))


def token(*parts: object, length: int = 6) -> str:
    """A short, stable, lowercase hex token."""
    return hashlib.sha256("|".join(str(p) for p in parts).encode()).hexdigest()[:length]


# --- value types --------------------------------------------------------------


@dataclasses.dataclass(frozen=True)
class Money:
    amount: float
    currency: str  # USD, EUR, JPY, KRW, THB, VND, SAR


@dataclasses.dataclass(frozen=True)
class Area:
    square_meters: float


MONTHS_EN = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MONTHS_DE = ["Jan.", "Feb.", "März", "Apr.", "Mai", "Juni", "Juli", "Aug.", "Sept.", "Okt.", "Nov.", "Dez."]
MONTHS_TH = ["ม.ค.", "ก.พ.", "มี.ค.", "เม.ย.", "พ.ค.", "มิ.ย.", "ก.ค.", "ส.ค.", "ก.ย.", "ต.ค.", "พ.ย.", "ธ.ค."]
MONTHS_AR = [
    "يناير",
    "فبراير",
    "مارس",
    "أبريل",
    "مايو",
    "يونيو",
    "يوليو",
    "أغسطس",
    "سبتمبر",
    "أكتوبر",
    "نوفمبر",
    "ديسمبر",
]
MONTHS_HIJRI = [
    "محرم",
    "صفر",
    "ربيع الأول",
    "ربيع الآخر",
    "جمادى الأولى",
    "جمادى الآخرة",
    "رجب",
    "شعبان",
    "رمضان",
    "شوال",
    "ذو القعدة",
    "ذو الحجة",
]
THAI_DIGITS = str.maketrans("0123456789", "๐๑๒๓๔๕๖๗๘๙")
ARABIC_DIGITS = str.maketrans("0123456789,", "٠١٢٣٤٥٦٧٨٩٬")


def group_digits(n: int, sep: str) -> str:
    return f"{n:,}".replace(",", sep)


def thai_digits(text: str) -> str:
    return text.translate(THAI_DIGITS)


def arabic_digits(text: str) -> str:
    """Arabic-Indic digits, with the Arabic thousands separator."""
    return text.translate(ARABIC_DIGITS)


def fmt_int(n: int, lang: str) -> str:
    if lang == "ar":
        return arabic_digits(group_digits(n, ","))
    return group_digits(n, "." if lang in ("de", "vi") else ",")


def hijri(d: dt.date) -> tuple:
    """The date in the tabular Islamic calendar: (year, month, day)."""
    jdn = d.toordinal() + 1721425
    ell = jdn - 1948440 + 10632
    n = (ell - 1) // 10631
    ell = ell - 10631 * n + 354
    j = ((10985 - ell) // 5316) * ((50 * ell) // 17719) + (ell // 5670) * ((43 * ell) // 15238)
    ell = ell - ((30 - j) // 15) * ((17719 * j) // 50) - (j // 16) * ((15238 * j) // 43) + 29
    month = (24 * ell) // 709
    day = ell - (709 * month) // 24
    return 30 * n + j - 30, month, day


def fmt_hijri(d: dt.date) -> str:
    y, m, day = hijri(d)
    return f"{day} {MONTHS_HIJRI[m - 1]} {y} هـ"


def fmt_money(m: Money) -> str:
    if m.currency == "USD":
        whole, cents = divmod(round(m.amount * 100), 100)
        return f"${group_digits(whole, ',')}.{cents:02d}"
    if m.currency == "EUR":
        whole, cents = divmod(round(m.amount * 100), 100)
        return f"{group_digits(whole, '.')},{cents:02d} €"
    if m.currency == "JPY":
        return f"¥{group_digits(round(m.amount), ',')}"
    if m.currency == "KRW":
        return f"{group_digits(round(m.amount), ',')}원"
    if m.currency == "THB":
        return f"฿{group_digits(round(m.amount), ',')}"
    if m.currency == "VND":
        return f"{group_digits(round(m.amount), '.')} ₫"
    if m.currency == "SAR":
        return f"{arabic_digits(group_digits(round(m.amount), ','))} ر.س"
    raise ValueError(m.currency)


def fmt_date(d: dt.date, lang: str, style: int = 0) -> str:
    """Style 0 is the site's usual format; style 1 is the format after a redesign."""
    if lang == "en":
        return d.isoformat() if style == 0 else f"{MONTHS_EN[d.month - 1]} {d.day}, {d.year}"
    if lang == "ko":
        return f"{d.year}.{d.month:02d}.{d.day:02d}" if style == 0 else d.isoformat()
    if lang == "de":
        return f"{d.day:02d}.{d.month:02d}.{d.year}" if style == 0 else f"{d.day}. {MONTHS_DE[d.month - 1]} {d.year}"
    if lang == "ja":
        return f"{d.year}/{d.month:02d}/{d.day:02d}" if style == 0 else f"{d.year}年{d.month}月{d.day}日"
    if lang == "th":  # the Buddhist year; the redesign writes Thai digits
        text = f"{d.day} {MONTHS_TH[d.month - 1]} {d.year + 543}"
        return text if style == 0 else thai_digits(text)
    if lang == "vi":
        return f"{d.day:02d}/{d.month:02d}/{d.year}" if style == 0 else f"{d.day} tháng {d.month}, {d.year}"
    if lang == "ar":  # ordinary digits; the redesign writes Arabic-Indic digits
        return (
            f"{d.day} {MONTHS_AR[d.month - 1]} {d.year}" if style == 0 else arabic_digits(f"{d.day}/{d.month}/{d.year}")
        )
    raise ValueError(lang)


def fmt_area(a: Area, lang: str = "ja") -> str:
    if lang == "vi":
        whole = a.square_meters == int(a.square_meters)
        return f"{int(a.square_meters)} m²" if whole else f"{a.square_meters:.1f}".replace(".", ",") + " m²"
    return f"{a.square_meters:.1f}㎡"


def display(value: object, lang: str, style: int = 0) -> str:
    """The text a value shows on screen."""
    if isinstance(value, Money):
        return fmt_money(value)
    if isinstance(value, dt.date):
        return fmt_date(value, lang, style)
    if isinstance(value, Area):
        return fmt_area(value, lang)
    if isinstance(value, bool):
        raise TypeError("booleans have no display form")
    if isinstance(value, int):
        return fmt_int(value, lang)
    return str(value)


# --- names --------------------------------------------------------------------

_SYL = [
    "ka",
    "lo",
    "ver",
    "mi",
    "dra",
    "sen",
    "tol",
    "ri",
    "bel",
    "no",
    "qua",
    "zan",
    "pe",
    "lu",
    "tor",
    "wen",
    "sa",
    "dim",
]


def made_up_word(r: random.Random, syllables: tuple[int, int] = (2, 3)) -> str:
    return "".join(r.choice(_SYL) for _ in range(r.randint(*syllables))).capitalize()


def byline(r: random.Random) -> str:
    """A made-up person name: an initial and a syllable surname."""
    return f"{r.choice('ABCDEFGHJKLMNPRSTVW')}. {made_up_word(r)}"


def company(r: random.Random) -> str:
    return f"{made_up_word(r)} {r.choice(['Labs', 'Works', 'Systems', 'Studio', 'Collective', 'Logistics', 'Health'])}"


_HANDLE_A = ["kaffee", "nord", "wald", "berg", "funk", "stern", "moos", "blatt"]
_HANDLE_B = ["fuchs", "licht", "see", "pilz", "rad", "kiesel"]


def handle(r: random.Random) -> str:
    """A forum user name."""
    return f"{r.choice(_HANDLE_A)}{r.choice(_HANDLE_B)}{r.randint(2, 98)}"


# --- vocabularies -------------------------------------------------------------

EN_ADJ = [
    "Amber",
    "Copper",
    "Slate",
    "Linen",
    "Cedar",
    "Harbor",
    "Moss",
    "Pebble",
    "Indigo",
    "Saffron",
    "Birch",
    "Coral",
    "Granite",
    "Willow",
    "Juniper",
    "Maple",
    "Onyx",
    "Fern",
    "Clay",
    "Ivory",
]
EN_PRODUCT = [
    "Kettle",
    "Desk Lamp",
    "Backpack",
    "Water Bottle",
    "Throw Blanket",
    "Chef Knife",
    "Bike Light",
    "Planter",
    "Headphones",
    "Notebook",
    "Wall Clock",
    "Rain Jacket",
    "Camp Stove",
    "Pour-Over Set",
    "Cutting Board",
    "Tote Bag",
    "Travel Mug",
    "Desk Fan",
    "Wool Socks",
    "Cast Iron Pan",
]
EN_SELLERS_SUFFIX = ["Supply", "Goods", "Outfitters", "Home", "Store"]
EN_NEWS_TOPICS = [
    "river cleanup",
    "night bus routes",
    "school lunch menu",
    "library hours",
    "bike lane plan",
    "harbor festival",
    "water rates",
    "park renovation",
    "recycling rules",
    "tram extension",
    "heat pump grants",
    "public Wi-Fi",
    "market square",
    "flood barriers",
    "city budget",
    "community garden",
    "museum night",
    "tree planting",
    "parking fees",
    "youth orchestra",
]
EN_NEWS_VERBS = [
    "Council approves",
    "Residents debate",
    "New study questions",
    "City delays",
    "Volunteers expand",
    "Mayor's office reviews",
    "Board rejects",
    "Neighbors celebrate",
    "Report praises",
    "Survey finds support for",
]
EN_SECTIONS = ["Local", "Science", "Business", "Culture", "Sports", "Weather"]
EN_SCIENCE = [
    "Ocean sensors track",
    "Students build",
    "Lab tests show",
    "Satellite images map",
    "Researchers count",
    "A new telescope sees",
    "Soil samples reveal",
    "Field team tags",
]
EN_SCIENCE_OBJ = [
    "coastal erosion",
    "urban bees",
    "glacier melt",
    "night sky glow",
    "river plankton",
    "storm surges",
    "migrating geese",
    "algae blooms",
    "city heat islands",
    "forest fungi",
]
EN_ROLES = [
    "Backend Engineer",
    "Data Analyst",
    "Platform Engineer",
    "Support Engineer",
    "UX Researcher",
    "Data Engineer",
    "Payroll Specialist",
    "Content Designer",
    "Solutions Architect",
    "Office Manager",
    "Product Designer",
    "Support Specialist",
    "QA Engineer",
    "Site Reliability Engineer",
    "Technical Writer",
    "Frontend Engineer",
    "Recruiter",
    "Account Manager",
    "Mobile Developer",
    "Security Analyst",
]
EN_LEVELS = ["Junior", "Senior", "Lead", "Staff", "Associate", "Principal", "Mid-level", "Contract"]
EN_CITIES = ["Riverton", "Lakeside", "Northgate", "Millbrook", "Eastport", "Ashford", "Brookvale", "Fairhaven"]
EN_EVENTS_A = ["Jazz", "Poetry", "Board Game", "Film", "Salsa", "Science", "Comedy", "Choir", "Craft", "Trivia"]
EN_EVENTS_B = ["Night", "Evening", "Workshop", "Meetup", "Marathon", "Showcase", "Festival", "Session"]
EN_VENUES = [
    "Hall 3, Riverside Center",
    "The Old Mill",
    "Harbor Pavilion",
    "Library Annex",
    "North Park Stage",
    "Glasshouse Room",
    "Station Square Hall",
    "Lantern Theater",
]
EN_REVIEW = [
    "Does the job",
    "Better than expected",
    "Sturdy and simple",
    "Not for small kitchens",
    "Great value",
    "Returned after a week",
    "Exactly as described",
    "Quieter than my old one",
    "Nice color, thin fabric",
    "Would buy again",
]
EN_BOOKS = [
    "The Quiet Orchard",
    "A Map of Small Rivers",
    "Notes from the Lighthouse",
    "The Clockmaker's Garden",
    "Seven Winters North",
    "Paper Boats",
    "The Salt Road",
    "Letters to the Harbor",
    "An Atlas of Rain",
    "The Last Ferry",
    "Under the Linden",
    "Tidewater",
]
EN_DISHES = [
    "Lentil Soup",
    "Lemon Risotto",
    "Roast Squash Salad",
    "Miso Noodles",
    "Bean Chili",
    "Herb Omelette",
    "Pear Crumble",
    "Tomato Galette",
    "Coconut Curry",
    "Barley Stew",
    "Spinach Pie",
    "Ginger Rice",
]
EN_NOTES = [
    "Changing the shelf layout",
    "Notes on sourdough",
    "A week without a car",
    "Fixing the old radio",
    "Seed swap recap",
    "Learning the ukulele",
    "Winter balcony plants",
    "Repairing a wool sweater",
    "Bookbinding basics",
    "Our street's oldest tree",
    "Mending a bike tire",
    "Composting in a flat",
]

KO_TOPICS = [
    "주민 안전 교육",
    "하천 정비 사업",
    "공공 와이파이 확대",
    "전통시장 주차장",
    "어린이 놀이터 점검",
    "청년 창업 지원",
    "겨울철 제설 대책",
    "도서관 운영 시간 변경",
    "자전거 도로 보수",
    "경로당 난방비 지원",
    "공원 산책로 조성",
    "생활 폐기물 수거 일정",
    "주민 참여 예산",
    "소상공인 경영 상담",
    "가로등 교체 공사",
    "버스 정류장 개선",
]
KO_KINDS = ["안내", "공고", "모집", "알림", "결과 공고", "변경 안내"]
KO_DEPTS = [
    "시민안전과",
    "도시계획과",
    "복지정책과",
    "환경위생과",
    "문화관광과",
    "교통행정과",
    "경제일자리과",
    "건설과",
]
KO_STATUS = ["답변완료", "처리중", "접수"]
KO_QUESTIONS = ["문의드립니다", "개선 요청", "확인 부탁드립니다", "민원 접수", "건의합니다"]

DE_TOPICS = [
    "Fahrradreparatur",
    "Sauerteig",
    "Balkongarten",
    "Mietvertrag",
    "Wanderroute im Harz",
    "Heizungsablesung",
    "Nachbarschaftsflohmarkt",
    "Zugverspätung",
    "Kaffeemühle",
    "Laptopakku",
    "Vereinsfest",
    "Regenjacke",
    "Wohnungsbesichtigung",
    "Brotbackautomat",
    "Gartenteich",
    "Hundeschule",
]
DE_FORMS = [
    "Frage zu {t}",
    "Erfahrungen mit {t}?",
    "{t}: wer kennt sich aus?",
    "Tipps für {t} gesucht",
    "Problem mit {t}",
    "Kurzer Bericht: {t}",
]
DE_SENTENCES = [
    "Bei mir hat das gut funktioniert",
    "Ich würde es noch einmal versuchen",
    "Hast du schon den Händler gefragt",
    "Das Thema hatten wir letztes Jahr schon",
    "Danke für den Hinweis",
    "Bei uns im Haus war es genauso",
    "Ich sehe das etwas anders",
    "Gibt es dazu ein Foto",
    "Das klingt nach einem Wackelkontakt",
    "Am Wochenende kann ich mir das ansehen",
    "Vielleicht hilft ein neuer Filter",
    "Genau das habe ich gesucht",
]

JA_STATIONS = ["桜ヶ丘", "川辺", "北町", "港南", "緑町", "東台", "西浜", "中央公園", "旭橋", "若葉"]
JA_LAYOUTS = ["1K", "1DK", "1LDK", "2LDK", "ワンルーム", "3LDK"]
JA_KINDS = ["マンション", "アパート", "テラスハウス"]
JA_HOTELS = ["旅館", "ホテル", "ゲストハウス", "民宿"]
JA_HOTEL_NAMES = ["湯けむり", "松風", "白波", "朝霧", "山桜", "月見", "青葉", "潮騒", "星屑", "花水木"]


# Thai: words run together without spaces; a title is [thing][feature][color][size].
TH_THINGS = [
    "แก้วน้ำ",
    "กระเป๋าเป้",
    "หมอนอิง",
    "ผ้าห่ม",
    "รองเท้าผ้าใบ",
    "เสื้อยืด",
    "หูฟังไร้สาย",
    "โคมไฟตั้งโต๊ะ",
    "กระติกน้ำ",
    "จานเซรามิก",
    "ร่มพับ",
    "พัดลมพกพา",
    "ถุงเท้า",
    "หม้อหุงข้าว",
    "เก้าอี้พับ",
    "กล่องข้าว",
]
TH_FEATURES = ["กันน้ำ", "น้ำหนักเบา", "เก็บความเย็น", "ผ้าฝ้าย", "ลายทาง", "แบบพกพา", "ทรงมินิมอล", "ใส่ได้ทุกวัน"]
TH_COLORS = ["สีครีม", "สีดำ", "สีขาว", "สีเทา", "สีน้ำเงิน", "สีชมพู", "สีเขียวมะกอก", "สีน้ำตาล"]
TH_SIZES = ["ขนาดเล็ก", "ขนาดกลาง", "ขนาดใหญ่", "รุ่นใหม่", "แพ็คคู่"]
TH_SHOP_A = ["ของดี", "บ้านสวย", "มีสุข", "ใจดี", "สบายใจ", "ทองคำ", "ฟ้าใส", "ร่มเย็น"]
TH_SHOP_B = ["ช็อป", "สโตร์", "มาร์ท", "เฮาส์", "พลาซ่า"]
TH_PLACES = ["บ้านสวนลาภ", "ท่าทองดี", "หนองแก้วใส", "บางไผ่งาม", "นาทรายทอง", "ห้วยศรีสุข", "โคกสำราญใหม่", "วังน้ำใส"]

# Vietnamese: made-up wards; a rental title is "Cho thuê [kind] [feature], [ward]".
VI_KINDS = ["căn hộ", "nhà phố", "phòng trọ", "nhà riêng", "căn hộ dịch vụ", "chung cư mini"]
VI_FEATURES = [
    "2 phòng ngủ",
    "1 phòng ngủ",
    "3 phòng ngủ",
    "gần chợ",
    "nội thất đầy đủ",
    "có ban công",
    "view sông",
    "hẻm xe hơi",
    "mới xây",
]
VI_PLACES = [
    "Phường Lạc Hồng",
    "Phường Mỹ Thạnh",
    "Phường Tân An Đông",
    "Phường Hòa Lợi",
    "Phường Bình Khê",
    "Phường An Phú Tây",
    "Phường Thuận Giao Mới",
    "Phường Phước Long Hạ",
]
VI_GOODS = ["Xe máy cũ", "Tủ lạnh", "Bàn làm việc", "Máy giặt", "Ghế sofa", "Quạt đứng", "Tủ quần áo", "Nồi chiên"]
VI_GOODS_NOTE = ["còn mới 90%", "giá rẻ", "ít dùng", "bảo hành 3 tháng", "như mới"]
VI_NAMES_A = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Võ", "Đặng", "Bùi"]
VI_NAMES_B = ["Minh Anh", "Thu Hà", "Quốc Bảo", "Ngọc Lan", "Đức Huy", "Thanh Tâm", "Gia Hân", "Văn Long"]

# Arabic: made-up places, teams and brands; Latin names and numbers sit inside the sentences.
AR_PLACES = ["حي النخيل", "حي الياسمين", "حي المرجان", "حي الندى", "حي الواحة", "حي الربيع", "حي السوسن", "حي الفيروز"]
AR_CITIES = ["الواحة", "رمال الشرق", "وادي النور", "المرسى", "الهضبة", "الساحل الأخضر"]
AR_SECTIONS = ["محليات", "اقتصاد", "رياضة", "ثقافة", "تقنية", "منوعات"]
AR_THINGS = ["مكتبة عامة", "حديقة", "جسر للمشاة", "مركز صحي", "سوق شعبي", "ملعب", "مدرسة", "محطة حافلات"]
AR_GOODS = ["الخضار", "الذهب", "الإيجارات", "القهوة", "الوقود", "الأسماك"]
AR_TEAMS = ["النجوم", "الصقور", "الأمواج", "الشروق", "الفرسان", "الرمال"]
AR_APPS = ["Nuvio", "Qarta", "Lumo", "Taybo", "Zenra", "Falak"]
AR_SERVICES = ["النقل", "التوصيل", "الدفع", "الحجز"]
AR_FIRST = ["أحمد", "سارة", "خالد", "ليلى", "عمر", "نورة", "يوسف", "مريم", "فهد", "هند"]
AR_LAST = ["السالم", "الأحمد", "الخطيب", "النجار", "الحداد", "العلي", "الشامي", "الكردي"]
AR_ITEMS = ["سيارة", "دراجة نارية", "هاتف", "ثلاجة", "غسالة", "كنبة", "طاولة طعام", "حاسوب محمول"]
AR_MODELS = ["Zentra X5", "Kovo 12", "Ardel S3", "Miro Pro", "Talvo 7", "Nexa Lite"]
AR_CONDITION = ["بحالة ممتازة", "استعمال خفيف", "جديد بالكرتون", "للبيع العاجل"]


def ar_headline(r: random.Random) -> str:
    """A made-up news headline; some carry Latin names and ordinary digits."""
    form = r.randrange(6)
    if form == 0:
        return f"افتتاح {r.choice(AR_THINGS)} في {r.choice(AR_PLACES)} بتكلفة {r.randint(2, 40)} مليون ريال"
    if form == 1:
        return f"بلدية {r.choice(AR_CITIES)} تعلن موعد افتتاح {r.choice(AR_THINGS)} في {r.choice(AR_PLACES)}"
    if form == 2:
        return f"ارتفاع أسعار {r.choice(AR_GOODS)} بنسبة {r.randint(3, 19)}% في {r.choice(AR_CITIES)}"
    if form == 3:
        a, b = r.sample(AR_TEAMS, 2)
        return f"فريق {a} يفوز على {b} بنتيجة {r.randint(1, 4)}-{r.randint(0, 2)}"
    if form == 4:
        return f"إطلاق تطبيق {r.choice(AR_APPS)} لخدمات {r.choice(AR_SERVICES)} في {r.choice(AR_CITIES)}"
    return f"مهرجان {r.choice(AR_CITIES)} للكتاب يستقبل {r.randint(12, 95)} ألف زائر"


def unique(make: Callable[[random.Random], str], r: random.Random, taken: set[str]) -> str:
    """Call ``make`` until it returns something new; number it as a last resort."""
    for _ in range(200):
        value = make(r)
        if value not in taken:
            taken.add(value)
            return value
    base = make(r)
    n = 2
    while f"{base} ({n})" in taken:
        n += 1
    taken.add(f"{base} ({n})")
    return f"{base} ({n})"


def days_ago(today: dt.date, r: random.Random, low: int = 0, high: int = 30) -> dt.date:
    return today - dt.timedelta(days=r.randint(low, high))


def days_ahead(today: dt.date, r: random.Random, low: int = 1, high: int = 40) -> dt.date:
    return today + dt.timedelta(days=r.randint(low, high))


def usd(r: random.Random, low: int, high: int) -> Money:
    return Money(r.randint(low, high) + r.choice([0.0, 0.49, 0.99, 0.5]), "USD")
