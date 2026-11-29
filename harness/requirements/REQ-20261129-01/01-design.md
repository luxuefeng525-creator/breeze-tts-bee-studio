---
req_id: REQ-20261129-01
stage: design
status: active
owner: 峰哥
updated: 2026-11-29
---

# 方案设计（沿用现有界面改造）

## 0. 已拍板决策

| # | 决策 | 结论 | 确认原文 |
|---|---|---|---|
| D1 | 清单表怎么放 | **标签页切换**：中栏在「分镜墙 / 清单表」之间切 | 「本来要按标签页切换的方案来」 |
| D2 | A/B 两版怎么存 | **项目内切换**：同一项目、同一 shots_json，用 `version` 字段区分 | 「项目内切换」 |
| D3 | 完播率/收藏率 | **落库**：新建 `ab_metrics` 表 | 「落库」 |
| D4 | 界面来源 | **改造现有 Bee Studio，不新建页面** | 「我们这个已经有界面了…用我们原来的界面来改就行了」 |

基线截图：`harness/requirements/REQ-20261127-03/visual/shot/bee-studio-default-1440x900.png`（1440×900，现行四区布局）。

## 1. 现状骨架（改造只动这些位置）

```text
┌ topbar：视频工作台 / 图片工坊 / 工作流 / 视频超分 / 首页
├ 左栏 projects-list ──┬ 中栏 main-center ────────────────┬ 右栏 inspector ────────┐
│ 项目卡(.project-card)│ toolbar：标题 + 状态 + 导出       │ 成本预估               │
│ 标题/状态/5 镜/时长  │ pipeline：写剧本›导入›配音›出片   │ seg：镜头/素材/历史/设置│
│                      │ storyboard-wall（2 列镜头卡）      │ 镜头 pane：Prompt/音色 │
│                      │                                   │ /情绪标签              │
├──────────────────────┴───────────────────────────────────┴────────────────────────┤
└ footer timeline：视频轨 / 对白轨 / BGM轨 / 字幕轨 + 播放 + 合成导出
```

对应源码：左栏 `web/bee-studio.html:1304`、toolbar `:1309-1314`、pipeline `:1316-1336`、分镜墙 `:1338`、右栏分段 `:1374-1379`、镜头 pane `:1443-1470`、时间轴 `:1476-1501`；卡片与分段样式 `:328-360`、`:1196-1210`。

## 2. 改造后布局（在现有骨架上加，不换骨架）

```text
┌ topbar（不动）
├ 左栏（不动）│ 中栏 toolbar：标题 + 状态 + [A版|B版] + 平台预设 + 导出
│             │ pipeline（不动）
│             │ [ 分镜墙 | 清单表 ]  ← 新增分段，复用 .insp-seg/.seg-btn
│             │ 分镜墙：原镜头卡（加首帧角标/自检进度/优先级）
│             │ 清单表：# / 起-止 / 画面 / 配音 / 语气 / 大字 / 心色 / 首帧 / 自检 / 出片
│             │ 底部：▣ 按序出片（新增在 timeline 操作区）
├ 右栏：镜头 pane 内追加 3 块（大字 / 自检 / 首帧审片）
│      历史 pane 内追加 1 块（发布清单 + A/B 指标）
└ footer timeline（不动，标题轨读 caption）
```

**新增元素一律复用现有 class**：分段用 `.insp-seg`+`.seg-btn`，字段用 `.editor-field`，卡片用 `.shot-card`，弹层用现有 `.modal-overlay`。不引入新组件库、不改 `tokens.css` 变量。

## 3. 逐区块改造映射

