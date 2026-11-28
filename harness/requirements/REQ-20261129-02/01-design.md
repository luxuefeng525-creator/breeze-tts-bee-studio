---
req_id: REQ-20261129-02
stage: design
status: active
owner: 峰哥
updated: 2026-11-29
---

# 方案设计：影视级短剧生产工作台

> G1 已于 2026-11-29 03:36 由峰哥确认：全部一起做；先不做口型；现有工作台内扩展；群演只做群体描述，不锁脸。

## 1. 现状

- 相关入口：`web/bee-studio.html:1451-1569` 三栏工作台与素材页；`api/router.py:81-90` 的 `scripts` 表；`api/router.py:185-198` 的 `roles.json` 角色读取。
- 现有数据流：BreezeTTS 剧本 `scenes + lines` 在前端被拍扁成 `shots`（`web/bee-studio.html:4882-4899`），再以 `shots_json` 落库。
- 现有同类实现：角色资产已存在（`roles.json` + `ref_image` + `voice_id`），可作为场景/道具/群演资产的复用模式。

## 2. 方案

| 方案 | 做法 | 优点 | 代价 | 结论 |
|---|---|---|---|---|
| A | 在现有 Bee Studio 内扩展：新增场次/场景/道具/群演资产与镜头关联，UI 加场次树与场记板 | 现有六步流水线、镜头墙、清单表、导出链路全部保留；风险可控 | 左侧栏会变挤，需要重排信息层级 | **选用** |
| B | 重做一套新工作台 | 信息架构最彻底 | 已验收的镜头/首帧/配音/导出都要迁移，回归面巨大 | 否决 |
| C | 只加多角色同镜，不做场次/场景/道具 | 改动最小 | 解决不了「按场组织」和资产一致性 | 否决 |

选定：A。理由：峰哥明确要求「现有工作台内扩展」，且现有导出/首帧/配音链路已稳定，重做会把已验证的能力重新冒险。

## 3. 模块与改动点

| 文件/模块 | 改动 | 原因 |
|---|---|---|
| `web/bee-studio.html` | 左侧加场次树与资产库分组；右侧加场记板、角色槽位、道具槽位、群演组；流水线加「分场·资产」 | R-01~R-08 |
| `api/router.py` | 新增场次/场景/道具/群演资产读写；扩展 shots 载荷；生成接口拼多资产 | R-01~R-05、R-10 |
| `api/providers/comfyui.py` | 生成 prompt 拼接资产描述；本地单参考图降级提示 | R-10 |
| `video_pipeline/ffmpeg_export.py` | 不改音画处理，只在返回里补「音画=时长对齐」说明 | R-07 |
| `data/assets.json`（新增） | 场景/道具/群演资产；角色继续用 `roles.json` | R-02/R-04/R-05 |
| `data/refs/`（沿用） | 资产参考图 | R-02/R-05 |

## 4. 接口与数据结构

### 4.1 资产模型

```text
asset = {
  id: "scene_xxx" | "prop_xxx" | "extra_xxx",
  type: "scene" | "prop" | "extra",
  project_id: "proj-xxx",
  name: "深夜便利店",
  description: "暖黄灯、货架、玻璃门",
  lock_sentence: "同一间便利店，暖黄灯，货架在左，玻璃门在右",
  ref_image: "/api/refs/xxx.png" | "",
  meta: { location: "便利店室内", time_of_day: "夜", interior: true, headcount: 6 }
}
```

### 4.2 镜头扩展字段

```text
shot 新增（保留旧 role_id 兼容）：
  scene_id: "scene_xxx" | null
  role_slots: [
    { role_id: "r_xxx", role_type: "lead" | "support" | "extra_group", look_id: "look_xxx" | null }
  ]
  prop_ids: ["prop_xxx"]
  extra_ids: ["extra_xxx"]
```

### 4.3 接口

