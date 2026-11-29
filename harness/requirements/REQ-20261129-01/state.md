---
req_id: REQ-20261129-01
stage: done
status: active
owner: 峰哥
updated: 2026-11-30
size: L2
entry: /harness init
hits: ["verify-and-stop", "finesse-brief", "ui-design"]
---

# 状态

## 1. 当前进度

> 只记工作项，不复述门禁结论。门禁唯一来源是 §4 门禁记录；本节不要写 `- [ ] G1 门禁` 这类门禁勾选，否则同一状态两处表示必然漂移。

- [x] 需求卡（00）八条 R + 三处对标已完成（13 个来源）
- [x] 方案（01）选 A：现有 Bee Studio 内加清单表主视图
- [x] 设计稿（01）：沿用现有界面改造，三处决策已落文档
- [x] 切片 A：中栏分段 + 清单表 + 起止重算（AC-01 PASS，含截图与落库验证）
- [x] 切片 B：首帧审片闸门（AC-02 PASS，含弹层截图与三态验证）
- [x] 切片 C：逐镜自检（AC-03 PASS；全量套件本轮挂起，待补跑）
- [x] 首屏空白修复：接口 N+1 消除（9124ms→21ms）+ 初始化解耦
- [x] 切片 D：屏幕大字 + 12 字校验 + 一键拆行 + SRT/VTT 导出（AC-04 PASS）
- [x] 切片 E：A/B 版本切换/复制 + 平台预设 + 入口可见性修复（目标 18/25s 与砍段未做）
- [x] 切片 F：按序出片（priority）+ 发布清单与指标（ab_metrics）+ 字幕下载（AC-07/AC-08 PASS）
- [x] 多角色缺口：每镜一个主角色锁脸 + 角色默认音色一键采用 + 音画时长对照（AC-07 PASS）
- [x] R-05 目标总时长（18/25/自定义，按版本各存）+ 入片隐藏 + 自动重排 + 均分/砍尾（AC-05 PASS）
- [x] 成片时长口径修正：0.5s 粒度截取，生成按 ≥ 目标档位出原片再截
- [x] G-01 首帧静帧生成（接口 + 界面；真实出图 55.8s 验证）
- [x] G-02 导出 1080p/30fps 透传（真实导出 ffprobe 验证）
- [x] G-03 片段间 0.3s 淡入淡出
- [x] G-04 字幕烧录改 ASS（上 1/3、白字深描边、≤12 字折行），烧录用大字而非 prompt
- [x] G-09 A/B 指标 B−A 差值
- [x] IP-Adapter 锁脸链路验证（真实定妆图 + 临时角色，note 确认走 IP-Adapter）
- [x] 人物一致性：首帧锚点出片（审过静帧优先于角色参考图）+ 纯文本首帧可审
- [x] 首尾连续：出片后自动取末帧，下一镜一键「接上一镜末帧」作首帧
- [x] G-05 配音语速（1.0/0.9/0.85x，导出 atempo 变速不变调）
- [x] G-07 环境音铺底（-30dB 布朗噪声，全片一条，可开关）
- [x] 角色定妆图入库：`r_dd60194e`「小蜜蜂 V2 定妆（AI 草稿·待替换）」+ 参考图 + 授权时间
- [x] 项目级角色锁定句 + 统一负面词（出图/出片共用，本地工作流负面词可覆盖，带去重）
- [x] 附带修复：`/api/videos/` 导出一律黑屏（媒体路径映射缺口）
- [x] 界面流水线重做：六步进度 + 「下一步」单一动作 + 定妆图上传入口（镜头面板 / 角色库）
- [x] P0 可用性：自动命名改 project.name、角色卡改名/换图/删除、镜头卡①配音②画面、下拉分组与同名序号（02-test §16）
- [x] P1 术语统一（02-test §17）：镜头/定妆图/首帧/画面描述/画面/画面大字/配音/生成画面/导出成片，1440×900 六步无裁剪
- [x] P2 角色库搜索 / 批量删除 / 新建角色（2026-11-29，真实浏览器验收，测试角色已清理）
- [x] G-06/G-08/G-10（2026-11-29）：运镜/动态强度标「仅记录」、心色标「人工检查提示」、fidelity 记录 high 并标「本地不支持」
- [x] 收口-全量回归：`pytest -q` → 703 passed / 32 deselected（145.39s）
- [x] 收口-G2 材料：AC-01~09 均有结论与证据；覆盖值 A版18秒/B版25秒均有证据
- [x] G2 门禁：峰哥 2026-11-29 16:55 确认，同意进入 G3 审查
- [x] G3 审查（独立只读子代理）：10 项（致命 6 / 建议 4），已写入 03-review.md
- [x] G3 审查修复：RV-01~RV-10 全部修复，新增 5 条回归契约（见 02-test §22）
- [x] V 视觉验收准备：包内矩阵 5 张截图 + 冻结参考 + RV-07/08 浏览器复核（见 02-test §23）
- [x] G4 发布门禁：峰哥 2026-11-29 18:14 确认，需求收口
- [x] 收口后修复：报错「详情」折叠 + 视频统一 Wan2.2 5B + 真实出片 587 秒（见 02-test §25）
- [x] 收口后增强：进度条进镜头预览（真实采样步数）+ PyTorch cu130（见 02-test §26）
- [x] 收口后改造「看得懂」：全局任务条 + 三步上手；修复 `</script>` 字面量截断导致绑定从未执行（见 02-test §27）
- [x] 收口后再改：删除顶部状态条，进度只长在镜头卡图片区；刷新后按 job.project_id/shot_id 接回原卡（见 02-test §28）
- [x] 连带修复：轮询预算到期先查 ComfyUI 队列，还在跑就续等，不再误判 failed；两条被误判的任务已救回（见 02-test §28.1）
- [x] 收口后再改：选中项目持久化 + 项目删除（含二次确认与残留清理）+ 左栏资产库折叠（见 02-test §29）
- [x] 下一批界面收敛：项目搜索（>8 个项目出现）+ 右栏次要字段收进「更多设置」（见 02-test §30）
- [x] 流水线：场景资产改为可跳过，不再卡在第 2 步（见 02-test §31）
- [x] 顶栏分组：导出成片改主按钮，低频操作收进「更多 ▾」（见 02-test §32）
- [x] 镜头卡出片一行化 + 资产提示「没有可以不建」+ 导出落地页（见 02-test §33）
- [x] 镜头卡重新生成保护：生成中按钮禁用 + 预览区「停止生成」（ComfyUI 删队列/interrupt，轮询退出）（见 02-test §34）
- [x] 真实 ComfyUI 中断验证：interrupt 生效 + 修复「已取消」被 execution_error 覆盖 + 中断后仍能出片（见 02-test §35）
- [x] 镜头卡建议 1：预览区上移到 prompt 之前，prompt 默认折两行、点击展开编辑（见 02-test §36）
- [x] 镜头墙一屏三张：列宽下限降到 240px（1440 三列）+ 预览压到 96px + 进度层同步压矮（见 02-test §37）
- [x] 列宽回退 280px：保留预览 96px 与卡片密度，1440 回到两列、卡片 288px（见 02-test §38）
- [x] 采样中中断验证：step 6/20 打断，8s 清队列、history 记 execution_interrupted、无半截产物（见 02-test §39）
- [x] 停止文案分两段：先「正在停止 · 等当前采样步结束」，ComfyUI 队列真清空后才「已停止」并解锁（见 02-test §40）
- [x] 读取 ComfyUI 显存占用：vram_state() + poll.gpu + 停止中显示「显存 x/y GB」，超时兜底不再谎报已停止（见 02-test §41）
- [x] 后续批次收口（2026-11-30）：`cf3efc4..41e532b` 共 17 个提交，接口只加字段、无库结构变更；验证与清理见 02-test §25~§41，发布材料见 04-release §7