| 区块 | 改什么 | 位置 | 复用什么 | 状态覆盖 |
|---|---|---|---|---|
| 中栏分段 | 新增「分镜墙 / 清单表」切换 | toolbar 下方，pipeline 之后 | `.insp-seg` / `.seg-btn` / `data-pane` | 记住上次选择；空项目两视图都显示空态 |
| 清单表 | 10 列表格，行内可编辑起止秒、大字、心色、优先级 | 中栏 | 原生 table + 现有表单控件 | 默认/空/编辑中/保存中/保存失败 |
| 镜头卡 | 角标：首帧状态、自检 3/5、优先级；大字节选预览 | 分镜墙 | `.shot-card` 现有结构 | 待审/通过/打回/未自检 |
| 版本切换 | A版/B版 两段 + 「复制到另一版」 | toolbar | `.seg-btn` | 单版存在/双版存在/正在切换 |
| 平台预设 | 按钮开弹层，勾选 16:9、1080p、30fps、无 BGM 等 | toolbar 右侧 | `.modal-overlay` | 已套用/被手改失效/本地档降级提示 |
| 大字规格 | 输入框 + 12 字计数 + 一键拆行 | 右栏镜头 pane | `.editor-field` | 合规/超限/空 |
| 逐镜自检 | 列表 + 勾选，全勾才允许标记完成 | 右栏镜头 pane 底部 | `.editor-field` | 空清单/进行中/全部通过 |
| 首帧审片 | 三态按钮 + 候选并排对比弹层 | 镜头 pane + 弹层 | `.modal-overlay` | 待审/通过/打回/生成失败 |
| 按序出片 | 按 priority 排序提交，结束汇总 | timeline 操作区 | 现有按钮样式 | 排队/执行/部分失败/全成功 |
| 发布与指标 | 发布清单勾选 + 两版指标录入与差值 | 右栏历史 pane 内 | `.inspector-section` | 未发布/已发布/只录一版/数据缺失 |

## 4. 数据模型

### 4.1 shots_json 每镜新增键（可缺省）

| 键 | 类型 | 默认 | 说明 |
|---|---|---|---|
| `version` | "A" / "B" | "A" | 所属版本，老数据按 A 兜底 |
| `start_sec` | number | 自动累加 | 起始秒，保存时由前序 duration 重算 |
| `end_sec` | number | 自动累加 | 结束秒 |
| `caption` | string | "" | 屏幕大字，单行不超过 12 字 |
| `emotion_color` | string | "中性" | 暗红/琥珀/金黄/中性 |
| `checklist` | array | [] | 元素 `{text, done}` |
| `first_frame_status` | string | "pending" | pending/approved/rejected |
| `first_frame_url` | string | "" | 已通过或待审的首帧 |
| `priority` | number | 0 | 越小越先出片 |

### 4.2 新表（落库，D3）

```sql
CREATE TABLE IF NOT EXISTS ab_metrics (
  project_id TEXT NOT NULL,
  version    TEXT NOT NULL,          -- A / B
  day        TEXT NOT NULL,          -- YYYY-MM-DD
  completion_3s REAL DEFAULT 0,      -- 3 秒完播率 0~1
  favorite_rate REAL DEFAULT 0,      -- 收藏率 0~1
  views      INTEGER DEFAULT 0,
  updated_at TEXT NOT NULL,
  PRIMARY KEY (project_id, version, day)
);
```

建表位置跟随 `api/router.py:37` 的 `_db_init()`（与 `video_jobs`、`export_jobs`、`scripts` 同库 `data/bee_tasks.db`，WAL 模式）。

### 4.3 端点

| 方法 | 路径 | 用途 |
|---|---|---|
| GET | `/api/bee/metrics/{project_id}` | 读两版指标序列 |
| POST | `/api/bee/metrics/{project_id}` | 录一条 `{version, day, completion_3s, favorite_rate, views}`，同日覆盖 |
| GET | `/api/bee/captions/{project_id}?fmt=srt|vtt` | 由清单生成字幕文本，不落临时文件 |

## 5. 对标功能映射（把竞品能力落到我们的界面）