```text
GET    /api/bee/scenes/{project_id}                 场次列表
POST   /api/bee/scenes/{project_id}                 新建场次
PUT    /api/bee/scenes/{project_id}/{scene_id}      改场次
DELETE /api/bee/scenes/{project_id}/{scene_id}      删场次（镜头回落到场次 1）

GET    /api/bee/assets/{project_id}?type=scene|prop|extra
POST   /api/bee/assets/{project_id}                 新建资产
PUT    /api/bee/assets/{project_id}/{asset_id}      改资产
DELETE /api/bee/assets/{project_id}/{asset_id}      删资产（提示影响镜头数）

POST   /api/bee/script/{pid}/shots                  扩展载荷：scene_id / role_slots / prop_ids / extra_ids
POST   /api/bee/first-frame/{pid}                   增加 scene/prop/extra 描述拼接
POST   /api/video/generate                          增加 scene/prop/extra 描述拼接
```

### 4.4 兼容与迁移

- 读回：`scene_id` 缺失时归到「场次 1」；`role_slots` 缺失时用旧 `role_id` 生成一个 `lead` 槽位；`prop_ids/extra_ids` 缺失按空数组。
- 保存：继续写旧 `role_id`（取第一个槽位），保证旧前端/旧导出仍可读。
- 存储：`scripts.shots_json` 扩展，不新建 shots 表；新增 `data/assets.json` 存场景/道具/群演。

## 5. 权限与边界

- 谁能触发：本机单用户；资产与镜头同权限。
- 越权处理：参考图上传沿用 `consent=1` 与路径安全校验（`api/router.py:245`）。
- 只读边界：不连接远程服务；云端生成仍走已有 provider key。
- 显存边界：本地只允许 1 张角色参考图；多角色/多道具用文字描述并在界面提示。

## 6. 影响面

- 调用方：Bee Studio 前端（`web/bee-studio.html`）、剧本导入链路、首帧/画面生成链路、导出链路。
- 共享状态：`scripts` 表 `shots_json`、`roles.json`、新增 `assets.json`、`data/refs/` 参考图。
- 兼容性：旧项目自动补「场次 1」与首个角色槽位；保留 `role_id` 作为兼容字段。

## 7. 回退思路

- 回退触发条件：新资产字段导致旧项目读不回、或生成链路 500 连续出现。
- 回退步骤：
  1. 关闭前端「场次/资产」入口，按旧 `role_id` 渲染。
  2. 保留 `assets.json` 不删，镜头回落到 `role_id`。
  3. 用 `scripts.shots_json` 旧字段继续运行；资产数据等修复后再启用。

## 8. 未决问题

| 问题 | 影响 | 待定方 |
|---|---|---|
| 场景参考图是否也走 IP-Adapter | 影响场景一致性强度 | 方案阶段用 A/B 截图验证，峰哥看效果定 |
| 多角色同镜时本地只取 1 张参考图，取谁 | 影响同框主次 | 默认取第一个 `lead`，界面可拖动排序 |
| 群演组是否需要单独音色 | 影响群杂声 | 默认不配，后续按需 |

## 9. UI 信息架构

### 9.1 设计北极星与约束卡

- 北极星：让第一次拍短剧的人，在 10 分钟内看清「先建资产 → 再排场次 → 再逐镜生成」。
- 栅格：沿用现有 8px；字阶、颜色、圆角全部走 `shared/tokens.css`，不新增第二套视觉。
- 布局：左 280px 场次/资产，中自适应，右 340px 场记板；1440×900 下三栏不横向滚动。
- 明确禁止：不新增渐变标题、不做双层网格背景、资产卡不加无意义动效、场次树不加入场 stagger。

### 9.2 左侧：项目 → 场次树 → 资产库

```text
项目
├─ 深夜便利店的未知来客
│  ├─ 场次 1 · 便利店 · 夜 · 内景   5 镜
│  ├─ 场次 2 · 街道 · 夜 · 外景     3 镜
│  └─ + 新建场次
└─ 资产库
   ├─ 角色（主/配/群演组）
   ├─ 场景
   ├─ 道具
   └─ 群演组
```

- 默认态：第一个场次展开，当前镜头高亮。
- 空态：「还没有场次，导入剧本自动拆场」+「新建场次」。
- 加载：场次骨架 3 行。
- 失败：「场次读取失败，重试」。
- 成功：场次显示镜头数与已出片数。

### 9.3 中栏：场次看板 / 镜头墙 / 清单表

- 新增分段「场次看板」：按场次分组显示镜头卡，组头显示场次号、地点、日夜、内外景、镜头数。
- 现有「镜头墙」「清单表」保留；清单表新增「场次」「角色槽位」「道具」「连续性」列。
- 连续性警告用行内小标签，不弹窗打断。

