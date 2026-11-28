---
req_id: REQ-20261128-03
stage: design
status: active
owner: trae（breeze-tts 主工作区）
updated: 2026-11-28
---

# 方案设计

## 1. 现状

- 相关入口：`api/video_upscale.py:335`（超分任务失败）、`api/cost_calc.py:182`（成本估算失败 notes）、`api/comfy_templates.py:79`（模板拉取失败）
- 现有数据流：失败时 `str(e)[:N]` 取异常头部 → 写入任务状态 / notes / `TemplateError` 文案 → 前端透传展示
- 现有同类实现：`api/router.py:617-642` 的 `_clip_reason` 已实现「保留尾部 + 分隔符断词保护 + 空值/`__str__` 异常兜底」，28-01 已在 router 10 处验收

## 2. 方案

| 方案 | 做法 | 优点 | 代价 | 结论 |
|---|---|---|---|---|
| A | 新建 `api/textclip.py` 放 `clip_reason`，router 用 `from api.textclip import clip_reason as _clip_reason`；三处 import 同一函数 | 单一实现、无循环依赖、router 名称与行为不变 | 多一个 30 行模块 | 选用 |
| B | 三文件 `from api.router import _clip_reason` | 零新文件 | router 模块级加载密钥（91 KB 副作用），且 router 惰性导入这两模块，反向依赖脆弱 | 否决 |
| C | 三文件各自复制一份函数 | 无跨模块依赖 | 四处实现漂移，后续修一处漏三处 | 否决 |

选定：方案 A，理由：延续 28-01 已验证的实现，改动面最小且可回滚。

## 3. 模块与改动点

| 文件/模块 | 改动 | 原因 |
|---|---|---|
| `api/textclip.py` | 新增 `clip_reason(text, limit=200)`，函数体自 `router.py:617-642` 原样迁移 | R-01/R-02/R-03 复用 |
| `api/router.py` | 删除本地定义，改为 `from api.textclip import clip_reason as _clip_reason` | R-04 兼容存量 10 处与测试 |
| `api/video_upscale.py` | `str(e)[:400]` → `clip_reason(e, 400)`，补 import | R-01 |
| `api/cost_calc.py` | `str(e)[:80]` → `clip_reason(e, 80)`，补 import | R-02 |
| `api/comfy_templates.py` | `str(e)[:120]` → `clip_reason(e, 120)`，补 import | R-03 |
| `tests/test_llm_error_clip.py` | 静态扫描扩到三个文件；补 helper 从 `api.textclip` 导入的断言 | AC-01/AC-02 |

## 4. 接口与数据结构

```text
输入：text（任意对象，内部 str() 兜底）、limit（int，默认 200）
输出：str —— 短文本原样；超长以「…」+ 尾部；空/None/坏 __str__ → 「未知原因」
存储：无
```

## 5. 权限与边界

- 谁能触发：本机面板单用户，无鉴权体系（沿用现状）
- 越权处理：不涉及；入口鉴权不在本单范围
- 只读边界：helper 纯函数，不读库、不联网、不写盘

## 6. 影响面

- 调用方：`/api/video/upscale` 任务状态 `error`、成本估算 `notes`、ComfyUI 模板拉取异常文案；`api/router.py` 内 10 处既有调用
- 共享状态：无新增全局状态；`router._clip_reason` 名称保留
- 兼容性：无需数据迁移；错误文案内容变化，字段结构与长度口径不变（上限仍为 400/80/120/200）

## 7. 回退思路

- 回退触发条件：三处入口出现新的截断异常导致文案为空/超长，或 router 回归用例失败
- 回退步骤：`git revert` 本需求提交；单文件级可恢复三处调用为 `str(e)[:N]`，helper 模块可保留

## 8. 未决问题

| 问题 | 影响 | 待定方 |
|---|---|---|
| `video_upscale.py:184,203` 的响应体截断是否也要尾部保留 | 非异常对象，保留尾部会丢 HTTP 状态行 | 用户（不在本单，暂不处理） |
