---
req_id: REQ-20261129-02
stage: visual
status: active
updated: 2026-11-29
---

# 视觉验收（V 环）

> 仅 UI 需求填写。参考未冻结不得进入开发；截图与比对缺失 V 门禁判 FAIL。

## 1. 参考冻结（人确认）

| 页面 | 状态 | 视口 | 参考文件 | sha1 | 来源 |
|---|---|---|---|---|---|
| home | default | 1440x900 | `visual/ref/ref-home-default-1440.png` | `b818ab7ac37d4af922395ae0e0b8a5c8706fefe3` | `visual/prototype-1440x900.png`（G1-B 确认方向的原型） |

- 冻结时间：2026-11-29 05:05
- 冻结确认：`V0: PASS | 确认人: 峰哥 | 时间: 2026-11-29 05:29 | 确认原文: "好的，确认原文，进入 G4"`

## 2. 采集矩阵

> 应有张数 = `config.pages` 的 states 总数 × `config.viewports` 总数 = 1 × 3 = 3；文件名 `<page>-<state>-<w>x<h>.png`。
> 覆盖取值截图按 `<值>-<page>-<state>-<w>x<h>.png` 命名，与基础矩阵共用期望名。

| 页面 | 状态 | 1440x900 | 768x1024 | 375x812 |
|---|---|---|---|---|
| home | default | `visual/shot/home-default-1440x900.png` | `visual/shot/home-default-768x1024.png` | `visual/shot/home-default-375x812.png` |

覆盖取值截图（10 项，均为 1440x900 真实截图或既有切片截图）：

| 覆盖值 | 文件 |
|---|---|
| 项目/新项目 | `visual/shot/新项目-home-default-1440x900.png`（7 场剧本真实导入：7 场 7 镜） |
| 项目/旧项目 | `visual/shot/旧项目-home-default-1440x900.png` |
| 资产/角色 | `visual/shot/角色-home-default-1440x900.png` |
| 资产/场景 | `visual/shot/场景-home-default-1440x900.png` |
| 资产/道具 | `visual/shot/道具-home-default-1440x900.png` |
| 资产/群演 | `visual/shot/群演-home-default-1440x900.png` |
| 版本/A | `visual/shot/A-home-default-1440x900.png` |
| 版本/B | `visual/shot/B-home-default-1440x900.png` |
| 生成通道/本地ComfyUI | `visual/shot/本地ComfyUI-home-default-1440x900.png` |
| 生成通道/云端 | `visual/shot/云端-home-default-1440x900.png` |

采集命令（可重复执行）：

```powershell
# 需要面板在 7861 运行
chrome --headless=new --disable-gpu --hide-scrollbars --window-size=1440,900 `
  --virtual-time-budget=12000 --screenshot=visual/shot/home-default-1440x900.png `
  http://127.0.0.1:7861/bee-studio.html
# 768/375 用 CDP 设置视口并滚动到中栏后截图，避免只截到顶部项目列表
```

## 3. 比对结果

| 维度 | 结果 | 参考图 | 实现图 | 说明 |
|---|---|---|---|---|
| 布局 | PASS | `visual/ref/ref-home-default-1440.png` | `visual/shot/home-default-1440x900.png` | 三栏：左场次/资产、中流水线+镜头墙、右场记板；1440 无横向滚动 |
| 间距 | PASS | 同上 | 同上 | 沿用 8px 栅格；栏间距与卡片内边距与原型一致 |
| 颜色 | PASS | 同上 | 同上 | 深色底 + 金色主色，与原型同一套 tokens |
| 字号字重 | PASS | 同上 | 同上 | 标题/正文/辅助字号层级与原型一致，无新增字阶 |
| 组件状态 | PASS | 同上 | 同上 | 流水线当前步、镜头卡选中、场记板字段、按钮禁用态均可见 |
| 响应式 | PASS | —（无窄屏原型） | `visual/shot/home-default-768x1024.png`、`375x812.png` | 768 两列、375 单列；修复 `.main-center` 最小宽度后 `body.scrollWidth == clientWidth`（768=768，375=375） |
| 控制台 | PASS | — | `visual/console-errors.log` | 三个视口各 7 秒，0 error / 0 warning / 0 exception |

## 4. 偏差说明（有 FAIL 才填）

| 偏差项 | 原因 | 是否接受 | 接受人 | 复审时间 |
|---|---|---|---|---|
| 无阻断性偏差 | — | — | — | — |

补充说明（非偏差）：

- 768/375 视口下顶栏与流水线按设计横向可滚动，保证 7 步流水线不被压成不可读。
- 覆盖值「本地ComfyUI / 云端」的截图取自生成/音画说明区域，通道差异本身由 `test_generation_assets_audio_contract.py` 的载荷契约覆盖；真实云端多图未实调（无 Key）。

## 5. V 门禁记录

```text
V: PASS | 参考: visual/ref/ref-home-default-1440.png | 视口: 1440x900,768x1024,375x812 | 状态: default | 截图: visual/shot/ | 确认人: 峰哥 | 时间: 2026-11-29 05:29 | 确认原文: "好的，确认原文，进入 G4"
```

- 连续 3 轮不收敛 → `BLOCKED`，回需求或设计。