## 2. 阻塞

| 阻塞项 | 等什么 | 谁能解 | 记录时间 |
|---|---|---|---|
| 无 | — | — | — |

## 3. 已验证

| 项 | 方法 | 结果 | 证据 |
|---|---|---|---|
| 需求门禁 | `harness.mjs gate REQ-20261129-01 --stage G1` | 待复跑 | harness/requirements/REQ-20261129-01/ |
| P2 角色库 | 浏览器实测搜索 / 新建 / 批量删除 | PASS（搜索 14/65；测试角色创建后删除；roles.json 无残留） | `visual/p2-role-search-1440x900.png`、`visual/p2-role-batch-1440x900.png` |
| P2 响应式 | 1440/768/375 三视口 | PASS（三视口 body 无横向溢出） | `visual/p2-shots/` |
| P2 UI 门禁 | `ui-gate.mjs --css web/bee-studio.html --shots visual/p2-shots` | 截图证据/字阶 PASS；对比度 FAIL 16 处为既有样式，非 P2 新增 | 02-test §18.3 |
| G-06/G-08/G-10 | 平台预设参数表 + 清单表心色说明，真实浏览器验证 | PASS（运镜/动态强度「仅记录」、fidelity「本地不支持」、心色「仅提示」） | `visual/g06-g10-platform-params-1440x900.png`、`visual/g08-emotion-hint-1440x900.png` |
| 收口全量回归 | `pytest -q` | PASS（703 passed / 32 deselected / 145.39s） | 02-test §21 |
| G3 修复回归 | `pytest -q`（修复后） | PASS（708 passed / 32 deselected） | 02-test §22 |
| G3 修复契约 | `pytest` 4 个契约文件 | PASS（34 passed） | 02-test §22 |
| G3 内联 JS 语法 | `node vm.Script` 检查 `web/bee-studio.html` | PASS（退出码 0） | 02-test §22 |
| 收口后修复 | 全量 `pytest -q` | PASS（711 passed / 32 deselected） | 02-test §25 |
| Wan2.2 真实出片 | `POST /api/video/generate` + 轮询 | PASS（587 秒，832×480 / 24fps / 5.04s） | 02-test §25 |
| 报错详情折叠 | 真实浏览器注入长错误 | PASS（主行人话 + 详情 258 字折叠） | `visual/fix-toast-detail-*.png` |
| 出片进度条 | 真实出片轮询 + 浏览器截图 | PASS（sampling 2→20/20；进度条在预览区） | 02-test §26、`visual/gen-progress-in-preview-1440x900.png` |
| PyTorch cu130 | venv313 安装并实测出片 | 完成（`cuda 13.0`；5 秒 579s，速度无实质提升） | 02-test §26 |
| 全局任务条 | 真实浏览器，2 个 running 任务 | PASS（`#genBar` 可见，文案「2 个任务 · 采样完成 · 正在编码」，填充 100%） | 02-test §27、`visual/understandable-ui/genbar-1440x900.png` |
| 三步上手 | 清 seen 后 reload / 点按钮 / 点知道了 | PASS（自动弹、按钮开、关闭写 `bee-howto-seen`） | 02-test §27、`visual/understandable-ui/howto-and-genbar-1440x900.png` |
| 内联脚本截断回归 | `pytest tests/test_shot_sheet_contract.py -q` | PASS（26 passed，含 `test_inline_script_has_no_premature_closing_tag`） | 02-test §27 |
| 全量回归（本轮） | `pytest -q` | PASS（716 passed / 32 deselected / 435.52s） | 02-test §27 |
| 进度移回卡片 | 临时 running 任务 + 刷新 | PASS（图片区内出现进度条；`#genBar` 已移除） | 02-test §28、`visual/understandable-ui/progress-in-card-1440x900.png` |
| 任务归属落库 | `test_video_job_keeps_shot_binding` | PASS（project_id/shot_id 通读，整行写回不覆盖） | 02-test §28 |
| 全量回归（§28 后） | `pytest -q` | PASS（717 passed / 32 deselected / 196.27s） | 02-test §28 |
| 预算不再误判 | `test_poll_timeout_extends_while_still_in_comfy_queue` | PASS（队列还在 → 续跑；队列空了才判超时） | 02-test §28.1 |
| 真实任务进度在卡内 | 刷新 + 切项目（c5f8cac2 实跑中） | PASS（「执行中… · 已用 66:45」显示在图片区；顶部无状态条） | `visual/understandable-ui/progress-in-card-live-1440x900.png` |
| 全量回归（§28.1 后） | `pytest -q` | PASS（718 passed / 32 deselected / 185.73s） | 02-test §28.1 |
| 出片停止链路 | 真实 ComfyUI interrupt（loading / sampling 各一次） | PASS（8s 内队列清空；`execution_interrupted`；无半截产物） | 02-test §35、§39 |
| 停止文案与显存 | 真实浏览器 + 注入式文案验证 | PASS（正在停止 → 已停止；显存 7.0/7.9 GB；超时分支不再谎报） | 02-test §40、§41、`visual/understandable-ui/cancel-stopping-1440x900.png` |
| 全量收口回归 | `pytest -q` | PASS（733 passed / 32 deselected / 60.84s） | 02-test §41 |
| G4 门禁复跑 | `harness.mjs gate REQ-20261129-01 --stage G4` | PASS（exit 0，5 项全 PASS） | 本轮命令输出 |
| 项目删除 | `DELETE /api/bee/script/{pid}` + 浏览器点 🗑 | PASS（行与资产清空、无残留、再删 404；当前项目不变） | 02-test §29 |
| 选中项目持久化 | 设当前项目后刷新 | PASS（仍是原项目，不跳回最新） | 02-test §29 |
| 左栏资产库折叠 | 真实浏览器统计可见项目卡 | PASS（2 张 → 6 张） | `visual/understandable-ui/left-sidebar-collapsed-assets-1440x900.png` |
| 全量回归（§29 后） | `pytest -q` | PASS（721 passed / 32 deselected / 161.28s） | 02-test §29 |
| 项目搜索 | 输入「便利店」/ Esc | PASS（2/33 → 33） | 02-test §30 |
| 右栏收敛 | 真实浏览器 DOM | PASS（6 个次要字段收进 `#inspMore`，默认收起，字段功能正常） | `visual/understandable-ui/right-panel-collapsed-1440x900.png` |
| 全量回归（§30 后） | `pytest -q` | PASS（721 passed / 32 deselected / 51.17s） | 02-test §30 |
| 流水线可跳过 | 真实浏览器（1 场 0 资产） | PASS（第 2 步 done，CTA 进入「定妆」，副文案「（可跳过）」） | `visual/understandable-ui/pipeline-skip-assets-1440x900.png` |
| 全量回归（§31 后） | `pytest -q` | PASS（721 passed / 32 deselected / 48.90s） | 02-test §31 |
| 顶栏分组 | 真实浏览器点击/空白/Esc 场景 | PASS（导出成片 primary；菜单开合、点条目执行、点空白收起；三视口无溢出） | `visual/understandable-ui/toolbar-grouped-1440x900.png` |
| 全量回归（§32 后） | `pytest -q` | PASS（722 passed / 32 deselected / 48.78s） | 02-test §32 |
| 镜头卡出片入口 | 真实浏览器 DOM | PASS（`② 生成画面 · 720p · 免费` + 齿轮；三层菜单已去掉） | `visual/understandable-ui/shot-card-generate-gear-1440x900.png` |
| 导出落地页 | 用真实 export_jobs 字段渲染 | PASS（路径/ZIP/时长/音轨/静音数正确；无 ZIP 时按钮隐藏；复制有兜底） | `visual/understandable-ui/export-done-modal-1440x900.png` |
| 全量回归（§33 后） | `pytest -q` | PASS（724 passed / 32 deselected / 49.37s） | 02-test §33 |
| 生成保护 + 取消 | 临时 running 任务 + 浏览器点击 | PASS（按钮 `⏳ 生成中…` 禁用；停止后恢复；服务端 failed/已取消；轮询退出） | `visual/understandable-ui/generating-protection-1440x900.png` |
| 全量回归（§34 后） | `pytest -q` | PASS（727 passed / 32 deselected / 49.73s） | 02-test §34 |

