# coding: utf-8
"""多角色槽位（REQ-20261129-02 切片 3）静态守卫。

只证明入口、槽位数据与 prompt 拼接链路还在，不启浏览器。
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / "web" / "bee-studio.html").read_text(encoding="utf-8")


def test_multi_role_ui_exists() -> None:
    assert 'id="shotRoleSlots"' in HTML
    assert 'id="shotExtraRoleSel"' in HTML
    assert "function renderShotRole(" in HTML
    assert "function addShotRoleSlot(" in HTML
    assert "function removeShotRoleSlot(" in HTML


def test_lead_slot_compatibility() -> None:
    assert "function shotLeadSlot(" in HTML
    assert "function syncLeadSlot(" in HTML
    assert "function ensureRoleSlots(" in HTML
    assert "sh.role_id ? [{ role_id: sh.role_id, role_type: 'lead' }] : []" in HTML


def test_role_slots_persisted() -> None:
    assert "role_slots: Array.isArray(s.roleSlots) ? s.roleSlots : []" in HTML
    assert "x.role_type === 'lead'" in HTML


def test_role_slots_injected_into_prompt() -> None:
    assert "同框角色：" in HTML
    assert "shot.roleSlots" in HTML
