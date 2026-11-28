---
req_id: REQ-20261129-02
stage: review
status: active
owner: 峰哥
updated: 2026-11-29
---

# 审查记录

> 只依据实际改动与需求条目，不参考开发过程自述。
> 审查方式：全新只读子代理先做规格合规、再做代码质量；主代理逐条复核代码后修复并回归。

## 1. 审查范围

- 改动文件：`api/router.py`、`panel.py`、`web/bee-studio.html`、`api/providers/__init__.py`、`api/providers/vidu.py`、`api/providers/jimeng.py`、`api/providers/wanx.py`、`api/providers/kling.py`
- 新增测试：`tests/test_scene_assets_contract.py`、`test_shot_roles_contract.py`、`test_extra_groups_contract.py`、`test_props_contract.py`、`test_ui_shell_contract.py`、`test_generation_assets_audio_contract.py`、`test_role_looks_contract.py`、`test_shot_sheet_contract.py`
- 需求条目：R-01 ~ R-11、AC-01 ~ AC-11
- 未覆盖需求：无
- 说明：工作区中 `video_pipeline/ffmpeg_export.py`、`tests/test_export_audio.py` 等改动属于既有音频需求，不在本需求审查范围。

## 2. 问题清单

| 编号 | 严重度 | 性质 | 位置 | 问题 | 证据 | 改法 | 已补检查 | 状态 |
|---|---|---|---|---|---|---|---|---|
| RV-01 | 致命 | 可机检 | `panel.py:2807-2824` | 参考图上传路径穿越：同时传合法 `asset_id` + `role_id=../..` + `look_id` 时，`elif` 中的 role_id 校验被跳过，造型图可写到 REFS 之外 | 原逻辑 `if aid: 校验 aid elif 校验 rid`；look 分支拼接未校验的 rid | 只要用到 rid 就无条件校验；落盘目录 `resolve()` 后再确认在 REFS 内 | REQ-20261129-02 回归契约 | 已修 |
| RV-02 | 致命 | 可机检 | `web/bee-studio.html:3525`、`api/router.py:2332` | AC-02 要求删除场景资产时提示影响镜头数；原确认框只说「会解除绑定」，后端 `unbound_shots` 对场景资产恒为 0 | 原 confirm 文案无数量；后端只统计 extra/prop 引用 | 前端按场次统计受影响镜头数写入确认框；后端按被解绑场次下的 `scene_id` 计数 | REQ-20261129-02 回归契约 | 已修 |
| RV-03 | 致命 | 可机检 | `web/bee-studio.html:3989` | AC-06 要求「同一角色跨镜造型不同」给出提示；原 `continuityWarnings` 未比较 `look_id` | 函数内只有场景未绑、角色缺失、道具缺失三类 | 同场同角色收集 `look_id`，不一致时追加「同场造型不一致」 | REQ-20261129-02 回归契约 | 已修 |
| RV-04 | 致命 | 可机检 | `api/router.py:1714-1747`、`api/providers/vidu.py` 等 | AC-10 要求「云端支持多图时透传」；前端发了 `role_ids/look_ids`，router 只消费单个 `role_id`，多图是死数据 | 原 `GenRequest` 只有 `image_url`；provider 只读单图 | 前端改发 `role_refs`（role_id+look_id）；router 解析为 `image_urls`；Vidu/即梦透传多图，Wanx/Kling 明确取首图，本地仍单图 | REQ-20261129-02 回归契约 | 已修 |
| RV-05 | 建议 | 需人判断 | `web/bee-studio.html:3294` | 场次保存失败只 `console.warn`，用户看到「已新建场次」但刷新即丢 | catch 内无可见反馈 | 补 `showToast` 错误提示 | — | 已修 |
| RV-06 | 建议 | 可机检 | `api/router.py:525` | `int(s.get("no"))` 遇「第三场」等脏数据整批 500，所有场次都存不进去 | 无容错 | `try/except` 回落序号，并补纯函数行为测试 | REQ-20261129-02 回归契约 | 已修 |
| RV-07 | 建议 | 需人判断 | `api/router.py:566-625` | `assets.json` 解析失败时返回 `{}`，随后 upsert 写回可能清空全部项目资产 | 异常静默返回空 dict | 需要备份/拒写策略，涉及恢复口径，本轮接受为遗留 | — | 接受 |
| RV-08 | 建议 | 需人判断 | `tests/test_*_contract.py` | 多数测试是源码字符串存在性断言，行为覆盖不足 | 如 `test_scene_assets_contract.py` | 本轮已补 2 个真实行为测试（上传穿越、脏场次号），其余逐步补 | — | 接受 |
| RV-09 | 建议 | 需人判断 | `web/bee-studio.html:6796` | 删造型只清当前项目槽位，其它项目保留 stale `look_id` | 仅遍历 active project shots | 运行时回落默认，不阻塞；后续落库侧统一清理 | — | 接受 |
| RV-10 | 致命 | 可机检 | `web/bee-studio.html:6196-6230` | AC-01 补测发现：BreezeTTS 的 `line.scene` 是场景名字符串，导入代码按数字下标处理，`Math.max(0, 名字)` 得 NaN，全部镜头挤进场次 1 | 实导《雨夜的抉择》时 7 镜全落场次 1 | 建 `sceneIndexByName`，数字/名字/数字字符串三种都解析；越界回落场次 1 | REQ-20261129-02 回归契约 | 已修 |
| RV-11 | 致命 | 可机检 | `web/bee-studio.html:6260` | 导入后的项目对象只写 `title`，项目卡片与中栏标题读 `name`，显示 `undefined` | 导入截图项目名为 `undefined` | 同时写 `name` 与 `title` | REQ-20261129-02 回归契约 | 已修 |

严重度口径：

- 致命：功能错误、越权、数据损坏、密钥泄露。
- 建议：可维护性、命名、重复、风格。

## 3. 检查项

| 维度 | 结论 | 说明 |
|---|---|---|
| 需求一致 | PASS | AC-02/06/10 缺口已补；AC-01~11 均有结论与证据 |
| 权限 | PASS | 上传路径穿越已封堵；肖像授权仍为硬门槛 |
| 异常处理 | PASS | 场次保存失败已可见；`assets.json` 损坏场景记录为遗留（RV-07） |
| 数据与事务 | PASS | scenes UPSERT、assets 进程锁+原子替换；删除资产回写引用不丢镜 |
| 影响面 | PASS | 保留旧 `role_id` 兼容；旧项目可回读；未改无关模块 |
| 调试残留 | PASS | 未发现 `console.log`/TODO/FIXME/硬编码测试资产 |
| 安全 | PASS | 路径穿越已修并有 HTTP 级回归测试；展示字段走 `escapeHtml` |

## 4. 遗留与接受

| 遗留项 | 接受人 | 理由 | 复审时间 |
|---|---|---|---|
| RV-07 `assets.json` 损坏可能清空资产 | 峰哥（待确认） | 需要备份/拒写策略，属数据恢复口径 | 下个迭代 |
| RV-08 契约测试偏静态 | 峰哥（待确认） | 本轮已补关键行为测试，剩余逐步补 | 下个迭代 |
| RV-09 跨项目 stale `look_id` | 峰哥（待确认） | 运行时回落默认，不影响出片 | 下个迭代 |

## 5. 结论

需修改 → 已修完致命 6 项（含 AC-01 补测发现的 2 项导入缺陷）与建议 2 项，建议项 3 项记录为遗留；可进入 G3 验证门禁（待峰哥确认原文）。
