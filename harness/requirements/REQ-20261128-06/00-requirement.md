---
req_id: REQ-20261128-06
stage: requirement
status: active
size: L1
owner: 峰哥
updated: 2026-11-28
acceptance: [AC-01, AC-02, AC-03]
---

# 需求

## 1. 背景与目标

- 触发场景：`pytest -q` 全量套件里有 32 条用例走**真实 7860 GPU 合成**（分布在 6 个文件）。三轮全量分别挂在 `test_clone_voice_cfg_is_clamped`、`test_design_voice_with_stale_ref_text_synthesizes`、`test_accent_suppresses_norm` 三条不同用例上，都是 `RemoteDisconnected`，单独复跑全过。红灯随机轮换，会掩盖真回归。
- 期望结果：默认 `pytest -q` 只跑确定性用例（不依赖 GPU、不随机红）；真实合成用例打 `real_tts` 标记，用 `pytest -m real_tts` 单独跑。
- 验证通道：命令退出码 + `--collect-only` 计数。
- 不做项：不改任何业务代码；不改这 15 条用例的断言；不引入 `pytest-rerunfailures` 等新依赖；不做 CI 配置（本仓目前没有 CI）。

## 2. 需求条目

### R-01

当开发者运行 `pytest -q` 时，系统应默认跳过打了 `real_tts` 标记的用例，以便默认套件在没有 7860 / 没有显卡的机器上也能稳定变绿。

- 验收点 AC-01：`pytest -q --collect-only` 结果里不含 `real_tts` 用例；`pytest -q` 退出码 0。
- 边界：机器上 7860 未启动；7860 正在合成（409）。

### R-02

当开发者显式运行 `pytest -m real_tts` 时，系统应只收集那 32 条真实合成用例，以便把 GPU 验收与确定性回归分开执行。

- 验收点 AC-02：`pytest -m real_tts --collect-only -q` 恰好列出 32 条，覆盖 test_panel.py 与 5 个集成测试文件。
- 边界：同时存在 ini 里的 `-m "not real_tts"` 与命令行 `-m real_tts`（命令行必须生效）。

### R-03

当新增标记时，系统应在 pytest 配置里注册 `real_tts`，以便运行时不出现 `PytestUnknownMarkWarning`，且未标记用例照常执行。

- 验收点 AC-03：`pytest -q` 输出无 `PytestUnknownMarkWarning`；`test_panel.py` 里非合成用例（4 条纯函数 + 3 条 CRUD/页面）仍在默认套件中执行。
- 边界：`-m` 表达式拼写错误时 pytest 自身报错（不吞掉）。

## 3. 验收点汇总

| 编号 | 对应需求 | 判定方式 | 优先级 |
|---|---|---|---|
| AC-01 | R-01 | `pytest -q` 退出码 + 收集列表 | P0 |
| AC-02 | R-02 | `pytest -m real_tts --collect-only -q` 计数 32 | P0 |
| AC-03 | R-03 | 运行输出无 unknown mark 警告 | P0 |

## 4. 代码证据与边界反例

| 类型 | 证据 | 说明 |
|---|---|---|
| 现有实现定位 | `test_panel.py:100-107` | `base_url` 夹具在进程内真起面板，合成都打真实 7860 |
| 现有实现定位 | `test_panel.py:110-127` | `_req` 统一请求；409 有 `TTS_ALLOW_BUSY_SKIP` 逃生口，但 `RemoteDisconnected` 没有 |
| 现有实现定位 | `test_panel.py:325` | 已观测失败用例之一（design 音色 + 过期文稿合成） |
| 现有实现定位 | `test_panel.py:362` | 已观测失败用例之二（clone 音色 cfg 夹取） |
| 现有实现定位 | `test_panel.py:774` | 已观测失败用例之三（accent 压制 norm） |
| 调用方 / 数据来源 | `test_panel.py:34-95` | 4 条纯函数用例，不依赖服务，应留在默认套件 |
| 边界 / 反例 1 | 7860 未启动 | 默认套件仍应全绿（合成用例被排除） |
| 边界 / 反例 2 | ini 与命令行都给了 `-m` | 命令行优先；必须实测验证 |
| 边界 / 反例 3 | 标记未注册 | 默认套件不得出现 unknown mark 警告 |
| 边界 / 反例 4 | `pytest -m real_tts` 在 7860 离线时 | 会失败或 skip，属预期（GPU 验收需服务在线） |

