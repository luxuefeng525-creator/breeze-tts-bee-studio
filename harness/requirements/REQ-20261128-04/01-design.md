---
req_id: REQ-20261128-04
stage: design
status: active
owner: 峰哥
updated: 2026-11-28
---

# 方案设计

## 1. 现状

- 相关入口：`panel.py:2630-2693` 的 `do_GET`（静态页 + 白名单 API）；`api/router.py:775-1010` 的 `handle_get`。
- 现有数据流：7861 面板 → 静态页从 `web/` 读盘；`/api/*` 先给 `script_routes`、`api.router`，其余落 404。
- 现有同类实现：`tools/p2_e2e.py` 用 `urllib` + `TTS_PANEL_URL` 覆盖端口；`tools/ui_audit.sh` 只测 index 四屏。

## 2. 方案

| 方案 | 做法 | 优点 | 代价 | 结论 |
|---|---|---|---|---|
| A | 新增 `tools/smoke_matrix.py`，stdlib 只读探测，三组（服务/页面/API）+ 汇总退出码 | 零新依赖、可挂 CI、失败点清晰 | 只验「在不在」，不验业务正确性 | 选用 |
| B | 扩 `tools/ui_audit.sh` 覆盖四页 | 复用 | 依赖 agent-browser，面板没起就跑不了；仍是 UI 专用 | 否决 |
| C | 合并进 `pytest` 加个 smoke 用例 | 与现有测试同入口 | 会拉长本已 10 分钟的套件，且 pytest 需要真实服务 → 与 flaky 同源 | 否决 |

选定：方案 A，理由：与 `test_panel.py` 解耦，秒级完成，只做「现场可用性」判定。

## 3. 模块与改动点

| 文件/模块 | 改动 | 原因 |
|---|---|---|
| `tools/smoke_matrix.py` | 新增 | 对应 R-01/R-02/R-03 |
| `harness/requirements/REQ-20261128-04/*` | 需求包文档 | 留证 |

## 4. 接口与数据结构

```text
输入：--base http://127.0.0.1:7861（默认）、--require-comfyui、--json <path>
输出：stdout 逐行 PASS/WARN/FAIL + 汇总；退出码 0（无 FAIL）/ 1（有 FAIL）
存储：默认无；--json 时写一份 {"items":[{"layer","name","level","detail"}],"ok":bool}
```

## 5. 权限与边界

- 谁能触发：本机操作者或 agent。
- 越权处理：不适用，全部本机 127.0.0.1。
- 只读边界：只发 GET，不 POST、不写业务数据。

## 6. 影响面

- 调用方：无（新工具）。
- 共享状态：只读；不占用 GPU、不启动/停止服务。
- 兼容性：无。

## 7. 回退思路

- 回退触发条件：脚本误报导致阻塞提交。
- 回退步骤：删除 `tools/smoke_matrix.py` 即可，无其它依赖。

## 8. 未决问题

| 问题 | 影响 | 待定方 |
|---|---|---|
| `/api/providers`、`/api/cost/compare` 当前现场返回 404（进程内直调返回 200） | 若确认是重启未加载，则脚本应 PASS；若是真缺陷，脚本会持续 FAIL | 峰哥（重启后复验结论） |

## 9. 人确认（方案）

```text
G1-B: PASS | 确认人: 峰哥 | 时间: 2026-11-28 22:48 | 确认原文: "按建议固化 smoke 矩阵脚本"
```
