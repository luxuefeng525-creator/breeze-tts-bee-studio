---
req_id: REQ-20261128-04
stage: requirement
status: active
size: L1
owner: 峰哥
updated: 2026-11-28
acceptance: [AC-01, AC-02, AC-03]
---

# 需求

## 1. 背景与目标

- 触发场景：每次改动后要判断「产品还能不能完整跑通」，现在是四个脚本各管一段：`tools/ui_audit.sh` 只看 index 的四个屏，`tools/xb_check.mjs` 只跑跨浏览器四屏，`tools/p2_e2e.py` / `tools/soundtrack_e2e.py` 各测一条业务链路，没人一次回答「4 个页面 + 关键 API + 依赖服务是否都在」。
- 期望结果：一条命令跑完 4 页 + 9 个只读 API + 3 个依赖服务，输出逐项 PASS/WARN/FAIL 与退出码；失败时能直接看出是哪一层坏了。
- 验证通道：命令退出码 + 终端报告。
- 不做项：不替代 `test_panel.py`（那是真实合成链路，慢且吃 GPU）；不引入 playwright / 新依赖；不改任何后端与前端代码；不做视觉像素比对。

## 2. 需求条目

### R-01

当运维或 agent 想确认服务现场是否可用时，脚本应逐个探测 7861 面板、7860 TTS、8188 ComfyUI，并区分「未启动（FAIL）」「预热中 503（WARN）」「正常（PASS）」，以便不再把冷启动误判成崩溃。

- 验收点 AC-01：三服务分别断掉/正常时，脚本输出对应级别且退出码符合口径。
- 边界：7860 返回 503 且 body 含 `loading`；8188 端口无人监听；探测超时。

### R-02

当脚本运行页面层检查时，应对 `/`、`/bee-studio.html`、`/image-studio.html`、`/video-enhance.html` 四个入口各做一次 GET，断言 200、非空、且 body 含该页应有标记，以便静态资源缺失或路由回退能被发现。

- 验收点 AC-02：四页全 200 且标记命中时 PASS；任一页非 200 或标记缺失时 FAIL。
- 边界：面板返回 302 跳 `/index.html`；页面被替换成占位页（长度异常小）。

### R-03

当脚本运行 API 层检查时，应对已验证存在的只读端口各发一次 GET，断言返回 2xx 且响应体可解析，以便后端路由漂移（如 `/api/providers` 返回 404）能在提交前暴露。

- 验收点 AC-03：9 个稳定端口全 PASS；可选项（`/api/providers`、`/api/cost/compare`）失败计 FAIL 并在报告点名。
- 边界：返回 404/500；返回非 JSON；面板未启动导致连接被拒。

## 3. 验收点汇总

| 编号 | 对应需求 | 判定方式 | 优先级 |
|---|---|---|---|
| AC-01 | R-01 | `python tools/smoke_matrix.py` 服务层三行级别正确；停 7861 时退出码 1 | P0 |
| AC-02 | R-02 | 四页各一行 PASS，标记命中 | P0 |
| AC-03 | R-03 | API 层逐条 PASS/FAIL，失败带状态码 | P0 |

## 4. 代码证据与边界反例

| 类型 | 证据 | 说明 |
|---|---|---|
| 现有实现定位 | `panel.py:2630-2693` | `do_GET` 先给剧本路由、Bee 路由，再按白名单服务 `web/` 静态文件；四页都从这里出 |
| 现有实现定位 | `tools/ui_audit.sh:16-22` | 只跑 index 的 4 个屏（workbench/clone/library/script），不覆盖另外 3 页 |
| 现有实现定位 | `tools/xb_check.mjs:16` | `SCREENS` 同样只有 index 四屏 |
| 现有实现定位 | `api/router.py:880-897` | `/api/routes` 把可用的 GET/POST 端口列出来，可作为 API 层检查的对照清单 |
| 现有实现定位 | `test_panel.py:145` | 已有用例用 `urllib` 取 `/bee-studio.html` 断言返回，说明页面探测的写法在仓库里成立 |
| 调用方 / 数据来源 | `tools/p2_e2e.py:12` | 已有 E2E 依赖 `TTS_PANEL_URL`，说明环境变量覆盖端口的做法是既有约定 |
| 边界 / 反例 1 | 7860 冷启动 503 + `{"status":"loading"}` | 应判 WARN，不判 FAIL（冷启动 20~95 秒） |
| 边界 / 反例 2 | 面板未起：连接被拒 | 全部 FAIL，退出码 1，不抛 traceback |
| 边界 / 反例 3 | 超时：单次探测 3 秒无响应 | 记为 FAIL，继续跑后面的项 |
| 边界 / 反例 4 | 空响应体：页面或 API 返回 0 字节 | 判 FAIL 并打印「空响应」 |
| 边界 / 反例 5 | 重复：连续两次探测同一端口 | 结果一致，不累计状态 |

