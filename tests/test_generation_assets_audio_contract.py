# coding: utf-8
"""生成链路多资产 + 音画说明（REQ-20261129-02 切片 7）静态守卫。"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / "web" / "bee-studio.html").read_text(encoding="utf-8")
ROUTER = (ROOT / "api" / "router.py").read_text(encoding="utf-8")
PROVIDERS = ROOT / "api" / "providers"


def test_asset_payload_in_generation_requests() -> None:
    assert "function buildAssetPayload(" in HTML
    assert "scene_asset_id" in HTML
    assert "prop_ids" in HTML
    assert "extra_ids" in HTML
    assert "role_refs" in HTML
    assert "look_id: sl.look_id" in HTML
    # 首帧与画面生成都要带上资产引用
    assert HTML.count("...buildAssetPayload(project, shot)") >= 2


def test_cloud_multi_ref_passthrough() -> None:
    """AC-10：云端支持多图时透传，不支持的单图降级。"""
    from api.providers import GenRequest

    assert "image_urls" in GenRequest.__dataclass_fields__
    assert "role_refs" in ROUTER
    assert "image_urls=image_urls" in ROUTER
    vidu = (PROVIDERS / "vidu.py").read_text(encoding="utf-8")
    jimeng = (PROVIDERS / "jimeng.py").read_text(encoding="utf-8")
    assert "req.image_urls" in vidu and "reference_images" in vidu
    assert "req.image_urls" in jimeng
    # 单图 provider 必须明确只取首张，不能假装支持多图
    for name in ("wanx.py", "kling.py"):
        text = (PROVIDERS / name).read_text(encoding="utf-8")
        assert "req.image_urls" in text and "first_img" in text


def test_local_multi_ref_degradation_hint() -> None:
    assert "function localRefHint(" in HTML
    assert "本地只锁主角色 1 张参考图" in HTML


def test_audio_visual_explanation_exists() -> None:
    assert 'id="avInfoModal"' in HTML
    assert 'id="avInfoBtn"' in HTML
    assert "音画说明" in HTML
    assert "我们不做" in HTML
    assert "口型同步" in HTML
    assert "本地 Wan2.2 只吃文字 + 图片，不吃音频" in HTML


def test_duration_alignment_wording_is_honest() -> None:
    assert "时长已对齐" in HTML
    assert "口型同步已完成" not in HTML
