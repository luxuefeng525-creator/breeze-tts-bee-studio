---
req_id: REQ-20261128-05
stage: test
status: active
owner: 峰哥
updated: 2026-11-28
---

# 测试记录

> 本文件只记录执行结果，不记录开发自述。

## 1. 环境

- 代码版本：工作区 `f:\TTS2\breeze-tts`（main，基线 `ff9f3d7`），改动 `api/providers/comfyui.py` + 新增 `tests/test_comfyui_vram_preflight.py`
- 场景：本机 8GB RTX 5060；7860 语音、8188 ComfyUI 在线；单测不连真实服务（requests 与 nvidia-smi 均打桩）
- 入口与参数：`pytest tests/test_comfyui_vram_preflight.py -q`；现场验证用 `.venv\Scripts\python.exe -` 跑脚本
- 数据准备：无 DB 写入；现场验证产生 1 次真实合成（38400 字节）与 1 次卸卡，语音处于 paused（下次合成自动重载）

## 2. 验收点结果

| 验收点 | 场景 | 步骤 | 预期 | 实际 | 结论 | 证据 |
|---|---|---|---|---|---|---|
| AC-01 | 重型出片低于/高于快档目标 | 1. 打桩空闲 3200 → 断言让卡；2. 打桩 5500 → 断言不让卡；3. 现场把语音装回显存后调 `_preflight_vram(heavy=True)` | 3200 时调 `_free_tts_vram(5200)`；5500 时不调；现场空闲回到 ≥5200 | 单测两条均绿；现场 1134MB → 5202MB，语音转 paused | PASS | harness/requirements/REQ-20261128-05/logs/live-preflight.txt |
| AC-02 | 纯文本出片 | 1. 打桩 3000（>2600）断言只清缓存不让卡；2. 打桩 1000 断言让卡 | 缓存必清；3000 不让卡；1000 让卡 | 两条用例全绿 | PASS | harness/requirements/REQ-20261128-05/logs/pytest-preflight.txt |
| AC-03 | 低于硬门槛 / nvidia-smi 不可用 | 1. 打桩 500 连续两次 → 断言抛错含「显存不足」与 2500；2. 打桩 None → 不拦 | 抛 `ProviderError`；None 时正常继续 | 两条用例全绿 | PASS | harness/requirements/REQ-20261128-05/logs/pytest-preflight.txt |

### 2.1 覆盖值结论（引擎 = T2V / SVD / 5B）

| 维度/取值 | 结论 | 说明 | 证据 |
|---|---|---|---|
| 引擎/T2V | PASS | 必清缓存；空闲 3000 不让卡、1000 让卡，两条用例绿 | harness/requirements/REQ-20261128-05/logs/pytest-preflight.txt |
| 引擎/SVD | PASS | 与 5B 同走 heavy 分支，目标 5200 | harness/requirements/REQ-20261128-05/logs/live-preflight.txt |
| 引擎/5B | PASS | 现场 1134MB 到 5202MB，越过快档目标 | harness/requirements/REQ-20261128-05/logs/live-preflight.txt |

## 3. 边界与异常

| 类型 | 场景 | 结果 | 证据 |
|---|---|---|---|
| 空 | `_gpu_free_mb()` 返回 None（nvidia-smi 不可用） | 不拦出片，仍清缓存 | `tests/test_comfyui_vram_preflight.py::test_unknown_free_vram_does_not_block` |
| 超时 | `/free` 无响应 | 既有 `_flush_comfy_cache` 吞 `RequestException`，不阻断出片 | `api/providers/comfyui.py` `_flush_comfy_cache` |
| 极端值 | 空闲 500MB 低于硬门槛 2500 | 抛 `ProviderError`，文案含当前值与所需值 | `tests/test_comfyui_vram_preflight.py::test_still_below_hard_floor_raises` |
| 重复 | 连续两次预检 | 幂等：缓存已空、语音已 paused 时只多一次 POST，不报错 | 现场脚本第 5 步后再次调用无异常 |

## 4. 回归

| 受影响功能 | 验证方式 | 结果 |
|---|---|---|
| 出片提供方既有行为 | `pytest tests/test_comfyui_provider.py tests/test_cost_api.py tests/test_export_audio.py tests/test_ui_contract.py -q` | 38 passed（6.18s） |
| 新增守卫 | `pytest tests/test_comfyui_vram_preflight.py -q` | 6 passed（0.24s） |
| 硬门槛常量 | 既有 `test_vram_thresholds_stay_in_tested_range` 未改动，仍绿 | 包含在上述 38 条内 |

## 5. 未验证项

| 项 | 未验证原因 | 影响 | 补验条件 |
|---|---|---|---|
| 真实 5B 出片端到端耗时 | 需要 5 分钟真实出片，本轮只验证「预检把空闲拉到 5202MB」 | 未直接证明 2.03 秒/步，但目标值取自历史实测 | 下次真实出片时记录每步耗时 |
| SVD 快档目标 5200 是否最优 | 无 SVD 分步实测 | 可能偏保守（多等几秒让卡） | 补测 SVD 在不同空闲下的每步耗时 |

## 6. 结论

- 验收点通过率：3/3
- 现场关键数字：语音装载后空闲 1134MB → 预检后 5202MB
- 是否可进入审查：是