- 边界至少 2 类：已覆盖「空 / 超时 / 极端值（服务未起）」三类。

## 5. 影响面

- 涉及模块：`tools/smoke_matrix.py`（新增，唯一文件）
- 涉及接口：只读 GET（`/api/voices`、`/api/roles`、`/api/history`、`/api/status`、`/api/model`、`/api/routes`、`/api/models`、`/api/scripts`、`/api/bee/video/jobs`、`/api/providers`、`/api/cost/compare`）
- 数据变更：无；不写任何文件（除 `--json` 指定的输出）

## 6. 人确认

```text
G1: PASS | 确认人: 峰哥 | 时间: 2026-11-28 22:48 | 确认原文: "按建议固化 smoke 矩阵脚本"
```

## 7. 澄清清单

| 类别 | 结论 |
|---|---|
| 触发与时序 | 手动执行；先探服务层，再页面层，最后 API 层；逐项打印，最后汇总 |
| 数据来源与精度 | HTTP 状态码、Content-Length、响应体前 200 字；不做内容正确性判断 |
| 隐私与授权 | 只访问本机 127.0.0.1；不带 Key、不写日志文件 |
| 离线与失败 | 任何一项探测异常都转成 FAIL/WARN 行，不抛栈；总退出码 0/1 |
| 存储与留存 | 默认不落盘；只有显式传 --json 并给出文件路径时才写一份结果，用于留证，可随时删除 |
| 谁可见 | 本机终端；不外发 |

## 8. 需求分析与同行对标

| 需求 | 对标对象 | 来源 | 他们的做法 | 我们的取舍 | 理由 |
|---|---|---|---|---|---|
| R-01 | Kubernetes 容器探针 | https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/#container-probes | liveness/readiness/startup 三态分开，启动慢不算死 | 改造：`loading` 判 WARN，端口不通判 FAIL | 本机冷启动 20~95 秒，混判会天天误报 |
| R-02 | Playwright Smoke Tests | https://playwright.dev/docs/test-types#smoke-tests | 冒烟只覆盖关键页面与关键路径，不做全量断言 | 采纳：四页各一条最小断言 | 4 页是全部入口，成本极低 |
| R-03 | 本仓 `ops/README.md:42` 守护探针 | `ops/README.md` | 守护只探 3 个服务，不探 API 契约 | 改造：把 API 契约检查固化进脚本 | 守护负责「活着」，脚本负责「可用」 |

### 8.1 维度检查

| 维度 | 结论 | 来源 | 不适用理由 |
|---|---|---|---|
| 同类同行 | 探针分三态、冒烟只测关键路径 | 上述两条 URL | — |
| 功能需求 | 服务 ×3、页面 ×4、API ×11，逐项判定 | `panel.py:2630-2693`、`api/router.py:775-1010` | — |
| UI 设计 | 不适用：无界面，命令行交付 | — | 无视觉变更 |
| 数据库 | 不适用：只读 GET，不查表 | — | 无持久化 |
| 技术选型 | 沿用 Python 3 标准库 `urllib` | `tools/p2_e2e.py:12` | 仓库前端零构建，后端测试全用 stdlib，不新增依赖 |

## 9. 覆盖矩阵（有 ≥2 个取值时填）

不适用：L1，单一运行方式，无多值维度。

## 10. 功能设计卡（设计前六问；有界面/流程/入口/交互时填）

非功能类：命令行工具，无新增界面、流程、入口或交互。

## 11. 变更记录

| 日期 | 变更 | 原因 |
|---|---|---|
| 2026-11-28 | 初稿 | 用户要求把「全项目扫描」固化成脚本 |

## 12. 功能开发拆解（有开发任务时填）

| 切片 | 目录结构 | 文件归属 | 路由 / 入口 | 函数 / 模块 | 数据表 / 字段 | 验收方式 | 清理项 |
|---|---|---|---|---|---|---|---|
| 切片 A | `tools/` 新增一个文件 | `tools/smoke_matrix.py` | `python tools/smoke_matrix.py` | `check_services` / `check_pages` / `check_apis` / `main` | 不适用：无持久化 | `python tools/smoke_matrix.py` 退出码 0 | 无临时文件 |
