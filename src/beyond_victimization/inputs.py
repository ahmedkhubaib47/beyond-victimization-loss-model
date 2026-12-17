"""Loader/validator for provenance-tracked public aggregate inputs."""

from __future__ import annotations

import json
from pathlib import Path

REQUIRED_FIELDS = (
    "id",
    "value",
    "unit",
    "definition",
    "population",
    "source",
    "url",
    "access_date",
    "notes",
)


class InputDataError(ValueError):
    pass


def default_inputs_path() -> Path:
    return Path(__file__).resolve().parents[2] / "data" / "beyond_inputs.json"


def load_inputs(path: str | Path | None = None) -> list[dict]:
    """Load and validate cited figures; every row must carry provenance."""
    location = Path(path) if path is not None else default_inputs_path()
    payload = json.loads(location.read_text(encoding="utf-8"))
    figures = payload.get("figures")
    if not isinstance(figures, list) or not figures:
        raise InputDataError("inputs file must contain a non-empty 'figures' list")
    seen: set[str] = set()
    for row in figures:
        for field_name in REQUIRED_FIELDS:
            if field_name not in row:
                raise InputDataError(f"figure missing {field_name!r}: {row.get('id')}")
        if row["id"] in seen:
            raise InputDataError(f"duplicate figure id: {row['id']}")
        seen.add(row["id"])
        if not str(row["url"]).startswith("https://"):
            raise InputDataError(f"figure {row['id']} url must be https")
        if row["unit"] == "share" and row["value"] is not None:
            if not 0.0 <= float(row["value"]) <= 1.0:
                raise InputDataError(f"share figure {row['id']} outside [0, 1]")
    return figures


def get_figure(figures: list[dict], figure_id: str) -> dict:
    for row in figures:
        if row["id"] == figure_id:
            return row
    raise InputDataError(f"unknown figure id: {figure_id}")
