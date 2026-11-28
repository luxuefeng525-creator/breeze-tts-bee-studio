---
req_id: REQ-20261128-06
stage: test
status: active
owner: 峰哥
updated: 2026-11-29
---

# 测试记录

> 本文件只记录执行结果，不记录开发自述。

## 1. 环境

- 代码版本：工作区 `f:\TTS2\breeze-tts`（main，基线 `b091e9c`），改动 `pytest.ini`（新增）、`test_panel.py`、4 个集成测试文件、`tests/test_script_api.py`
- 场景：本机；7860 在跑，但默认套件不应依赖它
- 入口与参数：`pytest -q`（默认）、`pytest -m real_tts`（GPU 套件）、`--collect-only` 计数
- 数据准备：无 DB 写入；不产生音频文件

## 2. 验收点结果

| 验收点 | 场景 | 步骤 | 预期 | 实际 | 结论 | 证据 |
|---|---|---|---|---|---|---|
| AC-01 | 默认套件 | `pytest -q` | 排除 real_tts 且退出码 0 | 640 passed / 32 deselected / 61s，退出码 0 | PASS | harness/requirements/REQ-20261128-06/logs/pytest-default.txt |
| AC-02 | GPU 套件收集 | `pytest -m real_tts --collect-only -q` | 恰好 32 条 | 32/672 collected（632 deselected） | PASS | harness/requirements/REQ-20261128-06/logs/collect-real-tts.txt |
| AC-03 | 标记注册 | 检查默认运行输出 | 无 PytestUnknownMarkWarning | 0 处 | PASS | harness/requirements/REQ-20261128-06/logs/pytest-default.txt |

## 3. 边界与异常

| 类型 | 场景 | 结果 | 证据 |
|---|---|---|---|
| 空 | 默认运行不带 `-m` | ini 的 `addopts = -m "not real_tts"` 生效，32 条被排除 | harness/requirements/REQ-20261128-06/logs/collect-default.txt |
| 重复 | ini `addopts` 与命令行 `-m real_tts` 同时存在 | 命令行覆盖，收集到 32 条 | harness/requirements/REQ-20261128-06/logs/collect-real-tts.txt |
| 极端值 | 只跑 `tests/` 某个文件 | 同样受 addopts 影响，需要时加 `-m real_tts` | `pytest.ini` |
| 超时 | 7860 离线 | 默认套件不再触达合成链路，应仍全绿 | 由 AC-01 的 640 passed 覆盖（本机 7860 在线，未做离线复现） |

## 4. 回归

| 受影响功能 | 验证方式 | 结果 |
|---|---|---|
| 默认套件规模 | `pytest -q --collect-only` | 640 收集 / 32 排除（原 672） |
| 真实合成覆盖 | `pytest -m real_tts --collect-only -q` | 32 条仍在，未被删除 |
| 测试代码语法 | 收集阶段解析全部文件 | 无 ImportError / SyntaxError |

## 5. 未验证项

| 项 | 未验证原因 | 影响 | 补验条件 |
|---|---|---|---|
| `pytest -m real_tts` 全量执行 | 32 条真实合成需连续跑 15~30 分钟且仍可能偶发 `RemoteDisconnected` | 未证明 GPU 套件整体绿（已单独跑 `tests/test_pipeline_api.py` 3 条验证） | 机器空闲时单独跑一次，失败项逐条复跑 |
| 7860 离线时默认套件 | 本机 7860 在线 | 未直接证明离线可绿 | 停 7860 后跑一次默认套件 |

## 6. 结论

- 验收点通过率：3/3
- 默认套件：640 passed / 32 deselected，61 秒（改动前 312~372 秒且每轮随机挂 1 条）
- 是否可进入审查：是

## 7. 过程中发现并修正的偏差

| 现象 | 原因 | 处置 |
|---|---|---|
| 首次只标 `test_panel.py` 15 条后，默认套件仍挂 `tests/test_pipeline_api.py::test_synthesize_uses_normalized_text` | 真实合成用例不止在 `test_panel.py`，`tests/` 下还有 4 个集成文件 + `test_script_api.py` | 改为按函数体精确判定后共 32 条，默认套件才真正确定性 |
| 第二版按文件整模块标记，误伤 10 条不碰 GPU 的用例（字典 CRUD、norm 预览、克隆校验） | 模块级 `pytestmark` 粒度太粗 | 回退模块级标记，改为逐条判定 |

## 8. 过程中发现的测试文件缺陷

| 现象 | 证据 | 影响 | 处置 |
|---|---|---|---|
| `tests/test_pipeline_api.py` 里 `test_concurrent_history_appends_do_not_lose_entries` 与 `test_test_data_does_not_touch_production_history` 各被定义两次（第 208/243 行与第 266/301 行逐字重复） | 同名后定义覆盖前定义 | 前一份是死代码；标记数 34 而实际收集 32 | **已删除重复段（−55 行）**，见下方 §9；删后该模块 3 条 real_tts 仍 `3 passed` |

## 9. 重复代码清理（2026-11-29 追加）

| 项 | 内容 |
|---|---|
| 改动 | 删除 `tests/test_pipeline_api.py` 第 263~319 行：重复的「并发与隔离」分节头 + 两个逐字相同的函数定义 |
| 依据 | 两段脚本比对结果 `True`（完全相同），保留前一份 |
| 删除规模 | 60 行变更（+5 标记 / −55 重复），文件 319 → 262 行 |
| 回归 | `pytest -q` → 640 passed / 32 deselected；`pytest -m real_tts tests/test_pipeline_api.py` → 3 passed（98.19s） |
| 证据 | harness/requirements/REQ-20261128-06/logs/pytest-default.txt；harness/requirements/REQ-20261128-06/logs/pytest-pipeline-realtts.txt |
| 同名函数复查 | `^def test_` 分组无重复项 |
