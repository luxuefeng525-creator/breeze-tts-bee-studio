---
req_id: REQ-20261128-03
stage: requirement
status: active
size: L1
owner: trae（breeze-tts 主工作区）
updated: 2026-11-28
acceptance: [AC-01, AC-02, AC-03]
---

# 需求

## 1. 背景与目标

- 触发场景：视频超分、成本估算、ComfyUI 模板拉取三处入口失败时，错误文案仍按「头部硬切」拼装，真正能定位问题的尾部信息（`[WinError 10061]`、Errno、连接细节）被切掉。
- 期望结果：三处入口在长异常时，响应/状态里的原因字段保留异常尾部并限长；短异常原样；空值给占位。
- 验证通道：命令退出码（pytest）。
- 不做项：不改 `api/video_upscale.py:184` 的 `resp.text[:200]` 与 `:203` 的 `exception_message[:200]`（HTTP/ComfyUI 响应体截断，不是异常对象，28-01 未列入批准范围）；不新增外部依赖；不动前端。

## 2. 需求条目

### R-01

当视频超分任务捕获任意异常时，系统应把 `error` 字段写成「保留尾部、上限 400 字」的文案，以便面板能显示真正的失败原因。

- 验收点 AC-01：静态扫描 `api/video_upscale.py` 不再出现 `str(e)[:N]`；`_set(... error=...)` 走公共 helper。
- 边界：异常为空、异常 `__str__` 再抛错。

### R-02

当某个 provider 的成本估算失败时，系统应在该条 `notes` 里保留异常尾部（上限 80 字），以便失败原因不被前缀套话吃掉。

- 验收点 AC-01（同上扫描）；短异常不截断。
- 边界：异常文本恰为 80/81 字；含中文标点。

### R-03

当模板拉取失败时，系统应把最后一个网络/HTTP 失败原因保留尾部（上限 120 字）拼进 `TemplateError` 文案，以便用户看到实际网络错误。

- 验收点 AC-01（同上扫描）；`HTTP 403` 这类短原因原样保留。
- 边界：多个镜像 URL 依次失败，只保留最后一次原因（现行为不变）。

### R-04

当 `router.py` 继续使用 `_clip_reason` 时，系统应保持既有 10 个调用点行为不变，以便 28-01 的验收不回退。

- 验收点 AC-03：`tests/test_llm_error_clip.py` 全绿（含 script-gen 降级路径）。
- 边界：`router._clip_reason` 这个名字仍可导入（测试与存量调用依赖它）。

## 3. 验收点汇总

| 编号 | 对应需求 | 判定方式 | 优先级 |
|---|---|---|---|
| AC-01 | R-01/R-02/R-03 | `python -m pytest tests/test_llm_error_clip.py -q`，且静态扫描覆盖三个文件 | P0 |
| AC-02 | R-01/R-02/R-03 | 三处源码中 `str(e)[:N]` 硬切计数为 0 | P0 |
| AC-03 | R-04 | 既有 8 个用例全绿；`api.router._clip_reason` 可导入且行为一致 | P0 |

## 4. 代码证据与边界反例

| 类型 | 证据 | 说明 |
|---|---|---|
| 现有实现定位 | `api/router.py:617-642` | `_clip_reason(text, limit=200)`：保留尾部、分隔符断词保护、空值占位、`__str__` 抛错兜底 |
| 调用点 1 | `api/video_upscale.py:335` | `_set(jid, status="failed", error=str(e)[:400])` 头部硬切 |
| 调用点 2 | `api/cost_calc.py:182` | `notes=str(e)[:80]` 头部硬切，80 字极短，尾部必丢 |
| 调用点 3 | `api/comfy_templates.py:79` | `last = str(e)[:120]`，后拼进 `TemplateError` |
| 排除项 | `api/video_upscale.py:184,203` | 截断对象是 HTTP 响应体 / ComfyUI `exception_message`，不在本单范围 |
| 依赖方向 | `api/router.py:807,850` | router 惰性导入 `cost_calc`、`video_upscale`；反向 import router 会拖入 91 KB 模块与密钥加载副作用，故抽公共模块 |
| 边界 / 反例 1 | 异常文本 > 上限且尾部含 `[WinError 10061]` | 输出以 `…` 开头、含完整 `[WinError 10061]`，长度 ≤ limit+1 |
| 边界 / 反例 2 | `None` / 空串 / `__str__` 抛错 | 输出「未知原因」，不出现 `None`、不二次抛错 |
| 边界 / 反例 3 | 短异常（≤ limit） | 原样返回，不加 `…` |

- 边界至少 2 类（空 / 重复 / 无权限 / 超时 / 极端值）：已覆盖空值、极端长度、异常对象自身故障三类。

## 5. 影响面

- 涉及模块：`api/textclip.py`（新增）、`api/router.py`（改导入，行为不变）、`api/video_upscale.py`、`api/cost_calc.py`、`api/comfy_templates.py`、`tests/test_llm_error_clip.py`（扩展扫描）
- 涉及接口：`/api/video/upscale`（任务状态 error 字段）、`/api/cost/estimate`（notes 字段）、ComfyUI 模板拉取（异常文案）
- 数据变更：无持久化结构变更；任务状态只是文案内容变化，可逆（回滚代码即恢复旧文案）

