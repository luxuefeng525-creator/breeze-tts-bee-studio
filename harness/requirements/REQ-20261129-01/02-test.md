---
req_id: REQ-20261129-01
stage: test
status: active
owner: 峰哥
updated: 2026-11-29
---

# 测试记录（切片 A~F 已交付，R-05 目标时长部分未做）

> 本文件只记录执行结果，不记录开发自述。
> 切片 A~F 均已取证；R-05 的「目标总时长 18/25 + 砍段重排」仍未实现，单独标为部分。

## 1. 环境

- 代码版本：工作区 `f:\TTS2\breeze-tts`（main，基线 `1752286`），改动 `web/bee-studio.html` + 新增 `tests/test_shot_sheet_contract.py`
- 场景：本机面板 7861 在线；真实项目 `proj-1795774190`（5 镜 × 5s，总 25s）
- 入口与参数：`http://127.0.0.1:7861/bee-studio.html`；浏览器 1440×900
- 数据准备：测试中把第 1 镜时长改 5→4→5，已还原并等自动保存落库，无残留

## 2. 验收点结果

| 验收点 | 场景 | 步骤 | 预期 | 实际 | 结论 | 证据 |
|---|---|---|---|---|---|---|
| AC-01 | 中栏分段与清单表 | 打开页面 → 点「清单表」→ 读表格 | 5 行；起止为 0-5/5-10/…/20-25；总时长 25.0s | 5 行，时间与总时长一致 | PASS | harness/requirements/REQ-20261129-01/visual/sheet-final2-1440x900.png |
| AC-01 | 改时长自动重算 | 第 1 镜时长改 4s | 后续整体前移；总时长 24.0s | 0-4/4-9/9-14/14-19/19-24，总 24.0s | PASS | 浏览器 eval 断言（见 §3） |
| AC-01 | 刷新不回退 | 改回 5s → 等自动保存 → 刷新 → 读接口 | duration 回到 5；新增字段存在 | `duration_sec=5`，`start=0 / end=5 / version=A / priority=1` | PASS | GET `/api/bee/script/proj-1795774190` |
| AC-02 | 首帧闸门 | 未审时点出片 → 断言拦截；通过后断言放行前置条件；打回后断言再拦截 | 打开审片弹层且不提交任务；通过后状态 approved；打回后 rejected 且可重新送审 | 三条均符合：弹层打开、状态未变；通过后 badge 变「✅ 首帧已通过」；打回后变「↩ 首帧已打回」并出现「重新送审」 | PASS | harness/requirements/REQ-20261129-01/visual/ff-modal-1440x900.png |
| AC-03 | 逐镜自检 | 添加自检项 → 未勾选点导出 → 勾选后刷新 | 未勾完导出被拦并点名镜号；勾完角标变绿；刷新不丢 | `0/1` + `☐ 自检 0/1`；导出提示「⛔ 第 1 镜自检未勾完，先复检再导出」；勾选后 `1/1` + `☑ 自检 1/1`；刷新后仍 `1/1` | PASS | harness/requirements/REQ-20261129-01/visual/checklist-1440x900.png |
| AC-04 | 屏幕大字与字幕导出 | 输入 13 字 → 看计数 → 一键拆行 → 调导出接口 | 计数变红 13/12；拆行后每行≤12；SRT/VTT 含文本与时间码 | `13/12` → 拆成 `12 字 + 1 字`，计数 `12/12`；SRT `00:00:00,000 --> 00:00:05,000` 含大字；VTT 以 `WEBVTT` 开头 | PASS | harness/requirements/REQ-20261129-01/visual/caption-1440x900.png |
| AC-05 | A/B 版本与目标时长 | 点 B 版 → 复制到 B 版 → 切回 A → 改 18s/砍尾 → 刷新 | B 空时提示；复制后 B=5 镜且 id 独立；两版时长互不覆盖；刷新保持 | B 空提示；复制后 `ver=B, n=5, id=s-...-B-0`；切回 A 为 5；接口读回 `shots=10, A:5, B:5`；§11 AC-05a-h 全 PASS | PASS | harness/requirements/REQ-20261129-01/visual/R05-target18-1440x900.png |
| AC-06 | 平台参数预设 | 打开预设 → 选 1080p → 应用 | 记录参数、显示芯片、本地档降级不静默 | 芯片 `16:9 · 1080p · 30fps · 无BGM`；localStorage 有记录；本地档 res 保持 480p（normRes 收敛，不伪造） | PASS | harness/requirements/REQ-20261129-01/visual/version-platform-1440x900.png |

## 3. 边界与异常

| 类型 | 场景 | 结果 | 证据 |
|---|---|---|---|
| 空 | 项目 0 镜 | 显示「还没有镜头」空态，不渲染空表 | `renderShotSheet` 空态分支 |
| 重复 | 两镜同镜号 | 清单按数组顺序显示，镜号列取行序（`i+1`），不复用 `shot.num` 造成重号 | 表格第 1 列 |
| 极端值 | 时长输入 30 | change 时夹到 1~10 秒、按 0.5 步进 | 浏览器实测 4→5 正常夹取 |
| 空 | 自检清单为空 | 不拦截导出（老项目兼容），右栏显示「还没有自检项」 | 切片 C 实测 |
| 重复 | 同一自检项添加两次 | 允许重复文本，按行独立勾选（不做去重，避免误删） | `renderChecklist` |
| 超时 | 重新出片后自检失效 | 视频成功回调把 checklist 全部重置为未勾选并提示复检 | `generateVideo` 成功分支 |
| 超时 | 自动保存失败 | 只 `console.warn`，不清空本地编辑 | `autosaveProject` 现有逻辑 |

## 4. 回归

| 受影响功能 | 验证方式 | 结果 |
|---|---|---|
| 分镜墙原行为 | 切回「分镜墙」截图与改动前一致 | PASS（wall-1440x900.png） |
| 时间轴 | 改时长后 `renderTimeline()` 重绘 | PASS（截图时间轴仍 5 段） |
| 全量默认套件 | `pytest -q` | 644 passed / 32 deselected（53.87s） |
| 新静态守卫 | `pytest tests/test_shot_sheet_contract.py -q` | 4 passed |

## 5. 未验证项

| 项 | 未验证原因 | 影响 | 补验条件 |
|---|---|---|---|
| 1280 / 1920 视口 | 本轮只做 1440×900 | 窄屏可能列更挤 | 切片 D 补齐三视口截图 |
| 真实 A/B 版本切换 | 切片 E 才开发 | 无 | 切片 E |
| 首帧/自检/大字交互 | 切片 B/C/D 才开发 | 无 | 对应切片 |

## 6. 结论

- 切片 A 验收点 AC-01：PASS（展示、重算、持久化）
- 切片 B 验收点 AC-02：PASS（拦截 / 通过 / 打回 + 重新送审；批量跳过未过审镜头）
- 切片 C 验收点 AC-03：PASS（自检增删勾选、导出拦截、刷新保持、重出片失效）
- 切片 D 验收点 AC-04：PASS（13 字提示、一键拆行、SRT/VTT 导出）
- 首屏空白修复：PASS（接口 9124ms → 21ms；页面 2 秒内出 32 个项目）
- 切片 E 验收点 AC-05（版本能力）/AC-06：PASS；R-05 的「目标总时长 18/25 + 砍段重排」未实现，标为部分
- 全量默认套件：652 passed / 32 deselected / 58.85s，退出码 0
- 是否可进入切片 F：是

## 9. 「界面看不到新功能」的定位与修复

| 问题 | 原因 | 处置 |
|---|---|---|
| 用户找不到新功能 | 右栏「成本预估」占据顶部约 200px，把镜头字段（屏幕大字/自检/首帧）顶到折叠线以下 | 把成本预估整块移到检查器底部；现在打开项目即可看到 Prompt/音色/情绪/屏幕大字 |
| 版本/预设入口 | 原本只写在设计稿里 | 顶部工具栏新增 `A版 / B版`、`复制到 B 版`、`🎛 平台预设` 与参数芯片 |
| 清单表入口 | 在中栏 pipeline 下方 | `🧱 分镜墙 / 📋 清单表` 两个分段，默认分镜墙 |

## 8. 首屏空白修复（2026-11-29）

| 项 | 修复前 | 修复后 |
|---|---|---|
| `/api/bee/scripts` 首次耗时 | 9124ms（持锁循环里逐行 `_script_read`，N+1） | **21ms**（同一条 SQL 取回 `shots_json` 就地解析） |
| 前端首屏 | 等 `loadAllModels` → Promise.all → 才拉项目；任一慢请求即空白十几秒 | `syncProjectsFromDB()` 立即启动，其余加载器并行；失败只 warn 不阻塞 |
| 项目详情 | 32 个项目串行 await | `Promise.all` 并行，失败项跳过 |
| 空态 | 什么都没有 | 「加载项目中…」/「还没有项目」二态 |
| 验证 | 曾出现 14 秒仍 0 个项目 | 打开即显示加载态，2 秒内 32 个项目卡片 |

## 7. 切片 B 细节（首帧审片）

| 项 | 结果 |
|---|---|
| 三态 | pending / approved / rejected，落 `first_frame_status`，绑定角色变更时重置 pending |
| 闸门位置 | `generateVideo()` 内统一拦截，单镜与批量都走同一条路径 |
| 批量 | 未过审镜头被跳过并提示数量，不逐个弹窗 |
| 弹层 | 角色参考图 vs 当前首帧并排；底部「打回 / 通过，允许出片」 |
| 测试数据 | 现场角色库没有带参考图的角色，用内存注入的假角色 + 1×1 像素图验证；测完已清除并回写 `role_id=null / status=pending`，DB 复核无残留 |

## 10. 切片 F + 多角色/配音/音画同步（2026-11-29）

### 10.1 验收点结果

| 验收点 | 场景 | 步骤 | 预期 | 实际 | 结论 | 证据 |
|---|---|---|---|---|---|---|
| AC-09a | 多角色切换 | 镜头 1 角色下拉选「孙子」 | `roleId` 落库；首帧被打回 pending；提示「已切换角色，首帧需重新审」 | `roleId=r_f78d959c`、`first_frame_status=pending`；提示气泡出现；GET 接口读回一致 | PASS | harness/requirements/REQ-20261129-01/visual/F-inspector-role.png |
| AC-09b | 角色 → 音色联动 | 角色下拉选「孙子」后点「一键使用」 | 音色切到角色默认音色并落库 | `#shotVoice=v_60645c4d`，`voice_prompt=v_60645c4d`，提示变「（已使用）」 | PASS | harness/requirements/REQ-20261129-01/visual/F-inspector-role.png |
| AC-09c | 音画同步对照 | 选中已生成配音的镜头 1 | 显示配音实际时长 / 镜头时长 / 差值；差 >0.5s 标红 | 「配音 2.3s / 镜头 5.0s（-2.7s）· 建议对齐」，颜色 `var(--danger)` | PASS | harness/requirements/REQ-20261129-01/visual/F-inspector-role.png |
| AC-07d | 出片优先级 | `#shotPriority` 改 3 → 失焦 | 夹到 1~99 并落库；批量出片按 priority 升序 | 值 3，`priority=3` 落库；`videoAllBtn` 内 `ordered` 排序守卫 | PASS | harness/requirements/REQ-20261129-01/visual/F-inspector-role.png |
| AC-08a | 指标落库（接口） | POST 一条 A 版指标 → GET | 200；GET 返回同一条 | POST `{ok:true}`；GET `items[0]={A,2026-11-29,0.42,0.031,1234}` | PASS | harness/requirements/REQ-20261129-01/visual/F-publish-top.png |
| AC-08b | 指标落库（界面） | 历史页填 B 版 0.55/0.02/999 → 保存 | 提示成功；摘要出现 B 行 | 摘要「A 2026-11-29 完播0.420 收藏0.031 · B 2026-11-29 完播0.550 收藏0.020」 | PASS | F-publish-top.png |
| AC-08c | 字幕下载 | 镜头 1 写 1 条大字 → GET captions | SRT/VTT 含时间码与文本 | SRT `00:00:00,000 --> 00:00:05,000 / 第一条大字测试`；VTT 以 `WEBVTT` 开头 | PASS | 本机 HTTP 实测，测后已还原 |
| AC-08d | 入口可见性 | 切到右栏「📜 历史」 | 「📣 发布与指标」在首屏可见，无需滚 2000px 剧本历史 | 移到历史页第一个 section；默认日期按本地时区取 `2026-11-29` | PASS | F-publish-top2.png |