## 4. 门禁记录

> 每道门禁一行，格式固定，字段不可增删改名。缺字段、为空或写 `<TBD>` 一律判 FAIL。
> agent 只能写 `FAIL` / `BLOCKED` / `待确认`；写 `PASS` 必须同时有人的确认原文。

```text
G1: PASS | 确认人: 峰哥 | 时间: 2026-11-29 00:40 | 确认原文: "按这个文档需要功能来做前端界面的功能需求。你自己也要学会自己去对标功能需求。全网。"
G2: PASS | 确认人: 峰哥 | 时间: 2026-11-29 16:55 | 确认原文: "G2 确认：703 项全过，AC-01~09 均有证据，覆盖值 A 版 18 秒/B 版 25 秒已验证，同意进入 G3 审查。"
G3: PASS | 确认人: 峰哥 | 时间: 2026-11-29 17:35 | 确认原文: "确认 G3 通过，提交并推送"（门禁决策卡所选项）
V: PASS | 确认人: 峰哥 | 时间: 2026-11-29 18:09 | 确认原文: "确认 V 通过（推荐）"（门禁决策卡所选项） | 参考: visual/ref/ref-home-default-1440x900.png | 视口: 1440x900/768x1024/375x812 | 状态: default | 截图: visual/shot/ 5 张
G4: PASS | 确认人: 峰哥 | 时间: 2026-11-29 18:14 | 确认原文: "确认 G4 通过，提交并推送（推荐）"（门禁决策卡所选项）
```

