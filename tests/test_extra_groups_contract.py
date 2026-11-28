# coding: utf-8
"""群演组（REQ-20261129-02 切片 4）静态守卫。

只证明入口、镜头引用、删除清理与 prompt 注入链路还在，不启浏览器。
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / "web" / "bee-studio.html").read_text(encoding="utf-8")
ROUTER = (ROOT / "api" / "router.py").read_text(encoding="utf-8")


def test_extra_group_ui_exists() -> None:
    assert 'id="extraGroupList"' in HTML
    assert 'id="addExtraGroupBtn"' in HTML
    assert 'id="shotExtraSlots"' in HTML
    assert 'id="shotExtraAssetSel"' in HTML
    assert "function renderExtraGroups(" in HTML
    assert "function addShotExtra(" in HTML
    assert "function removeShotExtra(" in HTML


def test_extra_ids_persisted() -> None:
    assert "extra_ids: Array.isArray(s.extraIds) ? s.extraIds : []" in HTML
    assert "extraIds: Array.isArray(sh.extra_ids) ? sh.extra_ids : []" in HTML


def test_extra_group_injected_into_prompt() -> None:
    assert "群演：" in HTML
    assert "shot.extraIds" in HTML


def test_delete_asset_clears_shot_refs() -> None:
    assert 'for key in ("extra_ids", "prop_ids")' in ROUTER
    assert "def _script_replace_shots(" in ROUTER
    assert '"unbound_shots"' in ROUTER