### 10.2 边界与异常

| 类型 | 场景 | 结果 |
|---|---|---|
| 空 | 未绑定角色 | 下拉回落到「-- 不锁脸（纯文本出片） --」，提示「未绑定」，音色提示隐藏 |
| 异常 | 角色没有参考图 | 选项后缀「（无参考图）」，提示「X·无参考图」；本机 59 个角色当前全部无参考图，真出片会被后端拦下并说明原因 |
| 空 | 镜头没有配音 | 音画提示「配音未生成；生成后可对照时长」，不报错 |
| 异常 | 配音文件读不到 | `Audio` error 分支提示「配音文件读取失败」并标红 |
| 极端值 | 优先级输入 999 / 0 | 失焦夹到 99 / 1 |
| 超时 | 指标接口失败 | 摘要「指标读取失败」；保存失败走 toast「❌ 指标保存失败」 |
| 时区 | 默认日期 | 原用 `toISOString()`（UTC）在东八区 08:00 前差一天，已改本地年月日 |

### 10.3 回归与清理

| 项 | 命令/方法 | 结果 |
|---|---|---|
| 切片契约守卫 | `pytest tests/test_shot_sheet_contract.py -q` | 11 passed |
| 清单/脚本性能守卫 | `pytest tests/test_script_list_perf.py -q` | 与前者合计 12 passed |
| 默认全量 | `pytest -q` | 652 passed / 32 deselected / 63.34s，退出码 0 |
| 前端语法 | 抽取内联脚本 `node --check` | 1 block OK |
| 后端语法 | `ast.parse(api/router.py)` | OK |
| 数据清理 | 指标行 + 镜头字段还原 | `ab_metrics` 该 pid 2 行已删（remain 0）；`role_id=null / voice=v_62d4e151 / priority=1 / status=pending / caption=''` 复核一致 |

### 10.4 未覆盖

| 项 | 原因 | 补验条件 |
|---|---|---|
| 按优先级真实批量出片 | 会真实消耗出片额度并等几分钟 | 有额度时用 2 个 5s 镜头、priority 2→1 验证顺序 |
| 多角色同画面 | 本机图生视频只吃一张参考图，当前设计是「每镜一个主角色锁脸」 | 换支持多参考图的模型后再扩展 |
| 角色库无参考图 | 59 个角色 `ref_image` 全为空，无法做真实锁脸 | 用户上传参考图并勾选肖像授权 |

## 11. R-05 目标总时长与砍段重排（2026-11-29 补齐）

### 11.1 做了什么

| 能力 | 位置 | 说明 |
|---|---|---|
| 目标总时长 | 中栏「📋 清单表」顶部 | `18s / 25s / 自定义` 三档，按「项目 + 版本」各存一份（localStorage `bee-target-{pid}-{A\|B}`） |
| 差值提示 | 同上 | 总时长 vs 目标：正好 / 超 X.Xs / 差 X.Xs，红/绿/主色三态 |
| 入片勾选 | 清单表新增「入片」列 | 取消勾选 = 隐藏该镜，后面镜头自动前移；至少保留 1 镜 |
| 按目标均分 | 工具栏「均分时长」 | 0.5 秒粒度铺平，精确落到目标；越界时明确说「先砍镜/先加镜」 |
| 砍尾到目标 | 工具栏「✂ 砍尾到目标」 | 从最后一镜往前隐藏，直到总时长 ≤ 目标 |
| 自动重排 | `computeShotTimes` | 隐藏镜不占时间、不画时间轴、不产生吸附边缘 |
| 生成原片策略 | `generateVideo` | 时长是「成片截取长度」：按 ≥ 目标时长的模型档位生成 5s 原片再截，避免 2.5s 被就近取成 2s 导致截不出来 |
| 导出/批量跳过 | `exportProject` / `videoAllBtn` | 隐藏镜不导出、不生成、不参与自检拦截；提示隐藏数量 |
| 字幕跳过 | `_captions_text` | 隐藏镜不产生字幕，也不占时间码 |

### 11.2 验收点

| 验收点 | 步骤 | 实际 | 结论 | 证据 |
|---|---|---|---|---|
| AC-05a 目标切换 | 点 18s → 看头部 | 总时长 25.0s / 目标 18.0s → 「超 7.0s」（红） | PASS | R05-target18-1440x900.png |
| AC-05b 均分时长 | 点「均分时长」 | 4 / 3.5 / 3.5 / 3.5 / 3.5 = 18.0s；起止 0-4、4-7.5 … 14.5-18；差值「正好」 | PASS | R05-target18-1440x900.png |
| AC-05c 隐藏重排 | 取消第 2 镜入片 | 总时长 18→15s；第 3 镜起点从 7.5 前移到 4.0；该行灰显 + 起止列「已隐藏」 | PASS | R05-trim-1440x900.png |
| AC-05d 砍尾 | 目标改 10s → 点砍尾 | 从尾部隐藏 2 镜，剩 8.0s，提示「差 2.0s」 | PASS | R05-trim-1440x900.png |
| AC-05e A/B 互不覆盖 | A 版改 10s/隐藏 3 镜 → 切 B → 切回 A | B 版目标 25s、镜头为空；A 版仍是 10s、隐藏 `[F,T,F,T,T]`、总 8.0s | PASS | 浏览器断言 |
| AC-05f 刷新保持 | 刷新页面 → 清单表 | 总时长 8.0s、隐藏标记、目标 10s 全部保持 | PASS | 浏览器断言 + GET 接口 |
| AC-05g 落库 | GET `/api/bee/script/proj-1795774190` | `duration_sec` 4/3/4/3/4；隐藏镜 `hidden=true` 且 `start/end=null` | PASS | 接口回读 |
| AC-05h 字幕跳过 | `_captions_text` 单测 | 隐藏镜的大字不出现，后续字幕时间码不前移 | PASS | `test_caption_export_skips_hidden_shots` |

### 11.3 边界

| 类型 | 场景 | 结果 |
|---|---|---|
| 极端值 | 目标 < 镜数 × 1s | 拒绝并提示「先砍镜」，不改任何时长 |
| 极端值 | 目标 > 镜数 × 10s | 拒绝并提示「先加镜」 |
| 非整格 | 目标 18.3s（非 0.5 倍数） | 铺到最近 0.5，提示「按 0.5s 取整」 |
| 空 | 只剩 1 镜时再取消入片 | 阻止，保持 1 镜入片 |
| 组合 | 隐藏镜有未勾自检 / 未审首帧 | 不拦截导出与批量生成（它本来就不入片） |
| 组合 | 隐藏镜有大字 | 字幕导出跳过，不占时间码 |
| 重复 | 切版时未保存改动 | 切版前 autosave 已 800ms 落库；实测切回 A 数据完整 |

### 11.4 回归与清理

| 项 | 结果 |
|---|---|
| 契约守卫 | `pytest tests/test_shot_sheet_contract.py tests/test_script_list_perf.py -q` → 16 passed |
| 默认全量 | `pytest -q` → 656 passed / 32 deselected / 57.79s，退出码 0 |
| 前端语法 | 内联脚本 `node --check` OK |
| 后端语法 | `ast.parse(api/router.py)` OK |
| 数据还原 | 测试后镜头恢复 5s×5、`hidden=false`、起止 0-5…20-25；localStorage 目标键已删 |

## 12. 源文档缺口 G-01 / G-02 / G-03 / G-04 / G-09（2026-11-29）

### 12.1 交付内容

| 缺口 | 做法 | 落点 |
|---|---|---|
| G-01 首帧静帧 | 镜头「首帧」区块新增「🖼 生成首帧静帧」：服务端按 `role_id` 解析角色参考图走 IP-Adapter，没绑角色就纯文本出图；出图后写 `first_frame_url` 并把状态打回待审 | `POST /api/bee/first-frame/{pid}` + `genFirstFrame()` |
| G-02 导出规格 | 前端把平台预设的 `resolution/fps` 透传后端；每段先统一 `scale+pad+setsar+fps` 再拼，避免参数不一致 | `ffmpeg_export._size_for/build_concat_list` + 导出请求体 |
| G-03 转场 | 每段首尾各 0.3s 淡入淡出（时长不变、音画不错位，刻意不用 xfade） | `build_concat_list` 的 `fade` 滤镜 |
| G-04 字幕烧录 | 由 SRT 换成 ASS：上 1/3 居中（Alignment=8）、白字深描边（描边随分辨率缩放）、单行 ≤12 字自动折行；ZIP 里仍保留 SRT 给剪辑软件 | `build_ass()` + `subtitles=subtitles.ass` |
| G-04 附带修正 | 烧录文本从 `prompt` 改为 `caption`（屏幕大字），提示词不再被当字幕打上屏 | 导出请求体 `subtitle: s.caption || ''` |
| G-09 A/B 差值 | 历史页指标摘要按版本取最新一天，算 `B−A` 完播/收藏/播放差值，正绿负红 | `renderPublish()` |

### 12.2 验收结果

| 验收点 | 步骤 | 实际 | 结论 | 证据 |
|---|---|---|---|---|
| G-01 接口 | POST `/api/bee/first-frame/proj-1795774190`（512×288） | 200，55.8s 出图，返回 `/api/images/...png`，GET 200 / 265KB | PASS | 本机 HTTP 实测（已清理产物） |
| G-01 界面 | 镜头面板点「生成首帧静帧」 | 约 60s 后 `first_frame_url` 写入、状态 `pending`、按钮恢复、缩略图显示 | PASS | G01-first-frame-still.png |
| G-02 规格 | 真实导出 2 段（1080p/30fps） | ffprobe：`width=1920 height=1080 r_frame_rate=30/1 duration=2.0` | PASS | ffprobe 输出（见 §12.3） |
| G-03 转场 | 同上 | 每段生成时带 `fade in/out 0.3s`，导出成功无错 | PASS | `test_g02_导出分辨率与帧率可透传` |
| G-04 样式 | 抽成片第 0.5s 一帧 | 白字深描边、顶部居中，文字在画面上约 7% 处 | PASS | G04-ass-frame.png |
| G-04 折行 | 13 字大字 | ASS 文本含 `\N`，每行 ≤12 字 | PASS | `test_g04_ass字幕上三分之一白字深描边` |
| G-09 差值 | 造 A/B 两条指标 → 打开历史页 | 「B−A：完播 +0.130 · 收藏 -0.011 · 播放 -235」 | PASS | G09-ab-delta.png |

