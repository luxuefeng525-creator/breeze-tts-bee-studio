# coding: utf-8
"""场景资产（REQ-20261129-02 切片 2）静态守卫。

只证明入口、接口、参考图上传与 prompt 注入链路还在，不启浏览器。
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / "web" / "bee-studio.html").read_text(encoding="utf-8")
ROUTER = (ROOT / "api" / "router.py").read_text(encoding="utf-8")
PANEL = (ROOT / "panel.py").read_text(encoding="utf-8")


def test_scene_asset_ui_entry_exists() -> None:
    assert 'id="sceneAssetList"' in HTML
    assert 'id="addSceneAssetBtn"' in HTML
    assert 'id="sceneAssetModal"' in HTML
    assert "function renderSceneAssets(" in HTML
    assert "function openSceneAssetModal(" in HTML
    assert "function bindSceneAsset(" in HTML


def test_scene_asset_api_exists() -> None:
    assert "CREATE TABLE IF NOT EXISTS scenes" in ROUTER
    assert 'parts[0:3] == ["api", "bee", "assets"]' in ROUTER
    assert "def _assets_upsert(" in ROUTER
    assert "def _assets_delete(" in ROUTER


def test_scene_asset_upload_branch_exists() -> None:
    assert 'fields.get("asset_id")' in PANEL
    assert 'REFS / "scenes" / aid' in PANEL


def test_scene_lock_injected_into_prompt() -> None:
    assert "scene.assetId" in HTML
    assert "sceneLock" in HTML
    assert "parts.push(sceneLock)" in HTML


def test_shot_scene_id_is_persisted() -> None:
    assert "scene_id: s.sceneId || null" in HTML
    assert "sceneId: sh.scene_id || null" in HTML


def test_delete_warns_affected_shot_count() -> None:
    """AC-02：删除场景资产必须提示影响镜头数，而不是只说「会解绑」。"""
    assert "个镜头将解除场景绑定" in HTML
    assert "affected_scene_ids" in ROUTER


def test_non_numeric_scene_no_falls_back() -> None:
    """场次号是脏数据时回落序号，不能整批 500。"""
    from api.router import _norm_scenes

    out = _norm_scenes([{"no": "第三场", "summary": "x"}, {"no": 2}])
    assert [s["no"] for s in out] == [1, 2]
