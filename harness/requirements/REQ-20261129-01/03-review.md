---
req_id: REQ-20261129-01
stage: review
status: active
owner: 峰哥
updated: 2026-11-29
---

# 审查记录

> 只依据实际改动与需求条目，不参考开发过程自述。
> 审查方式：全新只读子代理两阶段（规格合规 → 代码质量），主代理复核后按严重度处理。

## 1. 审查范围

- 改动文件：`web/bee-studio.html`、`api/router.py`、`panel.py`、`api/providers/*`、`video_pipeline/ffmpeg_export.py`、`tests/test_shot_sheet_contract.py`、`tests/test_role_library_contract.py`、`tests/test_script_list_perf.py`、`tests/test_ui_contract.py`
- 提交：`7c80fe0`（P2 + G-06/08/10）、`3f45d69`（其中混有 REQ-01 的清单/首帧/字幕/优先级等）
- 未提交依赖：`video_pipeline/ffmpeg_export.py`、`tests/test_export_audio.py`（REQ-01 导出链依赖；本轮修复随收口提交进入 HEAD）
- 需求条目：R-01 ~ R-09、AC-01 ~ AC-09
- 未覆盖需求：无

## 2. 问题清单

| 编号 | 严重度 | 性质 | 位置 | 问题 | 证据 | 改法 | 已补检查 | 状态 |
|---|---|---|---|---|---|---|---|---|
| RV-01 | 致命 | 可机检 | `api/router.py:1875` / HEAD `video_pipeline/ffmpeg_export.py` | HEAD 的 router 传 fps/fade/voice_speed/ambient，HEAD 的 compose 只有 4 个参数，提交态自相矛盾 | `git show HEAD:video_pipeline/ffmpeg_export.py` 仅 4 参数 | 把 ffmpeg_export.py 与 tests/test_export_audio.py 一并提交 | REQ-20261129-01 回归契约 | 已修 |
| RV-02 | 致命 | 可机检 | `api/router.py:1252`、`web/bee-studio.html:7751` | 字幕导出不分版本：A/B 合并后同一时间码输出两句 | 复现：两条各 0–5s，输出 A、B 两段同时间码 | captions 增加 version 过滤；前端传当前版 | REQ-20261129-01 回归契约 | 已修 |
| RV-03 | 致命 | 需人判断 | `web/bee-studio.html:4345` | 拖拽重排只改数组，不重算起止、不 autosave；刷新丢顺序 | drop 分支无 computeShotTimes / _debounceAutosave | drop 后重算时间并落库 | REQ-20261129-01 回归契约 | 已修 |
| RV-04 | 致命 | 需人判断 | `web/bee-studio.html:5964` | 检查器改 prompt / 音色 / 情绪只赋值，不自动保存 | 无 _debounceAutosave | 三类编辑都触发防抖保存 | REQ-20261129-01 回归契约 | 已修 |
| RV-05 | 致命 | 可机检 | `web/bee-studio.html:6360` | 批量出片失败/未完成混入却恒报「完成」，无失败汇总 | 循环后无 ok/fail 统计 | generateVideo 返回布尔，批量收集失败镜号并汇总 | REQ-20261129-01 回归契约 | 已修 |
| RV-06 | 致命 | 可机检 | `web/bee-studio.html:4170` | shot.title、shot.char 未转义直插 innerHTML，存在存储型 XSS / 破版 | 同函数其它字段均 escapeHtml | 两处补 escapeHtml | REQ-20261129-01 回归契约 | 已修 |
| RV-07 | 建议 | 需人判断 | `web/bee-studio.html:2610` | 「心色」列没有输入控件，emotion_color 永远「中性」 | 全仓只有读/默认写 | 清单该列改为下拉（中性/暖/冷/压抑/明快），改动落库 | REQ-20261129-01 回归契约 | 已修 |
| RV-08 | 建议 | 需人判断 | `web/bee-studio.html:3072`、`web/bee-studio.html:4360` | 本地实际 480p 却显示预设 1080p；手改 res 不清预设标记 | 芯片只读 localStorage | 芯片显示实际画幅并标「本地降级」；手改打「分辨率已手改」 | REQ-20261129-01 回归契约 | 已修 |
| RV-09 | 建议 | 可机检 | `web/bee-studio.html:6360` | 用 or 999 兜底把 priority 0 排到最后 | 默认 0 被当 999 | 用 Number.isFinite 兜底为 1 | REQ-20261129-01 回归契约 | 已修 |
| RV-10 | 建议 | 需人判断 | `tests/test_ui_contract.py:24` | 该测试校验 index.html/app.js，未覆盖 bee-studio，却被当证据引用 | 测试文件内容 | 02-test 明确其为面板守卫，bee-studio 证据改用 shot_sheet 契约 | REQ-20261129-01 回归契约 | 已修 |

严重度口径：

- 致命：功能错误、越权、数据损坏、密钥泄露。
- 建议：可维护性、命名、重复、风格。

## 3. 检查项

| 维度 | 结论 | 说明 |
|---|---|---|
| 需求一致 | PASS | AC-04 字幕按版过滤；AC-07 批量出片如实汇总；R-01 心色可录入；R-06 本地降级标注补齐 |
| 权限 | PASS | 本机单用户无鉴权；批量删除只解绑当前项目，他项目留悬挂 role_id（低风险） |
| 异常处理 | PASS | 批量出片不再假成功；失败/未完成镜号显式提示 |
| 数据与事务 | PASS | 重排与检查器编辑均落库；A/B 字幕不再串版 |
| 影响面 | PASS | 导出实现对与 router 同步进入 HEAD，提交态自洽 |
| 调试残留 | PASS | 未发现 console.log/debugger，仅合理 console.warn |
| 安全 | PASS | RV-06 已转义；媒体路径越界校验本身到位 |

## 4. 遗留与接受

| 遗留项 | 接受人 | 理由 | 复审时间 |
|---|---|---|---|
| 无 | — | 本轮审查项全部修复并回归 | — |

## 5. 结论

**通过（修复后复审）**：RV-01 ~ RV-10 全部修复；全量 708 passed / 32 deselected，本需求回归契约 34 passed，内联 JS 语法退出码 0。