## 6. 人确认

```text
G1: PASS | 确认人: 峰哥 | 时间: 2026-11-28 20:09 | 确认原文: "确认开工（推荐）"
```

## 7. 澄清清单

| 类别 | 结论 |
|---|---|
| 触发与时序 | 仅在三个入口的失败分支拼装错误文案时触发；成功路径不调用 helper |
| 数据来源与精度 | 异常对象或其字符串；限长按字符数，上界 400/80/120 与现值一致 |
| 隐私与授权 | 异常文本可能含本机路径/URL；与现状相同，仅本机面板可见，不新增外发 |
| 离线与失败 | helper 自身不抛错（`__str__` 异常、None、空串均有兜底） |
| 存储与留存 | 不落盘；仅存在于响应/任务状态文案 |
| 谁可见 | 本机单用户面板；不写日志文件、不外发第三方 |

## 8. 需求分析与同行对标

| 需求 | 对标对象 | 来源 | 他们的做法 | 我们的取舍 | 理由 |
|---|---|---|---|---|---|
| R-01 | 本项目已批准策略（REQ-20261128-01） | harness/requirements/REQ-20261128-01/01-design.md:68 | router.py 10 处改尾部保留，三文件列为「另议」 | 改造：按同一 helper 扩到超分失败分支 | 用户已拍板「扩异常截断到 3 个入口」 |
| R-02 | 本项目已批准策略（REQ-20261128-01） | harness/requirements/REQ-20261128-01/02-test.md:53 | 同模式头部硬切被列为待另开需求 | 改造：成本估算 notes 也走 helper | 80 字上限极短，头部硬切必丢尾部 |
| R-03 | 本项目已批准策略（REQ-20261128-01） | harness/requirements/REQ-20261128-01/03-review.md:49 | 审查记录明确『用户另议』 | 改造：模板拉取失败也走 helper | 保持四处同类入口口径一致 |
| R-04 | Python 官方 traceback 文档 | https://docs.python.org/3/library/traceback.html | 异常末尾的类型与 Errno 是定位问题关键，不建议只留前缀 | 采纳：router 保留同名别名，行为不变 | 不给 28-01 的已验收路径制造回归 |

### 8.1 维度检查

| 维度 | 结论 | 来源 | 不适用理由 |
|---|---|---|---|
| 同类同行 | 沿用 28-01 已批准策略，外部规范佐证尾部优先 | `harness/requirements/REQ-20261128-01/01-design.md:68`；https://docs.python.org/3/library/traceback.html | — |
| 功能需求 | 三处失败文案保留尾部，短文本原样 | `api/video_upscale.py:335`、`api/cost_calc.py:182`、`api/comfy_templates.py:79` | — |
| UI 设计 | 无视觉变更 | — | 不适用：无界面，前端只透传文案 |
| 数据库 | 无表/字段变更 | — | 不适用：无数据库 |
| 技术选型 | 沿用 Python 标准库，不新增依赖 | `api/router.py:617-642` | 沿用现有栈：纯函数抽取，零依赖 |

## 9. 覆盖矩阵（有 ≥2 个取值时填）

不适用：L1，单一后端行为，无多值维度。

## 10. 功能设计卡（设计前六问；有界面/流程/入口/交互时填）

非功能类：纯后端异常文案处理，无新增界面、流程、入口或交互。

## 11. 变更记录

| 日期 | 变更 | 原因 |
|---|---|---|
| 2026-11-28 | 初稿 | 用户选定「扩异常截断到 3 个入口」 |

## 12. 功能开发拆解（有开发任务时填）

| 切片 | 目录结构 | 文件归属 | 路由 / 入口 | 函数 / 模块 | 数据表 / 字段 | 验收方式 | 清理项 |
|---|---|---|---|---|---|---|---|
| A 公共 helper | `api/textclip.py` 新增 | 仅此文件 | 无 | `clip_reason(text, limit=200)` | 不适用：无持久化 | 复用既有 helper 单测 | 无 |
| B router 接入 | `api/router.py` 改导入 | 仅此文件 | 无 | `_clip_reason = clip_reason` 别名 | 不适用：无持久化 | `pytest tests/test_llm_error_clip.py -q` | 删除旧函数体 |
| C 三处调用点 | `api/video_upscale.py`、`api/cost_calc.py`、`api/comfy_templates.py` | 每文件只改对应一行与导入 | 超分任务/成本估算/模板拉取失败分支 | `clip_reason(e, 400/80/120)` | 不适用：无持久化 | 静态扫描 3 文件 + 既有用例 | 无临时文件 |
| D 测试扩展 | `tests/test_llm_error_clip.py` | 仅此文件 | 无 | 静态扫描三文件 | 不适用：无持久化 | `python -m pytest -q` | 无 |