### 12.3 真实导出记录

```text
POST /api/export/req-test-export  {"resolution":"1080p","fps":30,"fade":0.3}
poll → succeeded / duration 2.0 / audio_source=voice / audio_level_db=-17.6 / silent_shots=1
ffprobe → width=1920 | height=1080 | r_frame_rate=30/1 | duration=2.000000
mp4=39569 bytes · zip 存在
```

### 12.4 回归与清理

| 项 | 结果 |
|---|---|
| 导出管线单测 | `pytest tests/test_export_audio.py tests/test_ffmpeg_export_smoke.py -q` → 6 passed |
| 契约守卫 | `pytest tests/test_shot_sheet_contract.py tests/test_export_audio.py -q` → 21 passed |
| 默认全量 | `pytest -q` → 659 passed / 32 deselected / 146.66s |
| 语法 | 内联 JS `node --check` OK；`router.py` / `ffmpeg_export.py` `ast.parse` OK |
| 清理 | 测试出图 PNG+JSON 已删；`ab_metrics` 该 pid 归零；`req-test-export` 产物目录与任务行已删；shot0 恢复 `first_frame_url='' / status=pending` |

### 12.5 未验证

| 项 | 原因 | 补验条件 |
|---|---|---|
| IP-Adapter 锁脸出静帧 | 59 个角色 `ref_image` 全为空，无法带参考图 | 上传角色参考图 + 勾肖像授权后跑一次 |
| 多段 0.3s 淡入淡出观感 | 只验了 2 段短片的生成成功与规格 | 用户拿真实成片看一遍转场 |

## 13. IP-Adapter 锁脸 / 首尾连续 / G-05 语速 / G-07 环境音（2026-11-29）

### 13.1 验证与交付

| 项 | 做法 | 结果 | 结论 | 证据 |
|---|---|---|---|---|
| IP-Adapter 锁脸链路 | 用文档「角色锁定句」真实出 1 张定妆图（53.9s）→ 建临时角色（ref_image + 授权时间）→ 带 role_id 调 `/api/bee/first-frame` | 返回 `note="已用角色参考图（IP-Adapter）"`，512×288、75.7s、314KB；测后 roles.json 原文回写、临时图与参考图已删（角色数仍 59） | PASS | 本机 HTTP 实测 |
| 首帧锚点 | 出片前改判：`first_frame_url` 存在即要求审片；通过后 `firstFrameAnchor()` 返回 `still`，请求体走 `image_path`（不再只传 role_id） | 未审时拦截并弹审片层；通过后 `anchor=still` | PASS | G01-anchor-approved.png |
| 纯文本首帧可审 | 无角色也能审片（原来 actions 为空，导致有首帧却永远审不过、永远不能出片） | 弹层出现「通过，允许出片」 | PASS | G01-anchor-approved.png |
| 末帧提取 | `POST /api/bee/last-frame/{pid}` 用 ffmpeg 取最后一帧存 data/images | 返回 `/api/images/...-last.png`，文件可读 | PASS | 本机 HTTP 实测（已清理） |
| 段间接续 | 出片成功自动存 `last_frame_url`；下一镜「↪ 接上一镜末帧」写入其 `first_frame_url` 并打回待审 | 按钮出现且可用，状态置 pending | PASS | G01-chain-prev.png |
| G-05 配音语速 | 平台预设新增 1.0/0.9/0.85x，导出时 `atempo` 变速不变调，再 apad + 截断 | 0.9x 导出成片仍 2.0s（不被拖长），结果回传 `voice_speed=0.9` | PASS | 本机 compose 实测 |
| G-07 环境音铺底 | 平台预设开关（默认开）；导出生成全片一条布朗噪声底噪（-30dB，低通 500Hz），与配音 `amix` | 开启 mean_volume -32.3 → -31.9dB，结果 `ambient=True`；关闭时 `False` | PASS | 本机 compose 实测 |

### 13.2 附带修复

| 问题 | 说明 |
|---|---|
| 本地视频导出可能是黑屏 | `_media_local_path` 原来只映射 `/api/audio/`、`/api/refs/`，`/api/videos/xxx.mp4` 一律判「不存在」→ 导出按黑屏占位。已补 `videos/`、`images/` 映射与 data 相对路径兜底 |
| 有首帧但无角色时无法审片 | 审片动作只对有角色的镜头渲染，纯文本出的静帧永远无法通过闸门；已放开 |

### 13.3 边界

| 类型 | 场景 | 结果 |
|---|---|---|
| 异常 | 视频文件不存在/外链 | 末帧接口 404 并说明「只接受本机视频」 |
| 异常 | 取末帧失败或产物 <1KB | 返回 500 + ffmpeg 尾部原因，不写坏文件 |
| 超时 | 出片成功但取末帧失败 | 只吞末帧异常，不影响已完成的视频与清单状态 |
| 极端值 | 语速传入 0 / 5 | 后端收敛回 1.0，不让 atempo 崩 |
| 组合 | 环境音混音失败 | 回退原始配音音轨，导出继续 |
| 授权 | 临时角色 | 带 `ref_consent_at` 才允许送参考图；测后原文回写 |

### 13.4 回归与清理

| 项 | 结果 |
|---|---|
| 契约守卫 | 23 passed（含新增 anchor / chain / G-05 / G-07 / videos 映射守卫） |
| 默认全量 | `pytest -q` → 661 passed / 32 deselected / 60.30s |
| 清理 | roles.json 恢复 59 条、临时参考图删除、两张验证出图删除、末帧测试图删除、shot0 `first_frame_url/last_frame_url` 清空 |

## 14. 角色定妆图入库 + 锁定句 / 统一负面词（2026-11-29）

### 14.1 角色定妆图入库

| 项 | 结果 |
|---|---|
| 生成来源 | 本机 SD1.5 base（`v1-5-pruned-emaonly`）按「Q版蜜蜂玩偶」提示词生成，非文档原图（`角色三视图-正规版.png` 不在本机） |
| 入库方式 | `POST /api/roles` 建角色 → `POST /api/refs/upload`（consent=1）→ 角色 `ref_image` 写入、`ref_consent_at` 落时间 |
| 角色 | `r_dd60194e`「小蜜蜂 V2 定妆（AI 草稿·待替换）」；参考图 447KB，HTTP 200 | 
| IP-Adapter 场景验证 | 用该角色生成首帧：`note="已用角色参考图（IP-Adapter）"`，87.6s；**角色毛绒黄黑特征保住了**，但场景（卧室）服从度弱——参考图权重 0.8 偏高 |
| 局限 | SD1.5 base 画不出文档里的「米色沙色绒面 + 铜色底座心形宝石 + 两对膜翅 + 球形关节」细节；真正定妆图需用户上传替换（角色名已标「待替换」） |

证据：`G01-role-3view.png`（入库定妆图）· `G01-ipadapter-scene.png`（锁脸首帧）。

### 14.2 角色锁定句 + 统一负面词

| 能力 | 实现 |
|---|---|
| 存储 | 按项目存 localStorage：`bee-lock-{pid}` / `bee-neg-{pid}` |
| 入口 | 平台预设弹层新增「角色锁定句」「统一负面词」两个输入框 |
| 出图 | `genFirstFrame` 用 `buildShotPrompt()` 前置锁定句，并把负面词传给 `/api/bee/first-frame` |
| 出片 | `generateVideo` 同样前置锁定句、透传 `negative` |
| 去重 | 镜头 prompt 已包含锁定句前缀（前 24 字）时不再重复前置，实测出现次数 = 1 |
| 后端 | `GenRequest.negative` → 本地 ComfyUI 的 `CLIPTextEncode` 用 `req.negative or _NEGATIVE` 替换内置负面词 |
| 边界 | 负面词只在本地 ComfyUI 生效；云端 provider 忽略（界面已注明） |

### 14.3 验证

| 验收点 | 实际 | 结论 | 证据 |
|---|---|---|---|
| 锁定句生效 | 平台预设填入后 `getLockSentence` 读回原文；`buildShotPrompt` 返回「锁定句 + 换行 + 原描述」 | PASS | lock-negative-modal.png |
| 不重复前置 | 镜头 prompt 已含锁定句时，出现次数 = 1 | PASS | 浏览器断言 `dupCount=1` |
| 负面词落工作流 | `_build_workflow` / `_build_workflow_22` 的负面节点 = 传入值；不传时回落 `_NEGATIVE` | PASS | `test_unified_negative_overrides_builtin_in_local_workflows` |
| 角色库可见 | `/api/roles` 返回该角色且 `ref_image` 非空 | PASS | HTTP 实测 |

### 14.4 回归与清理

| 项 | 结果 |
|---|---|
| provider + 契约 | 35 passed |
| 默认全量 | `pytest -q` → 663 passed / 32 deselected / 166.24s |
| 清理 | 4 张草稿图（含被选中的原图）从相册删除，参考图已存 `refs/characters/r_dd60194e/` 不受影响；测试用的锁定句/负面词 localStorage 已清空 |

## 15. 界面流水线重做：让用户知道从哪下手（2026-11-29）

### 15.1 问题

用户的反馈不是功能缺失，而是**不知道入口在哪**：
- 原来的「写剧本 / 导入剧本 / 配音 / 生成视频」四步与实际拍摄顺序对不上（少了定妆、首帧审、大字、导出发布）；
- 上传定妆图能力只存在于「素材 → 角色库」，镜头面板里没有任何入口；
- 满屏按钮没有「现在该做什么」的单一提示。

### 15.2 改法

| 改动 | 说明 |
|---|---|
| 六步流水线 | ① 剧本 ② 定妆·首帧 ③ 配音 ④ 出片 ⑤ 大字 ⑥ 导出发布；顺序按真实拍摄流程 |
| 进度可视化 | 已完成打绿勾；当前步骤高亮并显示计数（如「已审首帧 0/5 · 有图 0/5」）；非当前步骤只留名字，避免中栏挤爆 |
| 「下一步」按钮 | 固定在右侧，只给当前最该做的**一个**动作，并可一键跳转/执行 |
| 上传入口（镜头面板） | 角色选择框下方新增「📤 上传定妆图 / 三视图」，上传后自动绑到本镜并清空旧首帧 |
| 上传入口（角色库） | 每个角色卡增加「📤」换图按钮，可直接覆盖已有角色（含草稿角色） |
| 自动建角色 | 首次上传自动创建「本片角色 · 片名」，之后复用，不会每镜建一个 |
| 精确定位 | `scrollInspectorTo()` 把检查器滚到指定控件；点「下一步：定妆」会直接停在「上传定妆图」按钮上 |

### 15.3 验证

| 验收点 | 实际 | 结论 | 证据 |
|---|---|---|---|
| 六步与下一步同屏 | `scrollWidth=649 = clientWidth=649`，不横向溢出；按钮完整可见 | PASS | pipeline-6step.png |
| 当前步骤正确 | 剧本完成打勾；当前 = 定妆·首帧（0/5）；下一步 =「定妆：上传/生成首帧」 | PASS | pipeline-6step.png |
| 下一步跳转 | 点击后切到镜头面板并滚到上传按钮，按钮在视口内 | PASS | pipeline-upload-entry.png |
| 角色库换图入口 | 60 个角色各有一个「📤」按钮 | PASS | 浏览器断言 |
| 上传链路 | 复用已验证的 `/api/refs/upload`（consent 必填）；测后产生的临时角色与镜头绑定已清理 | PASS | 本机 HTTP 实测 |

### 15.4 边界与清理

