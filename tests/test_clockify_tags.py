"""Tests for clockify_tags mapping loader (no network)."""

from __future__ import annotations

import pytest

import clockify_tags as ct

DEFAULT_MAPPING = {
    "Daily": "Meeting",
    "Planning": "Meeting",
    "Sync with team": "Meeting",
    "Team data sync": "Meeting",
    "PO refinement": "Meeting",
    "Fixing bugs": "Bug fixes",
    "Analyze requirements": "Development",
    "Doing tasks": "Development",
    "Code review": "Code review",
    "Documentation": "Documenting",
    "Day off": "On-Leave",
    "Annual leave": "On-Leave",
    "Public holiday": "Public Holiday",
}


def test_description_to_tag_name_uses_default_when_env_empty(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CLOCKIFY_TAG_MAP", "")
    assert ct.description_to_tag_name() == DEFAULT_MAPPING


def test_required_tag_names_from_default(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CLOCKIFY_TAG_MAP", "")
    assert ct.required_tag_names() == [
        "Bug fixes",
        "Code review",
        "Development",
        "Documenting",
        "Meeting",
        "On-Leave",
        "Public Holiday",
    ]


def test_clockify_tag_map_env_json(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(
        "CLOCKIFY_TAG_MAP",
        '{"Custom": ["Alpha", "Beta"], "Other": ["Gamma"]}',
    )
    assert ct.description_to_tag_name() == {
        "Alpha": "Custom",
        "Beta": "Custom",
        "Gamma": "Other",
    }


def test_duplicate_descriptions_in_same_list_keep_one(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(
        "CLOCKIFY_TAG_MAP",
        '{"Meeting": ["Planning", "Planning", "Sync with team"]}',
    )
    assert ct.description_to_tag_name() == {
        "Planning": "Meeting",
        "Sync with team": "Meeting",
    }


def test_duplicate_descriptions_across_tags_fail(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(
        "CLOCKIFY_TAG_MAP",
        '{"Meeting": ["Planning"], "Development": ["Planning"]}',
    )
    with pytest.raises(SystemExit, match="maps 'Planning' to both 'Meeting' and 'Development'"):
        ct.description_to_tag_name()


def test_invalid_json_fails(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CLOCKIFY_TAG_MAP", "{not json")
    with pytest.raises(SystemExit, match="Invalid JSON in CLOCKIFY_TAG_MAP"):
        ct.description_to_tag_name()


def test_non_object_json_fails(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CLOCKIFY_TAG_MAP", '["Meeting"]')
    with pytest.raises(SystemExit, match="must be a JSON object"):
        ct.description_to_tag_name()


def test_non_list_value_fails(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CLOCKIFY_TAG_MAP", '{"Meeting": "Planning"}')
    with pytest.raises(SystemExit, match="must be a list of descriptions"):
        ct.description_to_tag_name()
