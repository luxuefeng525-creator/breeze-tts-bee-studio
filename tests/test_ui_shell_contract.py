# coding: utf-8
"""场次树/资产库/场记板 UI（REQ-20261129-02 切片 6）静态守卫。"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / "web" / "bee-studio.html").read_text(encoding="utf-8")


def test_seven_step_pipeline_exists() -> None:
    assert 'id="stepScenes"' in HTML
    assert "data-step=\"scenes\"" in HTML
    assert HTML.count("data-step=") >= 7
    assert "七步固定顺序" in HTML


def test_scene_board_exists() -> None:
    assert 'data-view="scenes"' in HTML
    assert 'id="sceneBoard"' in HTML
    assert "function renderSceneBoard(" in HTML
    assert "state.centerView = (view === 'sheet' || view === 'scenes')" in HTML


def test_slate_summary_exists() -> None:
    assert 'id="slateScene"' in HTML
    assert 'id="slateMeta"' in HTML
    assert "function renderSlate(" in HTML
    assert "renderSlate(shot)" in HTML


def test_import_multi_scene_mapping() -> None:
    """AC-01：BreezeTTS 的 line.scene 可能是场景名字符串，必须按名字映射到场次。"""
    assert "sceneIndexByName" in HTML
    assert "s.name || s.title" in HTML
    assert "sceneList[safeIdx].id" in HTML
    # 导入后的项目卡片读 name；只写 title 会显示 undefined
    assert "name: importName" in HTML
