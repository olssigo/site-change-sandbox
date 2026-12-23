"""Settings, read from ``lab.toml``.

Python 3.11+ reads the file with :mod:`tomllib`. Older versions use a small
reader that understands the subset the settings file uses: tables, strings,
integers, floats, booleans and flat arrays.
"""

from __future__ import annotations

import dataclasses
import datetime as dt
import os
import re
from pathlib import Path
from typing import Any

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "lab.toml"


@dataclasses.dataclass(frozen=True)
class Config:
    host: str
    console_port: int
    site_ports: dict[str, int]
    seed: str
    change_every_minutes: int
    first_change_minute: int
    run_minutes: int
    tail_minutes: int
    temporary_minutes: int
    gradual_steps: int
    control_every_minutes: int
    pages_per_kind: int
    today: dt.date
    late_render_seconds: tuple[float, float]
    large_page_elements: int
    first_batch: int
    refresh_seconds: float

    @property
    def last_step(self) -> int:
        """The final step; the clock stays here once the run and tail are over."""
        return self.run_minutes + self.tail_minutes

    def replace(self, **changes: Any) -> Config:
        return dataclasses.replace(self, **changes)

    def check(self) -> Config:
        """Raise ValueError when a value cannot work."""
        if self.change_every_minutes < 1:
            raise ValueError("change_every_minutes must be at least 1")
        if self.first_change_minute < 1:
            raise ValueError("first_change_minute must be at least 1 (step 0 is the baseline)")
        if self.run_minutes <= self.first_change_minute:
            raise ValueError("run_minutes must be longer than first_change_minute")
        if self.tail_minutes < 0 or self.temporary_minutes < 1 or self.gradual_steps < 2:
            raise ValueError("tail_minutes, temporary_minutes or gradual_steps is out of range")
        if self.pages_per_kind < 2:
            raise ValueError("pages_per_kind must be at least 2")
        low, high = self.late_render_seconds
        if not 0 <= low <= high:
            raise ValueError("late_render_seconds must be [low, high] with 0 <= low <= high")
        if self.first_batch < 1 or self.large_page_elements < 1000:
            raise ValueError("first_batch or large_page_elements is out of range")
        if len(set(self.site_ports.values()) | {self.console_port}) != len(self.site_ports) + 1:
            raise ValueError("every site and the console need their own port")
        return self


def load(path: str | Path = DEFAULT_PATH) -> Config:
    """The settings file; the ``LAB_SEED`` environment variable picks another seed for every command."""
    doc = parse_toml(Path(path).read_text(encoding="utf-8"))
    server, schedule, data, pages = doc["server"], doc["schedule"], doc["data"], doc["pages"]
    low, high = pages["late_render_seconds"]
    return Config(
        host=str(server["host"]),
        console_port=int(server["console_port"]),
        site_ports={str(k): int(v) for k, v in doc["sites"].items()},
        seed=os.environ.get("LAB_SEED") or str(schedule["seed"]),
        change_every_minutes=int(schedule["change_every_minutes"]),
        first_change_minute=int(schedule["first_change_minute"]),
        run_minutes=int(schedule["run_minutes"]),
        tail_minutes=int(schedule["tail_minutes"]),
        temporary_minutes=int(schedule["temporary_minutes"]),
        gradual_steps=int(schedule["gradual_steps"]),
        control_every_minutes=int(schedule["control_every_minutes"]),
        pages_per_kind=int(schedule["pages_per_kind"]),
        today=dt.date.fromisoformat(str(data["today"])),
        late_render_seconds=(float(low), float(high)),
        large_page_elements=int(pages["large_page_elements"]),
        first_batch=int(pages["first_batch"]),
        refresh_seconds=float(doc["console"]["refresh_seconds"]),
    ).check()


def parse_toml(text: str) -> dict[str, Any]:
    try:
        import tomllib
    except ModuleNotFoundError:
        return _parse_small_toml(text)
    try:
        return tomllib.loads(text)
    except tomllib.TOMLDecodeError as exc:
        raise ValueError(str(exc)) from exc


_KEY = re.compile(r"^([A-Za-z0-9_-]+)\s*=\s*(.+)$")
_TABLE = re.compile(r"^\[([A-Za-z0-9_.-]+)\]$")
_NUMBER = re.compile(r"^[+-]?\d+(\.\d+)?$")


def _parse_small_toml(text: str) -> dict[str, Any]:
    root: dict[str, Any] = {}
    table = root
    for number, raw in enumerate(text.splitlines(), 1):
        line = _strip_comment(raw).strip()
        if not line:
            continue
        if line.startswith("["):
            match = _TABLE.match(line)
            if not match:
                raise ValueError(f"line {number}: bad table header")
            table = root
            for part in match.group(1).split("."):
                table = table.setdefault(part, {})
            continue
        match = _KEY.match(line)
        if not match:
            raise ValueError(f"line {number}: expected key = value")
        table[match.group(1)] = _value(match.group(2).strip(), number)
    return root


def _strip_comment(line: str) -> str:
    quoted = False
    for i, ch in enumerate(line):
        if ch == '"':
            quoted = not quoted
        elif ch == "#" and not quoted:
            return line[:i]
    return line


def _value(raw: str, number: int) -> Any:
    if raw.startswith('"'):
        if len(raw) < 2 or not raw.endswith('"') or '"' in raw[1:-1]:
            raise ValueError(f"line {number}: bad string")
        return raw[1:-1]
    if raw in ("true", "false"):
        return raw == "true"
    if raw.startswith("[") and raw.endswith("]"):
        inner = raw[1:-1].strip()
        return [_value(part.strip(), number) for part in inner.split(",") if part.strip()] if inner else []
    if _NUMBER.match(raw):
        return float(raw) if "." in raw else int(raw)
    raise ValueError(f"line {number}: unsupported value {raw!r}")
