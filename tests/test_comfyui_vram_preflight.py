# coding: utf-8
"""显存预检的守卫（REQ-20261128-05）。

只证明「什么时候请语音让卡、什么时候清缓存」，不连真实 8188 / 7860：
- 重型出片（5B/SVD）低于快档目标 → 必须让卡；
- 纯文本出片无论高低都要先清 ComfyUI 缓存，但空闲够用时不让卡；
- 让卡后仍低于硬门槛 → 抛出可读错误，不提交任务。

真实阈值来自 api/providers/comfyui.py 的实测口径注释，这里不重复定义数值来源。
"""
from __future__ import annotations

import pytest

from api.providers import ProviderError
from api.providers import comfyui as C
from api.providers.comfyui import ComfyUIProvider


class FakeResp:
    status_code = 200

    def json(self):
        return {}


def _patch_online(monkeypatch):
    monkeypatch.setattr(C.requests, "get", lambda *a, **kw: FakeResp())


def _setup(monkeypatch, free_values):
    """按顺序返回整卡空闲值；同时记录清缓存与让卡调用。"""
    calls = {"flush": 0, "unload": []}
    seq = list(free_values)

    def fake_free():
        return seq.pop(0) if len(seq) > 1 else seq[0]

    monkeypatch.setattr(C, "_gpu_free_mb", fake_free)
    monkeypatch.setattr(C, "_free_tts_vram", lambda mb: calls["unload"].append(mb) or "已让卡")
    p = ComfyUIProvider(base_url="http://127.0.0.1:8188")
    monkeypatch.setattr(p, "_flush_comfy_cache",
                        lambda: calls.__setitem__("flush", calls["flush"] + 1))
    _patch_online(monkeypatch)
    return p, calls


def test_heavy_below_target_asks_tts_to_free(monkeypatch):
    p, calls = _setup(monkeypatch, [C._TARGET_FREE_VRAM_MB_I2V - 2000, C._TARGET_FREE_VRAM_MB_I2V + 100])
    p._preflight_vram(heavy=True)
    assert calls["unload"] == [C._TARGET_FREE_VRAM_MB_I2V]
    assert calls["flush"] == 1


def test_heavy_above_target_does_not_ask(monkeypatch):
    p, calls = _setup(monkeypatch, [C._TARGET_FREE_VRAM_MB_I2V + 300])
    p._preflight_vram(heavy=True)
    assert calls["unload"] == []
    assert calls["flush"] == 1


def test_light_always_flushes_but_does_not_ask_when_enough(monkeypatch):
    p, calls = _setup(monkeypatch, [C._TARGET_FREE_VRAM_MB_T2V + 400])
    p._preflight_vram(heavy=False)
    assert calls["flush"] == 1, "纯文本出片也必须清上一单缓存"
    assert calls["unload"] == []


def test_light_below_target_asks_tts(monkeypatch):
    p, calls = _setup(monkeypatch, [1000, 1000])
    p._preflight_vram(heavy=False)
    assert calls["unload"] == [C._TARGET_FREE_VRAM_MB_T2V]


def test_still_below_hard_floor_raises(monkeypatch):
    p, _ = _setup(monkeypatch, [500, 500])
    with pytest.raises(ProviderError) as ei:
        p._preflight_vram(heavy=True)
    assert "显存不足" in str(ei.value)
    assert str(C._MIN_FREE_VRAM_MB_I2V) in str(ei.value)


def test_unknown_free_vram_does_not_block(monkeypatch):
    """nvidia-smi 不可用（返回 None）时按原逻辑继续，不拦出片。"""
    p, calls = _setup(monkeypatch, [None])
    p._preflight_vram(heavy=True)
    assert calls["flush"] == 1
    assert calls["unload"] == []
