"""Keep tests independent of a developer's local .env."""

from __future__ import annotations

import pytest


@pytest.fixture(autouse=True)
def isolate_clockify_tag_map(monkeypatch: pytest.MonkeyPatch) -> None:
    # Empty string selects the built-in default map (load_dotenv will not override).
    monkeypatch.setenv("CLOCKIFY_TAG_MAP", "")