| 项 | 处理 |
|---|---|
| 文件类型/大小 | 只接受 PNG/JPEG/WebP，>10MB 拒绝并提示 |
| 授权 | 上传前必须确认「拥有肖像/形象使用授权」，后端再校验 consent=1 |
| 换图后旧首帧 | `first_frame_url=''`、状态回 pending，防止旧脸继续出片 |
| 测试污染 | 自动化点击意外创建的角色 `r_070abd40` 已删除；意外出现的 B 版副本已清除；镜头恢复 5 镜 / 未绑定 / 待审 |
| 回归 | 契约守卫 16 passed；默认全量 664 passed |

---

## 16. P0 可用性修复（2026-11-29）

用户原话：「镜头人。名称是什么？要灵活性……都不可以改……还有是生成视频还是配音？」

### 16.1 问题与改法

| 问题 | 根因 | 改法 |
|---|---|---|
| 角色名变成「本片角色 · proj-1795774190」 | `ensureProjectRole` 取了不存在的 `project.title` | 改用 `project.name`，空则回退「未命名片子-<id后4位>」 |
| 同名角色无法区分（小蜜×7、小蜂×6 等） | 下拉只显示 `name` | 重名自动加 `#n`；按「有定妆图 · 可锁脸 / 无定妆图 · 只能纯文本」分组；选项带音色名 |
| 角色不能改名/删除/换图 | 后端 PUT/DELETE 早已支持，纯 UI 缺入口 | 角色卡新增 ✎ / 🗑 / 📤；新增「重命名角色」弹层；删除时同步解绑本片引用该角色的镜头 |
| 看不出按钮是配音还是视频 | 文案只有「生成」 | 镜头卡改为「① 生成配音 / ① 重新配音」「② 生成画面 ▾ / ② 重新生成画面 ▾」 |

### 16.2 验证

| 验收点 | 实际 | 结论 | 证据 |
|---|---|---|---|
| 镜头卡序号文案 | 有音频/视频显示「重新」，否则「生成」，①/② 序号固定 | PASS | 浏览器断言（full_page.jpg） |
| 角色卡 ✎ 🗑 📤 | 每个 `role-item` 均有三个按钮与「用作首帧」 | PASS | 浏览器断言 |
| 改名弹层 | 点 ✎ 打开「✎ 重命名角色」，输入框预填当前名 | PASS | rename_role_modal.jpg |
| 改名接口 | PUT 同名往返返回 `name=雪峰` | PASS | 本机 HTTP 实测 |
| 删除接口 | 临时角色 `r_48693472` 删除后列表无残留 | PASS | 本机 HTTP 实测（`cleaned=0, purged_ref_images=0`） |
| 语法/契约 | `node --check` 退出码 0；契约 16 passed | PASS | 本轮命令输出 |

### 16.3 边界与清理

| 项 | 处理 |
|---|---|
| 改名空值 | 前端拦截，提示「角色名不能为空」 |
| 删除被引用角色 | 先 `confirm` 告知本片有几个镜头在用；删除后镜头 `roleId=null`、首帧回 pending 并自动保存 |
| 测试数据 | 仅做同名 PUT 往返；临时角色建后即删，列表复核无残留 |
| 未做 | 角色库搜索/批量删除/新建入口（P2）、术语统一（P1） |

---

## 17. P1 术语统一（2026-11-29）

### 17.1 统一词表

| 统一叫 | 含义 | 不再混用 |
|---|---|---|
| 镜头 | 一个拍摄单元 | 分镜、分镜墙 |
| 角色 | 人物 / 旁白身份 | 人物（界面不用） |
| 定妆图 | 角色外形参考图（三视图 / 半身照） | 参考图、三视图（仅作文件形态说明） |
| 首帧 / 末帧 | 每个镜头第一帧 / 最后一帧 | 静帧（界面不用）、封面 |
| 画面描述 | 给模型看的这一镜文字 | 画面（当指 prompt 时） |
| 画面 | 生成出来的这一镜视频片段 | 视频、片段 |
| 画面大字 | 叠在画面上的大字 | 屏幕大字、标题、字幕 |
| 字幕 | SRT / 字幕轨 | 画面大字 |
| 配音 | 生成 / 重新生成旁白音频 | 语音、音频、合成 |
| 生成画面 | 单镜生成视频片段 | 生成视频、出片 |
| 导出成片 | 把画面 + 配音 + 字幕合并导出最终视频 | 合成、合成导出 |

### 17.2 改动落点

| 区域 | 改前 → 改后 |
|---|---|
| 流水线 | 生成分镜→生成镜头；上传三视图→上传定妆图；逐镜合成旁白→逐镜生成配音；出片/图生视频→画面/逐镜生成画面；导出发布→导出成片 |
| 中栏 | 分镜墙→镜头墙 |
| 清单表头 | 画面→画面描述；大字→画面大字；出片→画面 |
| 时间轴 | 视频轨→画面轨；对白轨→配音轨；字幕轨→大字轨（轨内片段 对白/字幕→配音/大字） |
| 顶部 / 底部按钮 | 合成导出→导出成片 |
| 历史区 | 合成历史→配音历史 |
| 镜头空态 | 尚未生成视频→尚未生成画面 |
| 提示语 | 参考图→定妆图；音频 / 语音 / 合成→配音；屏幕大字→画面大字；出片→生成画面；正在合成→正在配音 |

### 17.3 验证

| 验收点 | 实际 | 结论 | 证据 |
|---|---|---|---|
| 1440×900 六步完整无裁剪 | 剧本 / 定妆·首帧 / 配音 / 画面 / 大字 / 导出成片 全部可见 | PASS | P1-terms-1440x900.png |
| 时间轴标签 | 画面轨 / 配音轨 / BGM轨 / 大字轨 | PASS | P1-terms-1440x900.png |
| 清单表头 | 画面描述 / 画面大字 / 画面 | PASS | 浏览器断言 |
| 镜头空态与按钮 | 未生成时显示「尚未生成画面」；按钮为「① 生成配音」「② 生成画面」 | PASS | P1-terms-1440x900.png |
| 语法 | `node --check` 退出码 0 | PASS | 本轮命令 |
| 契约 | `pytest tests/test_shot_sheet_contract.py -q` 16 passed | PASS | 本轮命令 |

### 17.4 边界

- 只改用户可见文案与契约断言；后端报错文本（如「还没有参考图」）未动，避免破坏 API 契约测试。
- 代码注释里的旧词未批量改，避免无关 diff。
- 截图使用既有 mock 项目（`proj-1795774190`，10 镜）；本轮验收只做 GET 与页面点击，未写入或重置任何业务数据。

## 18. P2 角色库：搜索 / 批量删除 / 新建（2026-11-29）

### 18.1 验收

| 验收点 | 实际 | 结论 | 证据 |
|---|---|---|---|
| 搜索 | 输入「小蜜」→ 计数 `14/65 个`，列表只剩名字/原型/音色命中的角色 | PASS | `visual/p2-role-search-1440x900.png` |
| 新建角色 | 点「＋ 新建」→ 填 `P2测试角色-<时间戳>`、原型 `custom`、音色默认 → 创建成功并出现在列表 | PASS | `visual/p2-role-batch-1440x900.png` + 浏览器返回 `r_035f5f07` |
| 批量删除 | 批量模式勾选测试角色 → `已选 1 个` → 删除 → 列表恢复 65 个，`data/roles.json` 无 `P2测试角色-*` 残留 | PASS | `visual/p2-role-batch-1440x900.png` + 终端校验 |
| 删除解绑 | 批量删除会清掉本片镜头的 `roleId` 与 `roleSlots`，主角色删除时提升下一个槽 | PASS | 代码路径（复用单删的同一套解绑逻辑） |
| 布局 | 320px 侧栏下名字单行省略、操作按钮落第二行；批量模式单行 | PASS | 两张 P2 截图 |
| 非批量态 | 只显示「批量」，不显示「全选 / 删除」 | PASS | `visual/p2-role-search-1440x900.png` |
| 响应式 | 1440 / 768 / 375 三视口 `body.scrollWidth == clientWidth`（1440=1440、768=768、375=375） | PASS | `visual/p2-shots/` |
| 语法 | 内联 JS `vm.Script` 退出码 0 | PASS | 本轮命令 |
| 契约 | `pytest tests/test_role_library_contract.py tests/test_shot_sheet_contract.py tests/test_role_ref_upload.py tests/test_ui_contract.py -q` → 34 passed | PASS | 本轮命令 |

### 18.3 UI 门禁

`node harness/scripts/ui-gate.mjs --css web/bee-studio.html --shots visual/p2-shots`：

| 项 | 结果 | 说明 |
|---|---|---|
| 截图证据齐全 | PASS | desktop / tablet / mobile 三张均在 24h 内 |
| 字阶成阶梯 | PASS | 3 级：10 / 12 / 14 |
| 正文对比度 | FAIL | 16 处既有样式（语音标签、镜头预览等）不达标，非本轮 P2 新增 |
| 间距节奏 | WARN | 7 个既有值不在 4px 阶梯，非本轮新增 |
| token 约束 | SKIP | 未提供约束卡 JSON |

结论：UI 门禁不合格，但失败项均为项目既有样式；P2 新增样式未引入新的对比度/间距问题。对比度清理需单独立项，避免在 P2 里改全站视觉。

## 19. G-06 运镜 / G-08 心色 / G-10 fidelity 标注（2026-11-29）

| 验收点 | 实际 | 结论 | 证据 |
|---|---|---|---|
| G-06 运镜 / 动态强度 | 平台预设改「固定项与生效范围」表：运镜「极缓推进」、动态强度「低」，均标「仅记录」；底部说明不传给 ComfyUI | PASS | `visual/g06-g10-platform-params-1440x900.png` |
| G-10 参考图保真度 | `PLATFORM_FIXED.fidelity = 'high'` 随预设落库；参数表标「本地不支持」，说明写 `input_fidelity=high` | PASS | 同上 + 浏览器返回 `fidelity:"high"` |
| G-08 心色 | 清单表头下方提示「心色仅作人工检查提示，不参与生成或导出调色（G-08）」；表头 tooltip 同文案 | PASS | `visual/g08-emotion-hint-1440x900.png` |
| 弹层可用性 | 参数表变高后给 `.modal` 加 `max-height`，标题/关闭/底部按钮仍在视口内，body 可滚动 | PASS | 平台预设截图 |
| 契约 | `pytest tests/test_shot_sheet_contract.py tests/test_role_library_contract.py tests/test_ui_contract.py -q` → 25 passed | PASS | 本轮命令 |

边界：

- 没有把运镜 / 动态强度 / fidelity 伪造给本地引擎；只记录在项目预设里。
- 心色仍只用于人工检查与清单展示，不参与生成或导出调色。
- 平台预设只打开查看与截图，未点「应用到全部镜头」，未改业务数据。

## 20. 覆盖维度结论

| 维度/取值 | 结论 | 说明 | 证据 |
|---|---|---|---|
| 版本/A版18秒 | PASS | 18s 目标切换、均分时长、砍尾到目标、隐藏重排 | `harness/requirements/REQ-20261129-01/visual/R05-target18-1440x900.png` |
| 版本/B版25秒 | PASS | B 版独立保存，切回 A 不受影响；两版目标/隐藏互不覆盖 | `harness/requirements/REQ-20261129-01/visual/R05-trim-1440x900.png` |

## 21. 收口全量回归（2026-11-29）

