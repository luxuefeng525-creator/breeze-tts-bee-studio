# coding: utf-8
"""角色造型版本（REQ-20261129-02 切片 8）静态守卫。"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / "web" / "bee-studio.html").read_text(encoding="utf-8")
PANEL = (ROOT / "panel.py").read_text(encoding="utf-8")
ROUTER = (ROOT / "api" / "router.py").read_text(encoding="utf-8")


def test_look_ui_exists() -> None:
    assert 'id="lookModal"' in HTML
    assert 'id="shotLookSel"' in HTML
    assert "function openLookModal(" in HTML
    assert "function renderLookList(" in HTML
    assert "function deleteLook(" in HTML


def test_look_persisted_and_uploaded() -> None:
    assert 'if "looks" in d:' in PANEL
    assert 'r["looks"] = looks' in PANEL
    assert 'fields.get("look_id")' in PANEL
    assert 'REFS / "characters" / rid / "looks" / look_id' in PANEL


def test_look_used_by_generation() -> None:
    assert "def _apply_role_look(" in ROUTER
    assert "role_refs" in HTML
    assert "look_id:" in HTML
    assert "造型：" in HTML
