---
req_id: REQ-20261128-05
stage: test
status: active
owner: 峰哥
updated: 2026-11-28
size: L1
entry: /harness init
hits: ["ui-design"]
---

# 状态

## 1. 当前进度

> 只记工作项，不复述门禁结论。门禁唯一来源是 §4 门禁记录；本节不要写 `- [ ] G1 门禁` 这类门禁勾选，否则同一状态两处表示必然漂移。

- [x] 需求卡（00）与方案（01）已写
- [x] 实现 `_preflight_vram` 并接入 `generate()`（三个引擎统一走预检）
- [x] G2 PASS；7861 已重启加载新代码（未提交，按用户要求留在工作区）
- [ ] G3 独立审查、G4 发布（未做）

## 2. 阻塞

| 阻塞项 | 等什么 | 谁能解 | 记录时间 |
|---|---|---|---|
| 无 | — | — | — |

## 3. 已验证

| 项 | 方法 | 结果 | 证据 |
|---|---|---|---|
| 显存预检单测 | `pytest tests/test_comfyui_vram_preflight.py -q` | PASS 6 passed | harness/requirements/REQ-20261128-05/logs/pytest-preflight.txt |
| 现场让卡验证 | 真实合成装载语音后调用 `_preflight_vram(heavy=True)` | PASS 1134MB → 5202MB | harness/requirements/REQ-20261128-05/logs/live-preflight.txt |
| 回归 | 视频相关 4 个测试文件 | PASS 38 passed | harness/requirements/REQ-20261128-05/logs/pytest-regression.txt |

## 4. 门禁记录

> 每道门禁一行，格式固定，字段不可增删改名。缺字段、为空或写 `<TBD>` 一律判 FAIL。
> agent 只能写 `FAIL` / `BLOCKED` / `待确认`；写 `PASS` 必须同时有人的确认原文。

```text
G1: PASS | 确认人: 峰哥 | 时间: 2026-11-28 23:30 | 确认原文: "视频优先，自动让卡（推荐）"; "一起改（推荐）"
G2: PASS | 确认人: 峰哥 | 时间: 2026-11-28 23:45 | 确认原文: "视频优先，自动让卡（推荐）"
G3: 未开始 | 确认人: — | 时间: — | 确认原文: "<TBD>"
G4: 未开始 | 确认人: — | 时间: — | 确认原文: "<TBD>"
```

追加记录（不覆盖历史）：

| 门禁 | 结论 | 触发动作 | 证据路径 |
|---|---|---|---|
| G1 | PASS | init + 人工确认 | 00-requirement.md §6 |
| G2 | PASS | 单测 + 现场验证 | 02-test.md §2 |

## 5. 未验证项

| 项 | 原因 | 影响 | 补验条件 |
|---|---|---|---|
| <TBD> | <TBD> | <TBD> | <TBD> |

## 6. 下一步

1. 审阅 `git diff api/providers/comfyui.py` 与新增测试
2. 运行 <命令>，验证 <验收点>
3. 更新本文件并重跑 <门禁>

## 7. 交接摘要（可选）

- 上次执行到：<TBD>
- 关键判断：<TBD>
- 接手注意：<TBD>

## 8. 清理记录

> 只记本需求产生的清理；C 类永不自动删除。

| 路径 | 级别 | 依据 | 动作 | 时间 | 确认人 |
|---|---|---|---|---|---|
| <路径> | A / B / C | <为什么能删/为什么要留> | 删除 / 迁移 / 保留 | <YYYY-MM-DD HH:MM> | <人名或 自动> |

## 9. 自检记录

| 步骤 | 命令 | 退出码 | 证据路径 |
|---|---|---|---|
| <步号> | <实际命令> | 0 / 非 0 | <文件路径> |
