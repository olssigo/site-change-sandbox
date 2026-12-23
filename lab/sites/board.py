"""A public-office board in Korean: notice, press release, answer and tender tables."""

from __future__ import annotations

from .. import data as D
from .frame import SERIF, CJK, Look, palette  # noqa: F401
from .skeleton import RecordForm, Skeleton
from .model import Field, Page, Site

SITE = Site(
    "board",
    "랩시청",
    "ko",
    "시험용 가상 기관 — 실제 기관이 아닙니다",
    "/board/view.do",
    item_query="nttId",
    style="legacy",
)

NO = Field("no", {"ko": "번호"}, "no", numeric=True)
TITLE = Field("title", {"ko": "제목"}, "title")
DEPT = Field("dept", {"ko": "담당부서"}, "who")
DATE = Field("date", {"ko": "등록일"}, "when", numeric=True)
VIEWS = Field("views", {"ko": "조회수"}, "count", numeric=True)
FILE = Field("file", {"ko": "첨부"}, "file")
STATUS = Field("status", {"ko": "처리상태"}, "tag")
ANSWERED = Field("date", {"ko": "답변일"}, "when", numeric=True)
BUDGET = Field("budget", {"ko": "추정가격"}, "amt", numeric=True)
DEADLINE = Field("deadline", {"ko": "마감일"}, "when", numeric=True)
PHONE = Field("phone", {"ko": "문의"}, "note")


def _post(r, today, taken):
    title = D.unique(lambda r: f"2027년 {r.choice(D.KO_TOPICS)} {r.choice(D.KO_KINDS)}", r, taken)
    date = D.days_ago(today, r, 0, 40)
    return {
        "title": title,
        "title_long": f"{title} (세부 일정 및 신청 방법 포함)",
        "dept": r.choice(D.KO_DEPTS),
        "date": date,
        "views": r.randint(12, 9800),
        "file": f"{title.split()[1]}_{date.month:02d}{date.day:02d}.{r.choice(['hwp', 'pdf', 'hwpx'])}",
        "status": r.choice(D.KO_STATUS),
        "budget": D.Money(r.randint(8, 900) * 100000, "KRW"),
        "deadline": D.days_ahead(today, r, 3, 30),
        "phone": f"02-{r.randint(100, 999)}-{r.randint(1000, 9999)}",
    }


def _question(r, today, taken):
    rec = _post(r, today, taken)
    taken.discard(rec["title"])
    title = D.unique(lambda r: f"{r.choice(D.KO_TOPICS)} 관련 {r.choice(D.KO_QUESTIONS)}", r, taken)
    rec["title"] = title
    rec["title_long"] = f"{title} (첨부 사진 있음)"
    return rec


def _lookalike(r, today, taken):
    """A post in a side list: same shape as a record, never one of them."""
    title = D.unique(lambda r: f"2027년 {r.choice(D.KO_TOPICS)} {r.choice(D.KO_KINDS)}", r, taken)
    return {"title": title, "price": f"{r.choice(D.KO_DEPTS)} · {D.fmt_date(D.days_ago(today, r, 0, 60), 'ko')}"}


# A city hall site of the older kind: divs with ids, a government bar, a two-row menu, the section menu on the
# left, a count above the board and a search form under it, a satisfaction survey, an agency footer. A notice
# opens in the old system: the whole page in one table.
SKELETON = Skeleton(
    name="agency",
    blocks=(
        "skip:multi",
        "govbar",
        "header:agency",
        "menu:two-row",
        "allmenu",
        "hero:quick",
        "@content",
        "banners",
        "footer:agency",
    ),
    frame="left",
    side=("submenu", "rails"),
    main=("crumbs", "heading", "above", "content", "pager", "search", "survey", "owner"),
    above="count",
    below="pager-search",
    rails="side",
    tags="div",
    wraps=("sub-content", "board-wrap"),
    record=RecordForm(caption=True, colgroup=True),
    root="wrap",
    table_paths=("/board/view.do",),
    sprite="file",
)

LOOK = Look(
    palette=palette(
        "#1d4e89",
        "#c92a2a",
        font=CJK,
        size="14px",
        ink="#222",
        muted="#666",
        bg="#fff",
        soft="#f2f5f9",
        line="#d5dbe3",
        radius=0,
        shadow="none",
        top=("#f2f5f9", "#444"),
        foot=("#2b2f36", "#c3c8d0"),
        menu=("#1d4e89", "#fff"),
    ),
    categories=(
        "알림·소식",
        "시민 참여",
        "정보 공개",
        "분야별 정보",
        "민원 안내",
        "복지·건강",
        "문화·관광",
        "기관 소개",
    ),
    words=tuple(D.KO_TOPICS),
    brands=tuple(D.KO_DEPTS),
    swatches=(),
    lookalike=_lookalike,
    skeleton=SKELETON,
    hero_pages=("board/notices",),
    filter_pages=("board/notices", "board/press", "board/answers", "board/tenders"),
    logo_color="#1d4e89",
    cart=False,
    primary=None,
    side="submenu",
    rail_photos=False,
    extra_css="""
.{menu-link}{color:#fff}
.{menu-top}:hover>.{menu-link}{color:#fff;text-decoration:underline}
.{heading}{font-size:1.5rem;padding-bottom:.6rem;border-bottom:2px solid var(--ink)}
.{tbl} th{border-top:2px solid var(--ink);background:#f7f7f7;font-weight:700}
.{tbl} td,.{tbl} th{text-align:center;border-bottom:1px solid var(--line)}
.{tbl-wrap}{border:0;border-radius:0}
.{search}{border-radius:0;border-width:3px}
""",
)


PAGES = [
    Page(
        "board/notices",
        "board",
        "/notice/list.do",
        "ko",
        "공지사항",
        "table",
        (NO, TITLE, DEPT, DATE, VIEWS),
        _post,
        count=10,
        swap_columns=("date", "views"),
        date_field="date",
        paginated=True,
        droppable="dept",
        extra=FILE,
        targets=("views", "date"),
        sequence_field="no",
    ),
    Page(
        "board/press",
        "board",
        "/press/list.do",
        "ko",
        "보도자료",
        "table",
        (NO, TITLE, DEPT, DATE, FILE, VIEWS),
        _post,
        count=10,
        swap_columns=("date", "views"),
        date_field="date",
        droppable="file",
        extra=PHONE,
        targets=("views",),
        sequence_field="no",
    ),
    Page(
        "board/answers",
        "board",
        "/minwon/list.do",
        "ko",
        "민원 답변",
        "table",
        (NO, TITLE, STATUS, ANSWERED, VIEWS),
        _question,
        count=10,
        swap_columns=("date", "views"),
        date_field="date",
        droppable="status",
        extra=DEPT,
        targets=("views", "date"),
        sequence_field="no",
    ),
    Page(
        "board/tenders",
        "board",
        "/bid/list.do",
        "ko",
        "입찰 공고",
        "table",
        (NO, TITLE, BUDGET, DEADLINE, DEPT),
        _post,
        count=10,
        swap_columns=("budget", "deadline"),
        date_field="deadline",
        droppable="dept",
        extra=PHONE,
        targets=("budget",),
        sequence_field="no",
    ),
]