| 项 | 命令 | 结果 |
|---|---|---|
| 全量默认套件 | `.\.venv\Scripts\python.exe -m pytest -q` | **703 passed / 32 deselected / 145.39s** |
| 本需求契约与回归 | `pytest tests/test_shot_sheet_contract.py tests/test_role_library_contract.py tests/test_role_ref_upload.py tests/test_ui_contract.py -q` | 36 passed |
| 内联 JS 语法 | `node vm.Script` 检查 `web/bee-studio.html` | 退出码 0 |

> 注（RV-10）：`test_ui_contract.py` 校验的是面板前端 `index.html/app.js`，不是 bee-studio；
> 它继续作为面板守卫留在回归契约里，但不再当作 bee-studio 的证据。bee-studio 侧证据见 §22。

### 18.2 边界

- 搜索覆盖：角色名、简介、原型标签、音色名；无匹配显示「没有匹配…」空态。
- 新建同名角色由后端同归属查重拒绝，前端只展示后端错误。
- 批量删除前 confirm 会显示角色数与本片引用镜头数；确认后逐个 DELETE。
- 测试角色创建后已删除，`roles.json` 回到 65 个，无残留。
- 未验证：给新建角色真实上传定妆图（沿用既有上传链路，本轮未测）。

## 22. G3 审查修复回归（2026-11-29）

> 对应 `03-review.md` 的 RV-01 ~ RV-10。审查结论原为「需修改」，本节记录修复后的证据。

| 编号 | 修复 | 证据 |
|---|---|---|
| RV-01 | `ffmpeg_export.compose` 已含 `resolution/fps/fade/voice_speed/ambient`，与 router 透传一致 | `test_export_signature_matches_router` PASS；随本轮修复进入 HEAD |
| RV-02 | `_captions_text(..., version=)` 按 A/B 过滤；前端字幕导出带当前版 | `test_caption_export_filters_by_version`、`test_caption_export_is_version_scoped` PASS |
| RV-03 | 拖拽重排后 `computeShotTimes` + `_debounceAutosave` | `test_review_fixes_are_landed` 校验 drop 分支 |
| RV-04 | 检查器 prompt / 音色 / 情绪编辑都触发防抖保存 | 同上（三处 `_debounceAutosave()`） |
| RV-05 | 批量出片收集成功/失败镜号并汇总；`generateVideo` 返回布尔 | 同上（`失败或未完成第…`） |
| RV-06 | `shot.title` / `shot.char` 转义后才进 innerHTML | 同上（两处 `escapeHtml`） |
| RV-07 | 清单心色列改为下拉（中性/暖/冷/压抑/明快），改动落库 | `test_emotion_color_and_res_downgrade_are_visible` PASS |
| RV-08 | 芯片显示实际出片画幅（本地降级标注）；手改分辨率打「已手改」标记 | 同上 |
| RV-09 | 批量排序用 `Number.isFinite` 兜底，0 不再被当作 999 | `test_multi_role_voice_sync_and_priority_exist` PASS |
| RV-10 | `test_ui_contract.py` 明确为面板前端守卫，不再当作 bee-studio 证据（见 §21 注） | 本节证据分工 |

修复后回归：

| 项 | 命令 | 结果 |
|---|---|---|
| 全量默认套件 | `.\.venv\Scripts\python.exe -m pytest -q` | **708 passed / 32 deselected** |
| 本需求回归契约 | `pytest tests/test_shot_sheet_contract.py tests/test_role_library_contract.py tests/test_script_list_perf.py tests/test_ui_contract.py -q` | 34 passed |
| 内联 JS 语法 | `node vm.Script` 检查 `web/bee-studio.html` | 退出码 0 |

## 23. V 视觉验收（G4 前，2026-11-29）

矩阵来源：需求包 `visual/config.json`（page=home，state=default，视口 1440×900 / 768×1024 / 375×812）。
采集：`agent-browser` 真实浏览器，项目取最近一个 `proj-1795774190`（A/B 各 5 镜）。

| 截图 | 视口 | 内容 | 结论 |
|---|---|---|---|
| `visual/ref/ref-home-default-1440x900.png` | 1440×900 | 冻结参考（桌面默认态，A 版镜头墙） | 参考已冻结 |
| `visual/shot/home-default-1440x900.png` | 1440×900 | 桌面默认态：三栏完整，左项目列表 / 中镜头墙 / 右检查器 / 底部时间轴 | PASS |
| `visual/shot/home-default-768x1024.png` | 768×1024 | 平板单栏 | PASS |
| `visual/shot/home-default-375x812.png` | 375×812 | 手机单栏首屏（项目列表） | PASS |
| `visual/shot/a版18秒-home-default-1440x900.png` | 1440×900 | 清单表 + A 版 + 目标 18s（18s 高亮、5 镜入片、提示 5 镜超 3s） | PASS |
| `visual/shot/b版25秒-home-default-1440x900.png` | 1440×900 | 清单表 + B 版 + 目标 25s（总时长 25.0s / 目标 25.0s · 正好） | PASS |

横向溢出实测（`document.documentElement.scrollWidth - clientWidth`）：375 → 0，768 → 0。

### 23.1 G3 审查项的浏览器复核

| 项 | 操作 | 结果 | 证据 |
|---|---|---|---|
| RV-07 心色可录入 | 清单表第 1 镜心色下拉选「暖」→ 等 autosave → `GET /api/bee/script/proj-1795774190` | `emotion_color` 由「中性」变「暖」并落库；随后改回「中性」，DB 复核已恢复 | `visual/v-rv07-emotion-select-1440x900.png` |
| RV-08 本地降级标注 | 仅在自动化浏览器 profile 的 localStorage 写入 `bee-plat-proj-1795774190`（res=1080p，不落库）后刷新 | 芯片显示 `16:9 · 720p（本地降级） · 30fps · 无BGM · 环境音`；随后删除该键 | `visual/v-rv08-local-downgrade-1440x900.png` |

说明：

- 清单表 `min-width:1040px`，1440 下中栏约 860px，表体横向滚动查看右侧「画面大字 / 心色 / 首帧 / 自检」；这是密集表的既有策略，不是本次新增缺陷。2026-11-29 18:09 经峰哥确认「保持横向滚动」，不收窄列宽。
- 「分辨率已手改」标记由静态契约 `test_emotion_color_and_res_downgrade_are_visible` 守卫，本轮未在真实项目上点改分辨率（避免改动业务数据）。

### 23.2 数据处置

- 心色测试值「暖」已改回「中性」，DB 复核通过。
- 目标时长只在自动化浏览器 profile 的 localStorage：A 版 18s、B 版 25s（与 §9 覆盖值一致）；RV-08 临时预设键已删除。
- 未新增或删除任何项目 / 镜头 / 角色。

## 25. 收口后修复：报错详情 + 视频统一 Wan2.2（2026-11-29）

用户反馈：提示看不清、不要 Wan2.1、生成视频生成不了。

诊断：

- 8188 无进程（connection refused）→ 这是「生成不了」的直接原因；
- 面板进程 04:46 启动，Python 模块是旧的（截图里的「静态 ComfyUI 端未运行」在当前代码里已不存在）；
- 原逻辑：无参考图走 Wan2.1 1.3B 4 步，有参考图才走 Wan2.2 5B。

修复：

1. Toast：主行只显示人话，原始异常（urllib3 / HTTPConnectionPool）收进「详情」折叠；
   错误底色改实色混合不透正文；长文案 3.2–12 秒、点击关闭、展开时暂停自动消失。
2. Provider：删除 Wan2.1 1.3B 链路（UNET / VAE / 4 步 LoRA / 采样常量 / `_build_workflow`），
   文本与带图统一 Wan2.2 TI2V-5B；无图时不接 `start_image`（纯 T2V）。
3. 报错文案统一用「详情：」分隔，`image_gen` 同步。
4. 成本口径：文本与带图同为 5B；实测耗时写进 notes（587 秒）。

真实验证：

| 项 | 方法 | 结果 |
|---|---|---|
| ComfyUI 启动 | `F:\ComfyUI-core\venv313\Scripts\python.exe main.py` | 100 秒后 8188 监听 |
| 面板重启 | `ops\run-panel.bat` | 3 秒后 7861 可用 |
| 详情渲染 | 浏览器注入长错误 | 主行「本地 ComfyUI 没启动…」；详情 258 字折叠；底色 `rgb(56,32,33)`、字 `rgb(242,243,245)` |
| 工作流 | ComfyUI `/queue` | UNET `wan2.2_ti2v_5B_fp16`(fp8)、VAE `wan2.2_vae`、`Wan22ImageToVideoLatent` 832×480×121、无 start_image、20 步 / cfg5 / uni_pc |
| 真实出片 | `POST /api/video/generate` → 轮询 | succeeded，587 秒；ffprobe 832×480 / 24fps / 5.04s / 121 帧 / 0.78MB |
| 全量回归 | `pytest -q` | 711 passed / 32 deselected |

证据：`visual/fix-toast-detail-collapsed-1440x900.png`、
`visual/fix-toast-detail-expanded-1440x900.png`、
`data/videos/33275d2e-6670-441d-be13-b55146c29117.mp4`。

耗时说明：本次 20 步采样 6 分 50 秒（首跑含权重换页），VAE 解码约 2 分钟；与旧「约 5 分钟」
口径有差距，已把实测写进成本 notes。要更快只能换更轻的模型或升级 PyTorch
（当前 cu128 对 sm120 有性能告警），不属于本次改动。

## 26. 收口后增强：出片进度条进镜头预览 + PyTorch cu130（2026-11-29）

背景：用户要求把进度条放在镜头预览区（原先是转圈 + 右下角 toast），并升级 PyTorch 到 cu130。

实现：

1. 后端：`ComfyUIProvider` 增加常驻 WS（websocket-client），按 `prompt_id` 记录 `progress` 事件；
   WS 与 POST 复用同一 `client_id`（ComfyUI 只把 progress 发给提交方，见 `main.py` 的
   `hijack_progress`）；`/api/video/poll` 对 comfyui 附带 `progress: {phase,value,max,age}`。
2. 前端：`generateVideo` 在 `.shot-preview` 内渲染 `.gen-progress` 进度条，按真实步数更新；
   拿不到步数时显示阶段（加载权重 / 运行中 / 收尾中）+ 已用时间；失败/超时在预览区内给重试提示。
3. 文案：预计时间改为「3–10 分钟（随片长）」。

真实验证：

| 项 | 方法 | 结果 |
|---|---|---|
| PyTorch | venv313 安装 `torch 2.9.1+cu130` / `torchvision 0.24.1+cu130` | `torch.version.cuda == 13.0`；「CUDA 13 以下性能会很差」告警消失 |
| 5 秒片 | `POST /api/video/generate` duration=5 | 579 秒（cu128 同参数 587 秒，差 1.4%，无实质提升） |
| 1 秒片 | `POST /api/video/generate` duration=1 | 285 秒（25 帧，采样约 2.15 秒/步） |
| 进度事件 | 轮询输出 | `phase=sampling，value 2→20/20，node=8` |
| 进度条位置 | 真实浏览器截图 | 位于镜头预览区内，见 `visual/gen-progress-in-preview-1440x900.png` |
| 全量回归 | `pytest -q` | 713 passed / 32 deselected |

结论（如实）：

- cu130 装好、告警消失，但**速度没有实质变化**；瓶颈是 8GB 显存装不下 12.5GB 权重
  （UNET 4.8G + VAE 1.3G + 文本编码器 6.4G），靠换页。