| 竞品能力 | 来源 | 我们的落点 | 取舍 |
|---|---|---|---|
| 逐镜检查人物/台词/动作/景别/场景/节奏 | https://jimeng.jianying.com/tutorials/drama-studio/product-manual | 清单表 10 列 | 只做文档要求的列，不加景别枚举 |
| 故事板逐镜指定时长/镜头大小/视角/运动 | https://ir.kuaishou.com/zh-hans/news-releases/news-release-details/keling30xiliemoxingquanmianshangxian | 起止秒 + 平台预设 | 运镜只做全局预设，不做逐镜 |
| 首帧先行、参考图并排比对 | https://domer.io/blog/ai-video-character-consistency-multi-image-workflow-912361e8 | 首帧三态 + 对比弹层 | 采纳 |
| 逐项审批 / 打回 | https://boords.com/blog/storyboard-approval-checklist | 逐镜自检 + 首帧打回 | 采纳，不做外链审批 |
| 检查项 / 通过条件 / 常见失败三列 | https://oakgen.ai/blog/ai-storyboard-workflow-script-to-video | 自检项文案可带通过条件 | 采纳 |
| 下三分之一/字幕模板 | https://www.capcut.com/explore/lower-thirds-template?templateType=video | 大字规格校验 + 字幕轨 | 只固定一条规格 |
| 自定义时长与多镜头节奏 | https://kling.ai/blog/kling-3-15s-video-narrative-control-duration | 目标总时长 + 单镜上限 + A/B 版本 | 采纳 |
| 板即拍摄顺序 | https://storybrdr.com/ | 优先级 + 按序出片 | 采纳 |
| 镜头表字段回落到表格 | https://boords.com/compare/boords-vs-studiobinder | 清单表 + 字幕/发布导出 | 不做到通告单 |

## 6. 交互状态（设计验收口径）

| 功能 | 默认 | 空 | 加载 | 失败 | 成功 |
|---|---|---|---|---|---|
| 清单表 | 显示当前版本所有镜 | 0 镜：给「AI 生成剧本」「手动加镜」 | 骨架行 | 读取失败可重试，保留本地编辑 | 保存中→已保存 |
| 首帧审片 | 待审 | 无首帧：禁用通过 | 生成中占位 | 生成失败可重试 | 通过→出片按钮解锁 |
| 自检 | 已填项可勾 | 空清单：提示「从右侧添加」 | — | — | 全勾→镜头完成 |
| A/B 版本 | A 版 | 只有 A：B 显示「复制当前版」 | 切换中 | 切换失败回退到原版 | 两版可分别保存 |
| 指标 | 未录入 | 空表提示录第一组 | — | 非数字拒绝并提示 | 两版并排显示差值 |

## 7. 开发切片（顺序即依赖）

| 切片 | 内容 | 文件 | 验收 |
|---|---|---|---|
| A | 中栏分段 + 清单表 + 起止重算 | `web/bee-studio.html` | AC-01 |
| B | 首帧三态 + 对比弹层 + 出片闸门 | 同上 | AC-02 |
| C | 逐镜自检 + 完成判据 | 同上 | AC-03 |
| D | 大字计数/拆行 + 字幕端点 | 同上 + `api/router.py` | AC-04 |
| E | A/B 版本切换 + 复制 + 平台预设 | 同上 | AC-05/06 |
| F | 优先级/按序出片 + 发布清单 + 指标表与端点 | 同上 + `api/router.py` | AC-07/08 |

## 8. 影响面

- 调用方：Bee Studio 项目工作区、批量出片、导出入口
- 共享状态：`shots_json` 扩键；`bee_tasks.db` 新增 `ab_metrics` 表；不影响 BreezeTTS 制声台
- 兼容性：老项目缺键按默认值；新表用 `CREATE TABLE IF NOT EXISTS`，无需迁移

## 9. 风险与回退

| 风险 | 表现 | 应对 |
|---|---|---|
| 中栏加分段后分镜墙变矮 | 4 卡以上要滚动 | 分段做单行 36px，分镜墙沿用现有滚动 |
| A/B 同项目导致数据翻倍 | 12 行镜头 | 清单默认只显示当前版；复制版按需创建 |
| 指标表与脚本表同库 | 写竞争 | 复用 `_db_lock`，PK 防重复 |
| 改造范围大 | 一次改太多 | 按 A~F 切片，每片单独验收 |

回退：所有新增 UI 由同一开关常量控制；关闭后回到原分镜墙 + 原镜头 pane，新字段留在 shots_json 不影响旧逻辑。

## 10. 不做什么

- 不做外链客户审批、权限与多人协作
- 不做逐镜运镜枚举与尾帧控制（本地档能力不支持）
- 不做剪映级多轨剪辑、BGM 编排
- 不做平台自动发布与账号运营
- 不新建独立页面、不引入前端框架