### 9.4 右侧：场记板

```text
场记板
  场次：场次 1 · 便利店 · 夜 · 内景
  镜号：3 / 5
  时长：4.0s
  角色槽位：[主角·小蜜 ×] [配角·蜂王 ×] [+ 添加角色]
  群演组：[背景顾客 × 6 人 ×] [+ 添加群演]
  道具：[手机 ×] [红信封 ×] [+ 添加道具]
  画面描述：…
  首帧：…
  配音：…（音画说明：时长对齐，不提供口型同步）
  画面大字：…
  自检：…
```

### 9.5 流水线（7 步）

`剧本 → 分场·资产 → 定妆·首帧 → 配音 → 画面 → 画面大字 → 导出成片`

- 「分场·资产」是新增步骤，点它直接展开左侧场次树与资产库。
- 非当前步只显示名称，隐藏副标题，避免中栏挤爆。
- 1440×900 下必须无横向裁剪；实现后用截图与 `scrollWidth == clientWidth` 验证。

### 9.6 音画说明

- 在「音画时长」旁加一个「?」入口，点开说明：
  - 我们做：配音时长 vs 镜头时长对照、导出 `atempo` 对齐、环境音混入、ffmpeg 合流。
  - 我们不做：口型同步。本地 Wan2.2 只吃文字+图片，不吃音频。
  - 后续可选：Wav2Lip / LatentSync，但 LatentSync 1.6 约 18GB 显存，本机 8GB 不满足。

### 9.7 原型与截图

- 原型：`harness/requirements/REQ-20261129-02/visual/prototype.html`
- 冻结截图：`harness/requirements/REQ-20261129-02/visual/prototype-1440x900.png`
- 说明：静态原型，用于确认信息架构与视觉方向；交互与真实数据在实现阶段接入。

## 10. 切片拆解

| 切片 | 文件归属 | 路由 / 入口 | 函数 / 模块 | 数据表 / 字段 | 验收方式 | 清理项 |
|---|---|---|---|---|---|---|
| 1 场次实体与迁移 | `web/bee-studio.html`、`api/router.py` | `GET/POST /api/bee/scenes/{pid}` | `loadScenes/renderSceneTree/migrateLegacyShots` | `scripts.shots_json.scene_id` | AC-01、AC-09 | 临时迁移脚本 |
| 2 场景资产 | `api/router.py`、`web/bee-studio.html` | `GET/POST/PUT/DELETE /api/bee/assets/{pid}?type=scene` | `renderSceneAssets/bindSceneToShot` | `data/assets.json` | AC-02 | 测试资产 |
| 3 多角色槽位 | `web/bee-studio.html`、`api/router.py` | shots 载荷 `role_slots` | `renderRoleSlots/addRoleSlot/removeRoleSlot` | `role_slots[]` | AC-03 | 测试槽位 |
| 4 群演组 | `api/router.py`、`web/bee-studio.html` | `type=extra` | `renderExtraGroups/bindExtraToShot` | `extra_ids[]` | AC-04 | 测试群演 |
| 5 道具与连续性 | `api/router.py`、`web/bee-studio.html` | `type=prop` | `renderProps/checkContinuity` | `prop_ids[]` | AC-05、AC-06 | 测试道具 |
| 6 场次树/资产库/场记板 UI | `web/bee-studio.html` | 左侧与右侧 | `renderSceneTree/renderSlate` | 无新增 | AC-08 | 截图 |
| 7 生成链路多资产 + 音画说明 | `api/providers/comfyui.py`、`web/bee-studio.html` | `/api/bee/first-frame`、`/api/video/generate` | `buildShotPrompt` 扩展、`renderAvSync` 说明 | 无新增 | AC-07、AC-10 | 无 |
| 8 造型版本 | `api/router.py`、`web/bee-studio.html` | `role.looks[]` | `renderLooks/selectLook` | `role_slots[].look_id` | AC-11 | 测试造型 |

- 同一文件被多个切片声明时按 1→8 串行修改，不并发改同一文件。
- 每个切片单独跑一次语法检查 + 受影响测试，再进入下一片。