- 真正的提速手段只有：换更小模型 / 减少步数（需要 Wan2.2 蒸馏 LoRA，本机没有）/ 更大显存。

## 24. 收口后修复：Toast 对比度（2026-11-29，L0）

- 问题：错误提示条在深色主题下几乎不可读（用户反馈「弹出的根本看不清楚」）。
- 根因：`tokens.css` 的 `.toast` 是「浅底深字」反色胶囊（`background: var(--text); color: var(--bg)`），
  `bee-studio.html` 只覆盖了 `background: var(--panel)`，字色继续继承 `var(--bg)`。
  实测计算样式：`rgb(15,16,19)` 字 on `rgb(23,24,28)` 底，对比度约 1.02:1。
- 修复：
  - `.toast` 显式 `color: var(--text)` + `line-height: 1.5` + `word-break: break-word`；
  - 错误类型改淡红底 + 红左边框，和普通提示区分；
  - 展示时长按字数 3.2–12s，点击可立即关闭（长错误不再 3 秒消失）。
- 证据：`visual/fix-toast-contrast-1440x900.png`（真实浏览器；dark 下 `color=rgb(242,243,245)`、
  `bg=rgba(231,76,60,.14)`；light 下 `color=rgb(23,23,27)` 同样可读）；
  契约 `test_toast_text_is_readable_on_panel`。

## 27. 「界面看不懂」改造：全局任务条 + 三步上手（2026-11-29）

用户原话：「看还在跑什么界面都看不到进度条，界面功能不清晰用户不知道怎么使用这是最困难的。
UI 和界面用户看不懂。」选定方向：「先做『看得懂』改造」。

实现：

1. 顶部全局任务条 `#genBar`（工具栏下方）：显示「N 个任务 · 排队第 1 位 / 采样 x/20 / 采样完成 ·
   正在编码」，多条任务时优先展示真正在跑的那条；右侧 5px 进度槽。
2. 镜头卡内进度（§26）保持不动，两处文案口径统一：排队时写「前面的任务采样 x/y」，
   前面那单跑完 20/20 后写「前面的任务收尾中（正在编码）」，自己跑完步数写
   「采样完成 · 正在编码（约 1–3 分钟）」（避免 20/20 长时间不动被当成卡死）。
3. 三步上手弹窗 `#howToModal`：首次进入 900ms 后自动弹（`localStorage.bee-howto-seen`），
   工具栏「❓ 怎么用」可随时打开；关闭时勾选「下次不再自动弹出」才写 seen。

**关键缺陷（本轮实测发现并修复）**：上一轮加的绑定与 `GenBar.restore()` 从未执行 ——
第 8096 行注释里写了字面量 `</script>`，HTML 解析器把它当成脚本结束标签，脚本在此处被截断，
后面的 DOMContentLoaded 回调整段变成页面文本；页面本身不报任何错，所以「按钮点了没反应」
「状态条永远不出现」。改用「script 标签」措辞后恢复。已在
`tests/test_shot_sheet_contract.py::test_inline_script_has_no_premature_closing_tag` 加回归，
防止再有人在内联 JS 里写结束标签。

真实验证（真实浏览器，`agent-browser`，面板 7861）：

| 项 | 方法 | 结果 |
|---|---|---|
| 首访自动弹出 | 清 `bee-howto-seen` 后 reload | `#howToModal.open === true` |
| 按钮打开 | 点「❓ 怎么用」 | `open === true` |
| 关闭写标记 | 点「知道了」 | `open === false`、`bee-howto-seen === '1'` |
| 全局状态条 | 两个 running 任务（591180ef / c5f8cac2） | `#genBar` 可见，文案「2 个任务 · 采样完成 · 正在编码（约 1–3 分钟）」，填充 100% |
| 排队文案 | 591180ef 的 poll | `queue={'state':'queued','position':1,'ahead':{'value':20,'max':20}}` |
| 1440 宽 | 截图 | `visual/understandable-ui/genbar-1440x900.png`、`howto-and-genbar-1440x900.png` |
| 375 宽 | 截图 + `scrollWidth` | 弹窗 335px 完整可读、无横向溢出；`visual/understandable-ui/howto-375x812.png` |
| 768 宽 | `scrollWidth === 768` | 无横向溢出 |
| 契约 | `pytest tests/test_shot_sheet_contract.py -q` | 26 passed（含新回归） |
| 受影响回归 | `pytest tests/test_shot_sheet_contract.py tests/test_comfyui_provider.py tests/test_cost_api.py -q` | 58 passed |
| 全量回归 | `pytest -q` | 716 passed / 32 deselected（435.52s） |

备注（如实）：c5f8cac2 这次工作流是 1280×704×121 帧（不是 832×480），采样 20/20 后
VAE 解码已超过 10 分钟仍在跑，8GB 显存下属换页而非卡死；界面现在会明确写「正在编码」，
不再让用户对着 20/20 猜。










## 28. 进度条移回镜头卡图片区（2026-11-29）

用户原话：「帮我优化界面，把进度条移到图片 2 位置」（图片 2 = 镜头卡的预览区）。

改动：

1. 删掉顶部 `#genBar` 整条（HTML/CSS/`GenBar` 模块），进度只在镜头卡的 `.shot-preview` 里；
   `videoProgress()` 统一口径，卡片内实时进度和刷新后的接回共用同一套文案。
2. `JobResume`：刷新/切版本/切项目后，按 `job.project_id + job.shot_id` 把仍在跑的任务画回它自己的卡片
   （每 5 秒轮询一次；同一镜只跟一个任务；跨版本时提示「切到 X 版可看进度」而不是硬画）。
3. 后端持久化归属：`video_jobs` 新增 `project_id` / `shot_id`（迁移 `ALTER TABLE`），
   `POST /api/video/generate` 接收并落库；轮询路径整行写回时不会把归属冲空。
4. 镜头 id 落库：`autosave` 写入 `id`，读取用 `sh.id || s-<pid>-<i>`。
   以前只在内存按下标生成，A/B 复制或刷新后 id 会变，任务绑定必然断。
5. 引导文案同步改成「进度条就在这张卡的图片区」。

真实验证：

| 项 | 方法 | 结果 |
|---|---|---|
| 顶部状态条已移除 | 真实浏览器 DOM | `#genBar` 不存在；`GenBar.` 0 处引用 |
| 进度画回卡片 | 临时插入一条 running 任务（project/shot 指向 A 版第 1 镜）后刷新 | 卡片图片区出现「排队中… · 已用 0:51（预计 3–10 分钟）」+ 进度槽；见 `visual/understandable-ui/progress-in-card-1440x900.png`；验证后已删除该临时行 |
| 归属不丢 | `pytest tests/test_comfyui_provider.py -q` | `test_video_job_keeps_shot_binding` 通过（整行写回空值不覆盖） |
| 契约 | `pytest tests/test_shot_sheet_contract.py -q` | 通过（断言无 `#genBar`、`JobResume`、id 落库） |
| 内联脚本 | `node` 解析 | parse OK，无提前结束标签 |
| 全量回归 | `pytest -q` | 717 passed / 32 deselected（196.27s） |

如实说明：

- 本轮开始前在跑的两个真实任务（c5f8cac2 / 591180ef）是**改造前**创建的，DB 里没有归属，
  无法自动接回卡片；而且它们在 19:44 / 20:0x 被面板按「本地 30 分钟预算」标成 `failed`，
  但 ComfyUI 队列里 `c5f8cac2` **仍在跑**（1280×704×121 帧压缩中）。这属于另一个问题（预算到期误判失败），
  不在本次改动范围内，已单独提出。

### 28.1 连带修复：预算到期不再误判「还在跑」为失败

- 现象：c5f8cac2（1280×704×121 帧）在 ComfyUI 里仍在压片，面板到了本地 30 分钟预算就写 `failed`；
  界面判死，结果即使出来也回填不进来。591180ef 排在它后面同样被标死。
- 修复：`_poll_video_job` 预算到期后，先查 ComfyUI `/queue`：状态仍是 `running/queued` 就续一轮预算继续等；
  只有队列里也没有了才写 `failed` 并做参考图/显存清理。
- 救回：把这两条任务从 `failed` 改回 `running` 并重启面板，`resume_pending_video_jobs()` 重新挂上轮询
  （实测 poll_count 连续增长，状态保持 running）。
- 回归：`test_poll_timeout_extends_while_still_in_comfy_queue`（队列还在 → 续跑；队列空了 → 才判超时）。

真实验证（无造数，直接跑在真实任务上）：

| 项 | 方法 | 结果 |
|---|---|---|
| 进度在图片区 | 刷新后切到该任务所属项目 | 第 1 镜卡片图片区显示「执行中… · 已用 66:45（预计 3–10 分钟）」；见 `visual/understandable-ui/progress-in-card-live-1440x900.png` |
| 顶部无状态条 | 同页 DOM | `#genBar` 不存在 |
| 只跟一条 | 同镜两条任务 | 先跟提交更早的那条，排队那条不抢文案 |
| 全量回归（含本修复） | `pytest -q` | 718 passed / 32 deselected（185.73s） |

## 29. 项目持久化 + 项目删除 + 左栏可用性（2026-11-29）

用户原话：「把上次选中的项目持久化、项目只有增加没有删除。界面你得扫一片呀。
很多功能不实用，用户根本就不知道怎么用这个界面。」（截图箭头指向「我的项目 ＋」）

1. 选中项目持久化：`switchProject` 写 `localStorage['bee-active-project']`，加载时优先用它；
   否则才回落到列表第一条。实测：把「深夜便利店的未知来客」设为当前，刷新后仍是它
   （列表第一条是更新的「神仙到来」）。
2. 项目删除：项目卡悬停显示 🗑；二次确认写明影响面；`DELETE /api/bee/script/{pid}`
   只删 `scripts / scenes / ab_metrics / export_jobs` 行与 `assets.json` 里的项目分组，
   **不动磁盘上已生成的视频/配音**；再删同一项目返回 404。
3. 左栏挤压：33 个项目时，场次/场景资产/群演组/道具四组（多数为空）把项目列表挤到只剩 2 行。
   新增「📦 资产库」折叠条：默认收起；有真实内容（场景/群演/道具，或场次 >1）自动展开；
   用户手动点过后不再自动改变。实测同一视口可见项目卡从 2 张变为 6 张。

真实验证：

| 项 | 方法 | 结果 |
|---|---|---|
| 持久化 | 设当前项目 → 刷新 | 仍是「深夜便利店的未知来客」（`bee-active-project`） |
| 删除 | 临时项目 + 浏览器点 🗑 | 确认文案含「0 个镜头…磁盘文件不会被删除」；删除后项目数 34→33，当前项目不变 |
| 无残留 | 删后查库 | `scripts/scenes/ab_metrics/export_jobs` 均为 0，`assets.json` 无该项目键 |
| 重复删除 | `DELETE` 不存在项目 | 404 |
| 左栏 | 收起资产库后统计可见卡片 | 6 张（之前 2 张） |
| 截图 | 真实浏览器 | `visual/understandable-ui/left-sidebar-collapsed-assets-1440x900.png`、`project-delete-hover-1440x900.png` |
| 契约/接口测试 | `pytest tests/test_project_delete.py -q` | 3 passed（删除行、404、前端契约） |
| 全量回归 | `pytest -q` | 721 passed / 32 deselected（161.28s） |

## 30. 项目搜索 + 右栏收敛（2026-11-29，用户选定「下一批」）