追加记录（不覆盖历史）：

| 门禁 | 结论 | 触发动作 | 证据路径 |
|---|---|---|---|
| G1 | PASS | init + 人工确认 | 00-requirement.md §6 |
| G2 | PASS | 全量 703 passed + AC-01~09 证据 + 覆盖值验证，峰哥确认 | 02-test.md §21 |
| G3 | PASS | 审查 10 项全部修复 + 全量 708 passed + 回归契约 34 passed，峰哥确认 | 03-review.md §5、02-test.md §22 |
| V | PASS | 包内 visual/config.json 矩阵 5 张截图 + 冻结参考 + RV-07/08 浏览器复核，峰哥确认 | 02-test.md §23、visual/shot/ |
| G4 | PASS | 发布/回退/验收材料齐备 + V 已过，峰哥确认，本需求收口 | 04-release.md |

## 5. 未验证项

| 项 | 原因 | 影响 | 补验条件 |
|---|---|---|---|
| 新建角色后真实上传定妆图 | 本轮只验证新建/搜索/批量删除，上传沿用既有链路未实测 | 新角色出图锁脸未实测 | 用 PNG 在角色库上传后补 |

## 6. 下一步

1. 本需求已收口：G1/G2/G3/V/G4 全部 PASS；G4 后 17 个提交（`cf3efc4..41e532b`）已并入发布材料 `04-release.md` §7
2. 已知限制：ComfyUI `interrupt` 只在当前采样步结束才生效（720p 实测约 4.5 分钟），界面用「正在停止 + 显存占用」如实展示，不再提前报「已停止」
3. 唯一未验证项：真实 `角色三视图-正规版.png` 上传后的锁脸观感（等素材，不阻塞收口）
4. 发布后按 `04-release.md` §5 做 10 分钟监控

