"""A job board: opening cards, a script-drawn remote list, openings by company and internships."""

from __future__ import annotations

from .. import data as D
from .frame import SERIF, CJK, Look, palette  # noqa: F401
from .skeleton import RecordForm, Skeleton
from .model import Field, Page, Site

SITE = Site("jobs", "Labworks Jobs", "en", "Openings at companies that do not exist", "/jobs/", style="module")

ROLE = Field("title", {"en": "Role", "de": "Stelle"}, "title")
COMPANY = Field("company", {"en": "Company", "de": "Firma"}, "who")
LOCATION = Field("location", {"en": "Location", "de": "Ort"}, "place")
SALARY = Field("salary", {"en": "Salary", "de": "Gehalt"}, "amt", numeric=True)
POSTED = Field("posted", {"en": "Posted", "de": "Veröffentlicht"}, "when", numeric=True)
TIMEZONE = Field("timezone", {"en": "Time zones", "de": "Zeitzonen"}, "place")
STIPEND = Field("stipend", {"en": "Stipend", "de": "Vergütung"}, "amt", numeric=True)
TEAM = Field("team", {"en": "Team size", "de": "Teamgröße"}, "count", numeric=True)
CONTRACT = Field("contract", {"en": "Contract", "de": "Vertrag"}, "tag")


def _job(r, today, taken):
    title = D.unique(lambda r: f"{r.choice(D.EN_LEVELS)} {r.choice(D.EN_ROLES)}", r, taken)
    low = r.randint(55, 150)
    return {
        "title": title,
        "title_long": f"{title}, {r.choice(['payments team', 'growth team', 'platform group', 'customer squad'])}",
        "company": D.company(r),
        "location": r.choice(D.EN_CITIES),
        "salary": f"${low}k–${low + r.choice([15, 20, 30, 40])}k",
        "posted": D.days_ago(today, r, 0, 21),
        "timezone": r.choice(["UTC−8 to UTC−3", "UTC−5 to UTC+1", "UTC to UTC+3", "UTC+5 to UTC+10"]),
        "stipend": f"${D.fmt_int(r.randint(18, 42) * 100, 'en')}/mo",
        "team": r.randint(3, 60),
        "contract": r.choice(["Full time", "Part time", "Fixed term"]),
    }


def _companies_job(r, today, taken):
    rec = _job(r, today, taken)
    rec["company"] = D.company(D.rng("jobs-companies", r.randint(0, 3)))
    return rec


def _lookalike(r, today, taken):
    """A job in a side list: same shape as a record, never one of them."""
    title = D.unique(lambda r: f"{r.choice(D.EN_LEVELS)} {r.choice(D.EN_ROLES)}", r, taken)
    low = r.randint(55, 150)
    return {
        "title": title,
        "price": f"{D.company(r)} · ${low}k–${low + 20}k",
        "rating": f"{r.randint(30, 50) / 10:.1f}",
    }


_COMPANIES = D.rng("jobs", "companies")
SKELETON = Skeleton(
    name="portal",
    blocks=(
        "skip",
        "header:portal",
        "search:jobs",
        "crumbs",
        "@content",
        "newsletter",
        "explore:jobs",
        "footer:portal",
        "totop",
    ),
    frame="both",
    side=("job-filters", "recommended"),
    main=("heading", "above", "content", "pager", "rails"),
    above="sort",
    rails="below",
    tags="mixed",
    record=RecordForm(
        card_tag="article", card_list="div", fields_as="list", title_tag="h2", list_heading="h2", list_shape="stack"
    ),
    sprite="inline",
    rail_form="strip",
)


LOOK = Look(
    palette=palette(
        "#4338ca",
        "#0ea5e9",
        ink="#1e1b4b",
        muted="#64748b",
        bg="#f5f6fb",
        soft="#eef0fb",
        line="#e2e5f1",
        radius=10,
        top=("#1e1b4b", "#c7d2fe"),
        foot=("#1e1b4b", "#c7d2fe"),
        star="#6366f1",
    ),
    categories=("Engineering", "Data", "Design", "Product", "Marketing", "Sales", "Support", "Operations"),
    words=tuple(D.EN_ROLES),
    brands=tuple(D.company(_COMPANIES) for _ in range(8)),
    swatches=(),
    lookalike=_lookalike,
    skeleton=SKELETON,
    hero_pages=("jobs/openings",),
    filter_pages=("jobs/openings", "jobs/internships"),
    logo_color="#4338ca",
    cart=False,
    primary=("add_to_cart", "i-check"),
    extra_css="""
.{search}{border-radius:10px}
.{card}{border-radius:14px}
.{card} .{pic},.{card} .{photo}{aspect-ratio:16/9;object-fit:cover}
.{btn-cart}{background:#fff;color:var(--brand)}
""",
)


PAGES = [
    Page(
        "jobs/openings",
        "jobs",
        "/openings",
        "en",
        "Open roles",
        "cards",
        (ROLE, COMPANY, LOCATION, SALARY, POSTED),
        _job,
        count=12,
        date_field="posted",
        who_field="company",
        sidebar="Similar roles",
        main_heading="New this week",
        droppable="location",
        extra=CONTRACT,
        targets=("salary", "posted"),
        image="picture",
    ),
    Page(
        "jobs/remote",
        "jobs",
        "/remote",
        "en",
        "Remote roles",
        "cards",
        (ROLE, COMPANY, TIMEZONE, SALARY, POSTED),
        _job,
        count=12,
        date_field="posted",
        who_field="company",
        droppable="timezone",
        extra=TEAM,
        targets=("salary",),
        script_rendered=True,
    ),
    Page(
        "jobs/companies",
        "jobs",
        "/companies",
        "en",
        "Openings by company",
        "grouped",
        (ROLE, COMPANY, LOCATION, POSTED),
        _companies_job,
        count=12,
        group_field="company",
        date_field="posted",
        droppable="location",
        extra=CONTRACT,
        targets=("posted",),
    ),
    Page(
        "jobs/internships",
        "jobs",
        "/internships",
        "en",
        "Internships",
        "list",
        (ROLE, COMPANY, LOCATION, STIPEND, POSTED),
        _job,
        count=10,
        date_field="posted",
        who_field="company",
        droppable="location",
        extra=TEAM,
        targets=("stipend",),
    ),
]