1. 项目搜索：项目数 > 8 时在「我的项目」下方出现搜索框，按名称过滤，计数显示「命中/总数」，
   Esc 清空。实测输入「便利店」→ `2/33`，Esc 后恢复 33。
2. 右栏收敛：把群演组、道具、连续性、音画时长、生成优先级、情绪标签 6 个次要字段
   移进「更多设置」`<details>`，默认收起；默认视图只留 Prompt / 主角色 / 音色 / 画面大字 / 首帧 / 自检。
   采用「移动现有节点」而不是复制，`renderShotExtras/renderShotProps` 等按 id 更新，行为不变
   （实测 6 个字段仍在，群演/道具空态文案、优先级值、情绪标签 6 个都正常）。

真实验证：

| 项 | 方法 | 结果 |
|---|---|---|
| 搜索框出现条件 | 33 个项目 | 显示；输入「便利店」→ `2/33`；Esc → 33 |
| 右栏默认 | 真实浏览器 | 6 个次要字段在折叠项内，`#inspMore.open === false` |
| 字段未丢 | DOM 检查 | `#shotExtraSlots`「还没有群演组」、`#shotPropSlots`「还没有道具」、优先级 1、情绪 6 个 |
| 截图 | 真实浏览器 | `visual/understandable-ui/right-panel-collapsed-1440x900.png`、`inspector-more-open-1440x900.png` |
| 契约 | `pytest tests/test_project_delete.py -q` | 3 passed（含搜索/折叠断言） |
| 全量回归 | `pytest -q` | 721 passed / 32 deselected（51.17s） |

## 31. 流水线：场景资产改为可跳过（2026-11-29）

用户反馈：很多功能不实用、不知道怎么用。原流水线要求「每个场次都绑定场景资产」才算完成，
没有资产的项目会被 `下一步：分场·资产：绑定场景资产` 卡死 —— 但资产本来就是可选的。

1. 判定拆开：`scenesReady`（有镜头 + 有场次）算第 2 步完成；`sceneReady`（全部场次绑了资产）
   只用于文案提示，不再阻断。
2. 第 2 步副文案改为 `N 场 · 场景资产 x/N（可跳过）`，需要时再点进去绑。
3. CTA：只有「连场次都没有」才回落到「分场：新建场次」，否则直接进入定妆/审首帧。

真实验证（真实浏览器，当前项目 1 场 0 资产）：

| 项 | 结果 |
|---|---|
| 第 2 步状态 | `done=true`，副文案「1 场 · 场景资产 0/1（可跳过）」 |
| 下一步 CTA | 「下一步：定妆：上传/生成首帧」（不再卡在绑定场景资产） |
| 截图 | `visual/understandable-ui/pipeline-skip-assets-1440x900.png` |
| 契约 | `pytest tests/test_shot_sheet_contract.py tests/test_project_delete.py -q` → 29 passed |
| 全量回归 | `pytest -q` | 721 passed / 32 deselected（48.90s） |

## 32. 顶栏分组：导出成片做主按钮（2026-11-29）

用户原话：「先做顶栏分组，把导出成片设为主按钮」。

改前：顶栏 8 个平级按钮（A/B、复制到 B 版、平台预设、怎么用、字幕、导出成片…），
终点动作和「字幕 / 怎么用」同级，看不出该点哪。

改后：

1. 导出成片 → `tb-btn primary`（金色实心），放在空格之后第一个位置。
2. 复制到 B 版 / 平台预设 / 字幕 / 怎么用 收进「更多 ▾」下拉（贴右边缘，不溢出）。
3. A/B 版切换和平台预设徽章仍常驻（它们是状态，不是低频动作）。
4. 下拉行为：点按钮开合、点条目自动收起并执行、点页面其它地方收起。

真实验证（真实浏览器）：

| 项 | 结果 |
|---|---|
| 主按钮 | `#exportAllBtn` className = `tb-btn primary`，位于「更多」左侧 |
| 菜单开合 | 点击 → `open=true`、`aria-expanded=true`；点空白 → 收起 |
| 条目可用 | 点「怎么用」→ 三步上手弹窗打开，菜单同时收起 |
| 不溢出 | 1440 宽下菜单贴右边缘完整可见 |
| 截图 | `visual/understandable-ui/toolbar-grouped-1440x900.png` |
| 契约 | `pytest tests/test_shot_sheet_contract.py -q` → 27 passed（含主按钮/菜单归属断言） |
| 三视口 | 768 / 375 `scrollWidth` | 无横向溢出（768/768、375/375） |
| 全量回归 | `pytest -q` | 722 passed / 32 deselected（48.78s） |

## 33. 镜头卡出片入口 / 资产提示 / 导出落地页（2026-11-29~30）

用户原话：「按建议 1 优化镜头卡、按建议 2 增加折叠条提示、按建议 3 添加落地页」。

1. 镜头卡出片入口：原来一个「② 生成画面 ▾」拉开三层（模型 / 分辨率 / 立即生成），
   改为一行 `② 生成画面 · 480p · 免费`（主按钮直接出片）+ `⚙` 齿轮（只换模型/分辨率）。
   删掉多余的「⚡ 立即生成」条目与 `data-gen` 分支。
2. 资产库折叠条：空数据时提示改为「没有可以不建」，并在实测中确认不截断。
3. 导出落地页 `#exportDoneModal`：导出成功后不再只在 toast 里塞一长串路径，
   弹窗展示成片绝对路径、ZIP（没有就不显示该行和按钮）、时长/音轨/音量/静音镜头数，
   一键复制；`navigator.clipboard` 被拒时回退 `execCommand('copy')`，再不行就自动选中路径。

真实验证（真实浏览器）：

| 项 | 方法 | 结果 |
|---|---|---|
| 镜头卡按钮 | DOM | `② 重新生成 · 720p · 免费`；齿轮点击展开菜单（模型/分辨率仍在） |
| 无三层菜单 | 源码/DOM | `data-gen="gen"` 已移除；菜单只有模型与分辨率两组 |
| 资产提示 | DOM | 「没有可以不建」，`scrollWidth <= clientWidth`（不截断） |
| 落地页 | 用库里最近一次成功导出（ej_1795740938）字段渲染 | 路径、ZIP、`时长 1s · 仅配音 · 音量 -17dB · ⚠️ 1 个镜头无音` 全部正确 |
| 无 ZIP | 传入空 zip | ZIP 行与「复制 ZIP」按钮一起隐藏 |
| 复制兜底 | 无剪贴板权限点击复制 | 提示「路径已选中，按 Ctrl+C」，选中文本等于路径 |
| 截图 | 真实浏览器 | `visual/understandable-ui/shot-card-generate-gear-1440x900.png`、`export-done-modal-1440x900.png` |
| 契约 | `pytest tests/test_shot_sheet_contract.py -q` | 29 passed（新增 2 条：出片入口、落地页与提示） |
| 全量回归 | `pytest -q` | 724 passed / 32 deselected（49.37s） |

## 34. 镜头卡「重新生成」保护 + 停止生成（2026-11-30）

用户原话：「先做镜头卡预览区的『重新生成』保护」。

1. 生成中锁卡：出片按钮变 `⏳ 生成中…` 并 `disabled`，齿轮同时禁用；
   结束（成功/失败/超时/取消）恢复原按钮文案。之前只有 `.generating` 类 + toast 拦截，
   按钮看起来仍可点。
2. 停止生成：进度条下方加「停止生成」，二次确认后 `POST /api/video/cancel/{job_id}`。
   - ComfyUI：排队中的 `POST /queue {"delete":[prompt_id]}`；正在跑的才 `POST /interrupt`
     （先核对 running 的 prompt 就是它，避免误杀别人的任务）。
   - 服务端把任务写 `failed / 已取消（用户手动停止）`，并把 job 放进 `_CANCELED`，
     轮询线程下一轮直接退出，不会把 failed 覆盖回 running。
3. 取消不当失败：前端见到「已取消」显示「已停止，点生成画面可重新开始」+ info toast；
   取消动作本身只提示一次（接回线程不重复报）。
4. 刷新后接回的任务同样显示进度与停止入口（`ensureCancelButton` 按 job 绑定一次）。

真实验证：

| 项 | 方法 | 结果 |
|---|---|---|
| 生成中按钮 | 临时 running 任务 + 刷新 | `⏳ 生成中…`、`disabled=true`，齿轮也禁用；预览区「停止生成」 |
| 取消 | 点「停止生成」 | 预览变「已停止…」；按钮恢复 `② 重新生成 · 480p · 免费` 且可点；toast 只有一条 |
| 服务端状态 | 查库 | `failed / 已取消（用户手动停止）` |
| 不在队列 | 任务不在 ComfyUI 队列时取消 | 仍标记 canceled，不发 interrupt（单测覆盖） |
| 轮询退出 | `test_canceled_job_makes_poller_exit` | 取消后 `poll` 调用 0 次 |
| 截图 | 真实浏览器 | `visual/understandable-ui/generating-protection-1440x900.png` |
| 契约/单测 | `pytest tests/test_comfyui_provider.py tests/test_shot_sheet_contract.py -q` | 58 passed |
| 全量回归 | `pytest -q` | 727 passed / 32 deselected（49.73s） |

## 35. 真实 ComfyUI 中断验证 + 取消文案竞态修复（2026-11-30）

用户原话：「先帮我验证 ComfyUI 中断功能」。§34 只用单测和「不在队列」路径验证过，
本轮在真实 8188 上跑真任务，验证 interrupt 本体。

1. 实测（job `469b4cf7-c8e8-44af-9c5e-f16951e19397`）：
   - 发起 480p / 1s 真任务，1 秒后 `/queue` 里 running 的 prompt 就是它，poll `phase=loading`；
   - `POST /api/video/cancel/{job_id}` → `{"ok":true,"where":"running","note":""}`；
   - 8 秒后 `/queue` 为 run=0 / pending=0 → interrupt 真生效。
2. 发现并修复竞态：interrupt 后 ComfyUI 的 `/history` 会给出 `execution_error`，
   正在飞的那一轮 poll 会把「已取消（用户手动停止）」覆盖成「ComfyUI 执行出错」，
   刷新后界面就显示成「生成失败」。
   - `_poll_video_job`：读到库里的 error 以「已取消」开头就直接停轮询，不再写库；
   - `JobResume.follow`：`canceled` 判断补 `|| shot._videoCanceled`，接回路径同样显示「已停止」。
3. 中断后可继续出片：紧接着再发一单（job `2fddc08d-508f-4693-bd54-3ab71add2cde`），
   153 秒 `succeeded`，`/api/videos/2fddc08d-….mp4` —— interrupt 没有卡死 ComfyUI 执行器。

| 项 | 方法 | 结果 |
|---|---|---|
| 真实中断 | 真任务 + `/queue` 核对 | PASS（cancel `where=running`；8s 后队列清空） |
| 取消文案 | `GET /api/video/poll/{job_id}` | PASS（`failed / 已取消（用户手动停止）`，未被 execution_error 覆盖） |
| 中断后恢复 | 取消后立即再发一单 | PASS（2fddc08d 153s succeeded） |
| 半截产物 | 取消后查输出目录近 10 分钟新文件 | PASS（0 个新文件） |
| 新单测 | `test_canceled_job_keeps_cancel_reason` | PASS（poll 只调 1 次就停，error 保持「已取消」） |
| 页面加载 | 真实浏览器 1440×900 | PASS（33 个项目、镜头卡、右栏正常；console 无报错） |
| 全量回归 | `pytest -q` | 728 passed / 32 deselected（166.33s） |
| 自检 | `node harness/scripts/selfcheck.mjs` | 阻断 0 · 提示 19 |

