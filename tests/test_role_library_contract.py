# coding: utf-8
"""角色库 P2（REQ-20261129-01）：搜索 / 批量删除 / 新建角色静态守卫。

只证明入口、渲染函数与接口调用还在，不启浏览器。
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / "web" / "bee-studio.html").read_text(encoding="utf-8")


def test_role_search_ui_exists() -> None:
    assert 'id="roleSearch"' in HTML
    assert "function renderRoles(" in HTML
    assert "function _roleMatches(" in HTML
    assert "function _roleVoiceName(" in HTML


def test_role_create_ui_exists() -> None:
    assert 'id="roleAddBtn"' in HTML
    assert 'id="roleModalTitle"' in HTML
    assert 'id="roleCreateFields"' in HTML
    assert "function openRoleCreate(" in HTML
    assert "function saveRoleModal(" in HTML
    assert "apiBT('/api/roles'" in HTML
    assert "archetype: $('#roleArchInput')?.value || 'custom'" in HTML


def test_role_batch_delete_ui_exists() -> None:
    assert 'id="roleBatchToggle"' in HTML
    assert 'id="roleBatchDelete"' in HTML
    assert 'id="roleBatchSelectAll"' in HTML
    assert "function deleteSelectedRoles(" in HTML
    assert "已选 ${_roleSelected.size} 个" in HTML
    # 批量删除也要解绑本片镜头，避免留下失效角色
    assert "removed.has(s.roleId)" in HTML