- 边界至少 2 类：已覆盖「空 / 重复 / 极端值」三类。

## 5. 影响面

- 涉及模块：`pytest.ini`（新增）、`test_panel.py`、`tests/` 下 5 个文件（逐条装饰器，共 32 条生效）
- 涉及接口：无
- 数据变更：无

## 6. 人确认

```text
G1: PASS | 确认人: 峰哥 | 时间: 2026-11-28 23:58 | 确认原文: "隔离全部真实合成用例（推荐）"
```

## 7. 澄清清单

| 类别 | 结论 |
|---|---|
| 触发与时序 | 默认运行排除；显式 `-m real_tts` 才收集真实合成用例 |
| 数据来源与精度 | 用例清单来自 `test_panel.py` 实际调用 `/api/synthesize`、`/api/concat` 的函数 |
| 隐私与授权 | 不适用：只改测试选择，不涉数据 |
| 离线与失败 | 默认套件离线可跑；GPU 套件需 7860 在线 |
| 存储与留存 | 不落盘 |
| 谁可见 | 开发者本机终端 |

## 8. 需求分析与同行对标

| 需求 | 对标对象 | 来源 | 他们的做法 | 我们的取舍 | 理由 |
|---|---|---|---|---|---|
| R-01 | pytest markers 官方文档 | https://docs.pytest.org/en/stable/how-to/mark.html | 用自定义标记按资源/速度分层，`-m` 选择性执行 | 采纳：`real_tts` 标记 + 默认排除 | 本仓无 CI，默认套件必须离线可绿 |
| R-02 | 本仓既有测试约定 | `harness/requirements/REQ-20261128-03/02-test.md` | 已记录「真实服务用例应为独立 GPU 验收任务」 | 落地成可执行命令 | 之前只写在文档里，没做成机制 |
| R-03 | pytest 官方警告说明 | https://docs.pytest.org/en/stable/how-to/mark.html | 未注册标记会告警，应写入 `markers` 配置 | 采纳 | 避免把真问题淹在告警里 |

### 8.1 维度检查

| 维度 | 结论 | 来源 | 不适用理由 |
|---|---|---|---|
| 同类同行 | 按资源打标记、默认与重型分离 | 上述 URL | — |
| 功能需求 | 15 条合成用例隔离，9 条确定性用例保留 | `test_panel.py` | — |
| UI 设计 | 不适用：仅测试配置 | — | 无界面 |
| 数据库 | 不适用：不读写业务库 | — | 无持久化 |
| 技术选型 | 沿用 pytest 内置 markers，不新增依赖 | https://docs.pytest.org/en/stable/how-to/mark.html | 保持依赖面不变 |

## 9. 覆盖矩阵（有 ≥2 个取值时填）

不适用：L1，单一套件配置，无多值维度。

## 10. 功能设计卡（设计前六问；有界面/流程/入口/交互时填）

非功能类：测试选择配置，无新增界面、流程或交互。

## 11. 变更记录

| 日期 | 变更 | 原因 |
|---|---|---|
| 2026-11-28 | 初稿 | 用户选定「隔离全部真实合成用例」 |
| 2026-11-29 | 追加：删除 `tests/test_pipeline_api.py` 里两个逐字重复的测试定义（−55 行） | 用户「清理 test_pipeline_api.py 里的重复代码」；重复段由本单标记数与收集数不一致发现 |

## 12. 功能开发拆解（有开发任务时填）

| 切片 | 目录结构 | 文件归属 | 路由 / 入口 | 函数 / 模块 | 数据表 / 字段 | 验收方式 | 清理项 |
|---|---|---|---|---|---|---|---|
| 切片 A 配置 | 仓库根 | `pytest.ini` 新增 | `pytest` | `markers` / `addopts` | 不适用：无持久化 | `pytest -q --collect-only` | 无 |
| 切片 B 打标记 | 仓库根 + tests | 6 个文件按实际调用合成链路的测试打标：test_panel 16 / test_pipeline_api 3 / test_stream_progress 3 / test_clone_save_gate 2 / test_w2_6 2 / test_script_api 6 | 同上 | 装饰器 / `pytestmark` | 不适用：无持久化 | `pytest -m real_tts --collect-only -q` 计 32 | 无 |
