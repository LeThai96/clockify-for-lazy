"""Shared Clockify tag mapping and lookup helpers."""

from __future__ import annotations

import json
import os
from typing import Any

from dotenv import load_dotenv

DEFAULT_TAG_MAP = {
    "Meeting": ["Daily", "Planning", "Sync with team", "Team data sync", "PO refinement"],
    "Bug fixes": ["Fixing bugs"],
    "Development": ["Analyze requirements", "Doing tasks"],
    "Code review": ["Code review"],
    "Documenting": ["Documentation"],
    "On-Leave": ["Day off", "Annual leave"],
    "Public Holiday": ["Public holiday"],
}


def _parse_grouped_tag_map(raw: str, source: str) -> dict[str, list[str]]:
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError as e:
        raise SystemExit(f"Invalid JSON in {source}: {e}") from e

    if not isinstance(parsed, dict):
        raise SystemExit(f"{source} must be a JSON object of tag name to descriptions")

    grouped: dict[str, list[str]] = {}
    for tag_name, descriptions in parsed.items():
        if not isinstance(tag_name, str) or not tag_name.strip():
            raise SystemExit(f"{source} has an invalid tag name: {tag_name!r}")
        if not isinstance(descriptions, list):
            raise SystemExit(f"{source} value for {tag_name!r} must be a list of descriptions")
        cleaned: list[str] = []
        seen: set[str] = set()
        for description in descriptions:
            if not isinstance(description, str) or not description.strip():
                raise SystemExit(
                    f"{source} has an invalid description under {tag_name!r}: {description!r}"
                )
            item = description.strip()
            if item in seen:
                continue
            seen.add(item)
            cleaned.append(item)
        grouped[tag_name.strip()] = cleaned
    return grouped


def _invert_tag_map(grouped: dict[str, list[str]], source: str) -> dict[str, str]:
    inverted: dict[str, str] = {}
    for tag_name, descriptions in grouped.items():
        for description in descriptions:
            existing = inverted.get(description)
            if existing is not None and existing != tag_name:
                raise SystemExit(
                    f"{source} maps {description!r} to both {existing!r} and {tag_name!r}"
                )
            inverted[description] = tag_name
    return inverted


def description_to_tag_name() -> dict[str, str]:
    load_dotenv(override=False)
    raw = os.environ.get("CLOCKIFY_TAG_MAP", "").strip()
    if not raw:
        return _invert_tag_map(DEFAULT_TAG_MAP, "CLOCKIFY_TAG_MAP")
    return _invert_tag_map(_parse_grouped_tag_map(raw, "CLOCKIFY_TAG_MAP"), "CLOCKIFY_TAG_MAP")


def tags_by_name(tags: list[dict[str, Any]]) -> dict[str, str]:
    out: dict[str, str] = {}
    for tag in tags:
        name = tag.get("name")
        tag_id = tag.get("id")
        if isinstance(name, str) and isinstance(tag_id, str):
            out[name] = tag_id
    return out


def resolve_tag_id(tag_name_to_id: dict[str, str], mapped_tag_name: str) -> str | None:
    exact = tag_name_to_id.get(mapped_tag_name)
    if exact is not None:
        return exact
    target = mapped_tag_name.casefold()
    for name, tag_id in tag_name_to_id.items():
        if name.casefold() == target:
            return tag_id
    return None


def required_tag_names() -> list[str]:
    return sorted(set(description_to_tag_name().values()))


def find_missing_tag_names(tag_name_to_id: dict[str, str]) -> list[str]:
    return [tag_name for tag_name in required_tag_names() if resolve_tag_id(tag_name_to_id, tag_name) is None]
