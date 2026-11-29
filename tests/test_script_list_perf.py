# coding: utf-8
"""剧本列表接口的 N+1 守卫（首屏空白修复）。

旧实现：在持有 _db_lock 的循环里对每一行再调 _script_read（各开一次连接）。
32 个项目实测首调 9.1 秒，前端首屏一直空白。
现在改为直接解析同一条 SQL 取回的 shots_json。
"""
from __future__ import annotations

from pathlib import Path

ROUTER = Path(__file__).resolve().parents[1] / "api" / "router.py"
SRC = ROUTER.read_text(encoding="utf-8")

LIST_BRANCH = SRC[SRC.index('parts == ["api", "bee", "scripts"]'):
                  SRC.index('parts == ["api", "bee", "scripts"]') + 1400]


def test_list_branch_does_not_reread_each_script() -> None:
    assert "_shots_count(" in LIST_BRANCH
    assert '_script_read(r["project_id"])' not in LIST_BRANCH, \
        "列表分支又出现了逐行 _script_read（N+1，会让首屏空白）"


def test_shots_count_handles_both_payload_shapes() -> None:
    from api.router import _shots_count

    assert _shots_count('[{"a": 1}, {"b": 2}]') == 2
    assert _shots_count('{"shots": [{"a": 1}]}') == 1
    assert _shots_count('') == 0
    assert _shots_count('not json') == 0


def test_caption_export_builder_exists() -> None:
    from api.router import _captions_text

    shots = [{"duration_sec": 5, "caption": "第一句"},
             {"start_sec": 5, "end_sec": 10, "caption": "第二句"}]
    srt = _captions_text(shots, "srt")
    assert srt.startswith("00:00:00,000 --> 00:00:05,000")
    assert "第一句" in srt and "第二句" in srt
    vtt = _captions_text(shots, "vtt")
    assert vtt.startswith("WEBVTT")


def test_caption_export_filters_by_version() -> None:
    """RV-02：A/B 两版同表时字幕只导当前版，不能在同一时间码叠两句。"""
    from api.router import _captions_text

    shots = [{"version": "A", "duration_sec": 5, "caption": "A 句"},
             {"version": "B", "duration_sec": 5, "caption": "B 句"}]
    a = _captions_text(shots, "srt", version="A")
    b = _captions_text(shots, "srt", version="B")
    assert "A 句" in a and "B 句" not in a
    assert "B 句" in b and "A 句" not in b
    # 不传 version 保持旧行为（全量）
    assert "A 句" in _captions_text(shots, "srt")
    # 没写 version 的存量镜头按 A 版处理
    legacy = [{"duration_sec": 5, "caption": "旧句"}]
    assert "旧句" in _captions_text(legacy, "srt", version="A")
    assert "旧句" not in _captions_text(legacy, "srt", version="B")


def test_caption_export_skips_hidden_shots() -> None:
    """R-05：隐藏（不入片）的镜头不能出现在字幕里，也不能占时间。"""
    from api.router import _captions_text

    shots = [{"duration_sec": 5, "caption": "第一句"},
             {"duration_sec": 9, "caption": "不该出现", "hidden": True},
             {"duration_sec": 5, "caption": "第三句"}]
    srt = _captions_text(shots, "srt")
    assert "不该出现" not in srt
    assert "第一句" in srt and "第三句" in srt
    # 隐藏镜 9 秒被跳过：第三句应从 5s 开始，而不是 14s
    assert "00:00:00,000 --> 00:00:05,000" in srt
    assert "00:00:05,000 --> 00:00:10,000" in srt