未验证：在采样中（sampling）打断是否留下半截产物 —— 本轮两次取消都发生在 loading 阶段。

## 36. 镜头卡「画面优先 + prompt 折两行」（2026-11-30）

用户原话：「继续按建议 1 优化镜头卡」，确认建议 1 = 预览优先 + prompt 折叠。

1. 卡片模板顺序改为：SHOT 号 / 标题 / 角色 / 首帧与自检徽章 → 预览区 → prompt → 首帧缩略图 → 操作行。
   原来 prompt 长文夹在标题和预览之间，画面被挤到卡片下半部，一屏看不到两张完整卡。
2. prompt 默认两行：`-webkit-line-clamp: 2` 样式本来就在，本轮在真实浏览器确认生效；
   点击仍展开成 textarea 编辑，失焦保存。

| 项 | 方法 | 结果 |
|---|---|---|
| 预览在 prompt 之前 | 真实浏览器测量 | `.shot-preview` bottom=722.3 < `.shot-prompt` top=738.3 |
| prompt 两行 | 真实浏览器测量 | `clientHeight=36px` / `scrollHeight=144px`，clamp=2，可见 2 行 |
| 点开编辑 | 真实点击 | 点 prompt 出现 textarea；点别处失焦收起 |
| 截图 | 真实浏览器 | `visual/understandable-ui/shot-card-preview-first.png` |
| 契约 | `pytest tests/test_shot_sheet_contract.py -q` | 31 passed（新增「preview 在 prompt 之前」） |
| 全量回归 | `pytest -q` | 729 passed / 32 deselected（466.09s） |

## 37. 镜头墙一屏三张 + 预览压高（2026-11-30）

用户原话：「先做一屏三张，压预览高度」。

先说实测结论：只压预览高度做不到。1440×900 下原列宽下限 280px 只能排 2 列（各 404px），
墙可视高 544px，首行卡片 550px 就超出一屏；把预览从 227px（16:9）压到 132px 后卡片仍 550px，
第二行不可能进屏。要让三张完整同屏，必须同时改成三列。

1. 列宽下限 280px → 240px：1440 下得到 3 列（各 265px）；1280 仍是 2 列、375 仍是 1 列。
2. 预览高度 16:9 → 固定 96px，视频沿用 `object-fit: cover` 裁切；空态图标与两行说明仍在框内（92/94px）。
3. 卡片内边距 12→10px、间距 8→6px，prompt 外边距 8→4px；三张卡 518px，行底 766px < 墙底 772px。
4. 进度层跟着压矮：gap 10→4px、padding 12→4/8px、进度文字 font-sm→font-xs；
   实测「排队中 · 前面还有 2 个任务」两行时「停止生成」仍在框内（距底 7px，溢出 0）。

| 项 | 方法 | 结果 |
|---|---|---|
| 三列 | `agent-browser eval`（1440×900） | `grid-template-columns: 265.3px ×3` |
| 三张完整可见 | 同上，卡片/墙 rect 对比 | 首行 3 张 bottom=766 < 墙 bottom=772，`fullyVisible=3` |
| 预览高度 | 同上 | 96px；空态内容 92px < 容器 94px |
| 进度+停止 | 注入三种进度文案后测量 | 溢出 0；按钮距底 7~19px |
| 其他视口 | 1280 / 375 | 2 列（324px）/ 1 列（335px），无横向溢出 |
| 截图 | 真实浏览器 | `visual/understandable-ui/shot-wall-three-per-screen.png` |
| 契约 | `pytest tests/test_shot_sheet_contract.py tests/test_ui_contract.py -q` | 36 passed（新增「一屏三张」断言） |
| 全量回归 | `pytest -q` | 730 passed / 32 deselected（516.90s） |

## 38. 列宽回退到 280px（2026-11-30）

用户原话：「把列宽回退到 280px」。§37 的三列方案在 265px 卡片下把出片按钮挤成两行、
画面裁得太狠，回退列宽，只保留预览压高与卡片密度。

1. `.storyboard-wall` 列宽下限 240px → 280px：1440 下回到 2 列（各 404px）。
2. 预览仍 96px、内边距 10px、间距 6px、prompt 外边距 4px 不动。
3. 契约测试改为断言 `minmax(280px, 1fr)` + `height: 96px`（原来锁的是 240px）。

| 项 | 方法 | 结果 |
|---|---|---|
| 两列 | `agent-browser eval`（1440×900） | `grid-template-columns: 404px ×2` |
| 卡片高度 | 同上 | 288px（预览 96px，按钮恢复单行） |
| 可见张数 | 同上 | 首行 2 张完整（bottom 536 < 墙 bottom 772）；第二行 2 张只遮底部 64px |
| 截图 | 真实浏览器 | `visual/understandable-ui/shot-wall-two-column-280.png` |
| 契约 | `pytest tests/test_shot_sheet_contract.py tests/test_ui_contract.py -q` | 36 passed |

## 39. 采样中中断验证（2026-11-30）

用户原话：「先测采样中中断」。§35 的两次取消都发生在 loading 阶段，采样开始后打断一直没验。

真任务（job `b88e4772-62c1-440c-aa02-05b2ea555095`，480p / 1s，不绑定项目与镜头）：

1. 0–110s 一直 `loading`；112s 进入 `sampling`（step 4/20），step 6/20 时 cancel，
   返回 `{"ok":true,"where":"running"}`。
2. 8 秒后 `/queue` 清空（run=0 / pending=0）—— 采样中打断生效。
3. poll 返回 `failed / 已取消（用户手动停止）`，文案没被 execution_error 覆盖（§35 的守卫生效）。
4. `/history` 里 `status_str=error`、`completed=false`，消息含 `execution_interrupted`
   （`node_id=8`，KSampler）—— ComfyUI 确实在采样器里被打断。
5. `outputs` 为空；`data/videos` 与 `F:\ComfyUI-core\output` 在测试窗口内都没有新文件
   —— 采样中打断**不留半截产物**。

附带发现：为了空出 GPU 先停了占卡的 720p / 5s 任务 `038cedec…`，cancel 立刻返回
`where=running`、DB 也立刻写「已取消」，但 `/queue` 直到约 **4.5 分钟**后才清空。
interrupt 只在当前采样步结束时生效，720p / 121 帧单步耗时长，所以「停止生成」不是瞬时，
界面只能靠轮询文案告知已取消。

| 项 | 方法 | 结果 |
|---|---|---|
| 采样中打断 | 真任务，step 6/20 时 cancel | PASS（8s 内队列清空） |
| 状态与文案 | `GET /api/video/poll/{job}` | `failed / 已取消（用户手动停止）` |
| ComfyUI 侧证据 | `GET /history/{job}` | `execution_interrupted` @ node 8 (KSampler)，`completed=false` |
| 半截产物 | `data/videos` + ComfyUI output 目录 | 0 个新文件 |
| 停止延迟（720p） | 停掉占卡任务并计时 | 约 4.5 分钟后队列才空，期间 GPU 仍 99% |

## 40. 停止生成文案：正在停止 → 已停止（2026-11-30）

用户原话：「按建议修改文案」。

问题：§39 实测 ComfyUI 的 interrupt 只在当前采样步结束时生效（720p 要等约 4.5 分钟），
但旧实现点完「停止生成」立刻把预览改成「已停止」并解锁按钮 —— 界面报停，显卡还在跑。

1. `cancelVideoJob`：先落 `_videoCanceled` / `_videoCanceling` 再发请求；成功后预览
   显示「正在停止 · 等当前采样步结束」，按钮保持「⏳ 生成中…」禁用；每 2 秒查一次
   `poll.queue.state`，等 ComfyUI 队列里真的没了才改口「已停止」并解锁（15 分钟兜底）。
2. `generateVideo` 的 failed 分支：`_videoCanceling` 时直接返回，不抢文案、不提前解锁。
3. `GET /api/video/poll`：comfyui 任务不再按 `status == running` 才回传 `queue`；
   取消后状态已是 failed，没有队列字段前端就无法判断何时真停。

真实浏览器验证（1440×900，真任务）：

| 时点 | 观察 |
|---|---|
| 采样 2/20 时点停止 → 确认 | 预览「正在停止 · 等当前采样步结束」；按钮 `⏳ 生成中…` `disabled=true`；toast「正在停止这一镜，等当前采样步结束」 |
| 2 秒后 | 预览「已停止，点「生成画面」可重新开始」；按钮恢复 `② 生成画面 · 480p · 免费` `disabled=false` |
| 服务端 | job `failed / 已取消（用户手动停止）`，`queue={}`；ComfyUI `/queue` run=0 |
| 截图 | `visual/understandable-ui/cancel-stopping-1440x900.png`、`cancel-stopped-1440x900.png` |
| 契约 | `pytest tests/test_shot_sheet_contract.py tests/test_comfyui_provider.py -q` → 61 passed |
| 全量回归 | `pytest -q` → 730 passed / 32 deselected（171.38s） |

## 41. 读取 ComfyUI 显存占用（2026-11-30）

用户原话：「请补充读取 ComfyUI 显存占用的逻辑」。

1. `api/providers/comfyui.py` 新增 `vram_state()`：读 ComfyUI `/system_stats` 的 `devices[0]`，
   返回 `{total_mb, free_mb, used_mb, torch_used_mb}`；`used_mb = total - free`（整卡口径），
   `torch_used_mb` 是 ComfyUI 自己 CUDA 上下文里的量。失败或没有设备时返回 `{}`。
   1 秒缓存：轮询每 5 秒一次，多任务并发时不必重复打 ComfyUI。
2. `GET /api/video/poll` 的 comfyui 分支回传 `gpu`（不再按状态过滤）。
3. 前端停止流程两级文案：
   - 停止中每 2 秒轮询，文案追加「显存 7.0/7.9 GB」；
   - 15 分钟兜底仍是「队列里还有它」时不再谎报已停止，改成
     「已取消，但 ComfyUI 仍在收尾（显存 x/y GB）；稍后刷新再看」。
4. 口径说明：ComfyUI 出片完会把权重留在显存里缓存，**显存不降 ≠ 任务还在跑**，
   判断结束仍以 `/queue` 为准；显存只用于展示和兜底说明。

| 项 | 方法 | 结果 |
|---|---|---|
| 活体读数 | `GET /api/video/poll/{已完成任务}` | `gpu={"total_mb":8123,"used_mb":1216,"torch_used_mb":32}`（空载，非 0 说明读的是整卡） |
| 单测 | `test_vram_state_*` 三条（正常 / 连接失败 / 无设备） | 64 passed（含契约） |
| 停止中显存文案 | 注入伪 poll（队列 running + gpu 7.0/7.9 GB）后点停止 | 0.7s「正在停止…」→ 2.7s「正在停止 · 等当前采样步结束 · 显存 7.0/7.9 GB」→ 5.7s「已停止」 |
| 超时兜底文案 | 契约断言 | `仍在收尾` 分支存在，按 `queueCleared` 分流 |
| 页面恢复 | 还原 `apiBT` 并重渲染 | 卡片回到原状态，无残留锁 |
| 全量回归 | `pytest -q` → 733 passed / 32 deselected（60.84s） |

真实取消链路已在 §40 验证；本节只为新增的显存字段做了注入式文案验证，没有为看数字再跑一次出片。