## 7. 交接摘要（可选）

- 上次执行到：P2 角色库三件套完成，真实浏览器验收，测试角色已清理
- 关键判断：320px 侧栏放不下「名字 + 5 个操作」，改成名字第一行、操作第二行；批量模式单行
- 接手注意：搜索是前端过滤；批量删除逐个 DELETE，删除后解绑本片 shots 的 roleId/roleSlots

## 8. 清理记录

> 只记本需求产生的清理；C 类永不自动删除。

| 路径 | 级别 | 依据 | 动作 | 时间 | 确认人 |
|---|---|---|---|---|---|
| P2 测试角色 `P2测试角色-*`（roles.json） | A | 补测造数，删除后 roles.json 回到 65 个、无残留 | 删除 | 2026-11-29 15:25 | 自动 |
| 中断验证任务 `4d41dffc…`/`469b4cf7…`/`2fddc08d…`（video_jobs）+ 2 个 mp4（`data/videos/`、`F:\ComfyUI-core\output\`） | A | 本轮真实中断验证造数；删除后该镜头任务数归 0，镜头 `video_url` 保持原值 `04065398….mp4` | 删除 | 2026-11-30 00:40 | 峰哥 |
| 采样中断验证任务 `038cedec…`（占卡 720p）/`b88e4772…`（本轮测试）（video_jobs） | A | 两条均 failed 且无产出文件；删除后记录数归 0 | 删除 | 2026-11-30 02:05 | 峰哥 |
| 停止文案验证任务 `1f8bf1e9…`/`3f69912b…`（video_jobs） | A | 两条均 failed、无产出文件；镜头 `video_url` 保持原值 | 删除 | 2026-11-30 02:24 | 峰哥 |

## 9. 自检记录

| 步骤 | 命令 | 退出码 | 证据路径 |
|---|---|---|---|
| 1 | `node vm.Script` 检查 `web/bee-studio.html` 内联脚本 | 0 | 本轮命令 |
| 2 | `pytest tests/test_role_library_contract.py tests/test_shot_sheet_contract.py tests/test_role_ref_upload.py tests/test_ui_contract.py -q` | 0 | 34 passed |
| 3 | 浏览器实测：搜索 / 新建 / 批量删除 | 0 | `visual/p2-role-search-1440x900.png`、`visual/p2-role-batch-1440x900.png` |
| 4 | `pytest tests/test_shot_sheet_contract.py tests/test_role_library_contract.py tests/test_script_list_perf.py tests/test_ui_contract.py -q`（G3 修复后） | 0 | 34 passed |
| 5 | `node vm.Script` 检查 `web/bee-studio.html`（G3 修复后） | 0 | 内联脚本可解析 |
| 6 | `agent-browser` 采集 1440/768/375 + A/B 两版共 5 张 | 0 | `visual/shot/` |
| 7 | 横向溢出实测：375/768 `scrollWidth-clientWidth` | 0 | 02-test §23 |
| 8 | `gate REQ-20261129-01 --stage V` | 2 | 仅缺 V 人确认（02-test §23） |
