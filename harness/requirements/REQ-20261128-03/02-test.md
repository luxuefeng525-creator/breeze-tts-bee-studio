---
req_id: REQ-20261128-03
stage: test
status: active
owner: trae（breeze-tts 主工作区）
updated: 2026-11-28
---

# 测试记录

> 本文件只记录执行结果，不记录开发自述。

## 1. 环境

- 代码版本：工作区 `f:\TTS2\breeze-tts`（main，基线 `143a250`），未提交改动：新增 `api/textclip.py`，改 `api/router.py`、`api/video_upscale.py`、`api/cost_calc.py`、`api/comfy_templates.py`、`tests/test_llm_error_clip.py`
- 场景：localhost；不启推理引擎、不连真实 LLM / ComfyUI / 外网；长异常用构造对象
- 入口与参数：`pytest tests/test_llm_error_clip.py -q`；静态扫描用 `Select-String` 正则扫四文件
- 运行方式：`f:\TTS2\breeze-tts\.venv\Scripts\python.exe -m pytest ...`（系统 Python 3.14 无 pytest）
- 数据准备：无 DB 写入、无网络请求、无临时文件残留；`tmp_path` 隔离

## 2. 验收点结果

| 验收点 | 场景 | 步骤 | 预期 | 实际 | 结论 | 证据 |
|---|---|---|---|---|---|---|
| AC-01 | R-01/R-02/R-03 静态扫描 + 目标测试 | 1. 扫 `api/router.py`、`api/video_upscale.py`、`api/cost_calc.py`、`api/comfy_templates.py` 的 `str(e/exc/err/error)[:N]`；2. 跑 `pytest tests/test_llm_error_clip.py -q` | 四文件命中数均为 0；测试全绿 | 扫描 0/0/0/0；`8 passed`（退出码 0） | PASS | harness/requirements/REQ-20261128-03/logs/ac-01.txt |
| AC-02 | 三处入口硬切清零 | 看源码：`api/video_upscale.py` 失败分支、`api/cost_calc.py` notes、`api/comfy_templates.py` `_fetch` | `str(e)[:400]` / `[:80]` / `[:120]` 均不存在，改为 `clip_reason(e, 400/80/120)` | 三处均已替换（见 `git diff`），扫描 0 命中 | PASS | harness/requirements/REQ-20261128-03/logs/scan-headslice.txt |
| AC-03 | R-04 router 既有行为不变 | 1. `tests/test_llm_error_clip.py` 8 用例（含 script-gen 降级路径）；2. `test_router_alias_points_to_shared_helper` 断言 `router._clip_reason is clip_reason` 且 limit=400 仍保留尾部 | 8 用例全绿；别名指向公共实现；`router._clip_reason` 可导入 | `8 passed`；别名一致；400 上限下尾部标记完整、长度 ≤ 401 | PASS | harness/requirements/REQ-20261128-03/logs/pytest-clip.txt |

## 3. 边界与异常

| 类型 | 场景 | 结果 | 证据 |
|---|---|---|---|
| 空数据 | `clip_reason(None)` / `clip_reason("")` | 均返回「未知原因」，不出现 `None` | `tests/test_llm_error_clip.py::test_short_empty_none_states` |
| 重复操作 | 异常对象 `__str__` 自身再抛错 | 回落「未知原因」，不二次抛错 | `tests/test_llm_error_clip.py::test_bad_str_object_falls_back_to_placeholder` |
| 超长无分隔符 | 尾部窗口内找不到空格/中文标点 | `…` + 完整尾部窗口，长度 ≤ 201 | `tests/test_llm_error_clip.py::test_long_text_keeps_tail_marker` |
| 分隔符断词 | 长文本在空格处断开 | 断点在第一个分隔符后，不出现半词 | `tests/test_llm_error_clip.py::test_cut_happens_at_separator_without_half_word` |
| 中文标点 / emoji | 混入 `，`、emoji 与尾部标记 | 按字符限长，末尾标记完整保留 | `tests/test_llm_error_clip.py::test_chinese_punctuation_and_emoji_boundary` |
| 依赖失败 | script-gen 降级：`call_chat` 抛长异常 | `mock_reason` 保留尾部标记、长度 ≤ 201 | `tests/test_llm_error_clip.py::test_script_gen_degradation_preserves_tail` |
| 第三方响应预览 | `api/video_upscale.py:184` `resp.text[:200]`、`:203` `exception_message[:200]` | 明确不动（HTTP/ComfyUI 响应体截断，非异常对象），保持原样 | `harness/requirements/REQ-20261128-03/00-requirement.md` §4 排除项 |

## 4. 回归

| 受影响功能 | 验证方式 | 结果 |
|---|---|---|
| 直接受影响域 | `pytest tests/test_llm_error_clip.py tests/test_cost_api.py tests/test_comfyui_provider.py tests/test_router_provider_guard.py tests/test_script_api.py tests/test_custom_llm_model.py tests/test_bee_studio_notice.py -q` | PASS 86 passed（89.04s） |
| 全工程回归（本次取证） | `pytest -q`（7860 就绪） | 652 passed / 1 failed / 19 skipped（372.27s）；失败项 `test_panel.py::test_design_voice_with_stale_ref_text_synthesizes` 为 `RemoteDisconnected`，单独复跑 `1 passed in 2.71s`，判定真实服务 flaky；证据 `logs/pytest-full.txt`、`logs/pytest-flaky-isolated2.txt` |
| 全工程回归（前一轮） | `pytest -q`（7860 就绪） | 651 passed / 1 failed / 14 skipped（416.11s）；失败项 `test_panel.py::test_clone_voice_cfg_is_clamped` 同属 `RemoteDisconnected`，单独复跑 `1 passed in 71.03s`；证据 `logs/pytest-full2.txt`、`logs/pytest-flaky-isolated.txt` |
| 并发干扰复现说明 | 首次该组回归在「全量 pytest 同时运行」时出现 `test_synth_job_lifecycle_and_concat` 假失败（`done==0`）：全量内桩服务占用 7860，使 `_upstream_online` 误判在线；全量停止后同一组回归 86 passed | PASS（假失败，非本次改动引入） |

## 5. 未验证项

| 项 | 未验证原因 | 影响 | 补验条件 |
|---|---|---|---|
| `test_panel.py` 真实服务用例的稳定性 | 该组用例依赖本机 7860 克隆合成（8 GB 卡换模型 60~75 秒），全量并发时偶发 `RemoteDisconnected`；本轮只改后端文案，不涉及该链路 | 全量套件红/绿不稳定，容易掩盖真回归 | 单独打 marker 隔离后，作为独立 GPU 验收任务跑 |
| 真实上游超时/拒连时的界面展示 | 只改后端字符串；前端展示沿用 REQ-20261127-03 的验收 | 未做真实网络失败端到端复现 | 引擎在线时做一次真实降级 |

## 6. 结论

- 验收点通过率：3/3
- 全量回归：652 passed / 1 failed（真实服务 flaky，单独复跑 2.71s PASS）/ 19 skipped
- 是否可进入审查：是

## 7. 现场附带发现（非本单范围，已记录）

| 现象 | 证据 | 判定 |
|---|---|---|
| 长跑 7861（18:44 启动）`/api/providers`、`/api/cost/compare` 返回 404 | `curl` 404；同代码另起 7863 临时面板两端口均 200 | 长跑进程模块陈旧，重启面板即恢复；已纳入重启收口步骤 |
| 7860 适配器 20:14~22:52 反复「silent → 重启」 | `F:/TTS2/ops/logs/guard.log` | 冷启动被守护按 3 次探测判死，属既有守护口径问题，另开单 |
