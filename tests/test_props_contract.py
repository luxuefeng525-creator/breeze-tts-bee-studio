# coding: utf-8
"""道具与连续性（REQ-20261129-02 切片 5）静态守卫。

只证明入口、镜头引用、prompt 注入与连续性列还在，不启浏览器。
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / "web" / "bee-studio.html").read_text(encoding="utf-8")
ROUTER = (ROOT / "api" / "router.py").read_text(encoding="utf-8")


def test_prop_ui_exists() -> None:
    assert 'id="propList"' in HTML
    assert 'id="addPropBtn"' in HTML
    assert 'id="shotPropSlots"' in HTML
    assert 'id="shotPropSel"' in HTML
    assert "function renderProps(" in HTML
    assert "function addShotProp(" in HTML


def test_prop_ids_persisted() -> None:
    assert "prop_ids: Array.isArray(s.propIds) ? s.propIds : []" in HTML
    assert "propIds: Array.isArray(sh.prop_ids) ? sh.prop_ids : []" in HTML


def test_prop_injected_into_prompt() -> None:
    assert "道具：" in HTML
    assert "shot.propIds" in HTML


def test_continuity_column_and_hint_exist() -> None:
    assert "function continuityWarnings(" in HTML
    assert 'id="continuityBody"' in HTML
    assert "<th>连续性</th>" in HTML
    assert "ss-warn" in HTML


def test_continuity_checks_look_mismatch() -> None:
    """AC-06：同一角色跨镜造型不同必须提示。"""
    assert "同场造型不一致" in HTML
    assert "look_id) || ''" in HTML


def test_delete_prop_clears_shot_refs() -> None:
    assert 'for key in ("extra_ids", "prop_ids")' in ROUTER
