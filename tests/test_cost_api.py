# coding: utf-8
"""成本估算接口：本地档必须报 Wan2.2 TI2V-5B 的真实档位。

背景（2026-11-26）：本地带图出片（Wan2.2 5B，实测 305 秒）曾被报成
1.3B 纯文本的「35 秒」，严重低估。2026-11-29 起文本也改走 5B，
两档报价一致，测试锁住这个口径，防止又被改回「快路径」。
"""
from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request

import pytest

import panel as P


@pytest.fixture(scope="module")
def data_isolation(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("cost-data")
    old = (P.DATA, P.REFS, P.AUDIOS)
    P.DATA, P.REFS, P.AUDIOS = tmp, tmp / "refs", tmp / "audio"
    for d in (P.DATA, P.REFS, P.AUDIOS):
        d.mkdir(parents=True, exist_ok=True)
    try:
        yield
    finally:
        P.DATA, P.REFS, P.AUDIOS = old


@pytest.fixture(scope="module")
def base_url(data_isolation):
    server = P.ThreadingHTTPServer(("127.0.0.1", 0), P.Handler)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{port}"
    server.shutdown()


def _get(url):
    try:
        with urllib.request.urlopen(url, timeout=30) as resp:
            return resp.status, json.loads(resp.read() or b"{}")
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


def test_text_mode_reports_wan22_estimate(base_url):
    code, d = _get(base_url + "/api/cost/estimate?provider=comfyui&resolution=480p&duration=5")
    assert code == 200
    # 文本也走 Wan2.2 TI2V-5B：报价按 5 分钟档，不能再报「35 秒」
    assert d["eta_sec"] >= 300, d
    assert "Wan2.2" in d["notes"] and "5 分钟" in d["notes"], d["notes"]
    assert d["supports_image_input"] is True


def test_image_mode_reports_five_minutes(base_url):
    code, d = _get(
        base_url
        + "/api/cost/estimate?provider=comfyui&resolution=480p&duration=5&is_image=1")
    assert code == 200
    # 带图同样走 5B，实测约 305 秒；报价不能低于 300 秒，否则就是低估
    assert d["eta_sec"] >= 300, d
    assert "与片长" in d["notes"], d["notes"]
    assert "5 分钟" in d["notes"], d["notes"]


@pytest.mark.parametrize("flag", ["1", "true", "TRUE", "yes", "on"])
def test_truthy_forms_of_is_image(base_url, flag):
    code, d = _get(
        base_url
        + f"/api/cost/estimate?provider=comfyui&resolution=480p&duration=5&is_image={flag}")
    assert code == 200
    assert d["eta_sec"] >= 300, (flag, d)


def test_image_and_text_modes_share_same_wan22_estimate(base_url):
    """文本与带图都用 5B，报价应完全一致（不再有「纯文本快档」）。"""
    _, text = _get(
        base_url + "/api/cost/estimate?provider=comfyui&resolution=480p&duration=5&is_image=0")
    _, img = _get(
        base_url + "/api/cost/estimate?provider=comfyui&resolution=480p&duration=5&is_image=1")
    assert text["eta_sec"] == img["eta_sec"] == 300.0, (text["eta_sec"], img["eta_sec"])
    assert text["notes"] == img["notes"]


def test_compare_reports_same_estimate_for_both_modes(base_url):
    """四家对比同样按 5B 口径，两档不能出现「文本 35 秒 / 带图 5 分钟」的分裂。"""
    _, text = _get(base_url + "/api/cost/compare?resolution=480p&duration=5")
    _, img = _get(base_url + "/api/cost/compare?resolution=480p&duration=5&is_image=1")
    t = next(q for q in text if q["provider"] == "comfyui")
    i = next(q for q in img if q["provider"] == "comfyui")
    assert t["eta_sec"] == i["eta_sec"] == 300.0, (t, i)

