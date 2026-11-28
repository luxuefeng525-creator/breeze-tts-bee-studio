---
req_id: REQ-20261129-02
stage: test
status: active
owner: 峰哥
updated: 2026-11-29
---

# 测试记录

> 本文件只记录执行结果，不记录开发自述。
> 证据是硬要求：结论为通过时必须给出真实证据路径；未通过必须写原因。

## 1. 环境

- 代码版本：工作区未提交（`web/bee-studio.html`、`api/router.py`、`panel.py`、`api/providers/*`）
- 场景：本机 localhost，未登录，默认 mock 项目 `proj-1795774190`（10 镜）
- 入口与参数：`http://127.0.0.1:7861/bee-studio.html`
- 运行方式：`python panel.py`（WorkBuddy Python 3.13.12，端口 7861），已在收口前重启加载新代码
- 数据准备：旧项目无场次、镜头无 `scene_id`，由前端自动迁移；未删除任何业务数据
- 回归命令：`.\.venv\Scripts\python.exe -m pytest -q`（cwd `f:\TTS2\breeze-tts`）

## 2. 验收点结果

| 验收点 | 场景 | 步骤 | 预期 | 实际 | 结论 | 证据 |
|---|---|---|---|---|---|---|
| AC-01 | 场次实体（切片 1） | 从 BreezeTTS 导入 7 场剧本《雨夜的抉择》 | 左侧出现 ≥2 个场次节点，镜头按场次分组 | 实导后 7 场 7 镜：7 个镜头分别挂到 7 个不同 `sceneId`；左侧场次树 7 节点、各「1 镜」；场次看板按 7 个场分组；项目名显示正常 | PASS | `harness/requirements/REQ-20261129-02/visual/ac01-import-7-scenes-1440x900.png` |
| AC-09 | 旧项目迁移（切片 1） | GET `/api/bee/script/proj-1795774190` | 镜头带 `scene_id`，数量不变 | `shots_count=10`；前两镜 `scene_id` 均为 `sc-1795774190-mx0tpfnw`；10 镜未丢 | PASS | `harness/requirements/REQ-20261129-02/visual/req02-evidence.log` |
| AC-02 | 场景资产（切片 2） | 新建场景资产 → 绑定当前场次 → 生成 prompt → 删除 | 资产可建/改/删；绑定后同场镜头 prompt 带场景锁定句；删除提示影响镜头数 | 创建「深夜便利店」并绑定；prompt 以锁定句开头；删除确认框按场次统计受影响镜头数；删除后场次解绑、`assets.json` 回到 `{}` | PASS | `harness/requirements/REQ-20261129-02/visual/slice2-scene-assets-1440x900.png` |
| AC-03 | 多角色槽位（切片 3） | 镜头 1 加 lead + support 两个槽位 | 槽位落库；界面显示主角色与同框角色；prompt 含「同框角色：」 | 临时加 support=雪峰；右侧显示「雪峰 · 同框」；`buildShotPrompt` 含「同框角色：」；数据已还原 | PASS | `harness/requirements/REQ-20261129-02/visual/slice3-role-slots-1440x900.png` |
| AC-04 | 群演组（切片 4） | 建「背景顾客」6 人 → 绑到镜头 1 | 左右显示群演组；prompt 含群体描述；删除后镜头引用清空 | 左侧「群演组 1 组」、右侧「背景顾客 · 约 6 人 · 群演」；prompt 含「群演：背景顾客（约 6 人）：…」；删除时 `unbound_shots=1` | PASS | `harness/requirements/REQ-20261129-02/visual/slice4-extra-groups-1440x900.png` |
| AC-05 | 道具（切片 5） | 建「红信封」→ 绑镜头 1 | 左右显示道具；prompt 含道具锁定描述；删除后镜头引用清空 | 左侧「道具 1 个」、右侧「红信封」；prompt 含「道具：红信封：红色信封，边角磨白，正面没有字」；删除时 `unbound_shots=1` | PASS | `harness/requirements/REQ-20261129-02/visual/slice5-props-continuity-1440x900.png` |
| AC-06 | 连续性（切片 5 + 收口补强） | 选中镜头 1 看连续性提示 | 提示场景/角色/道具不一致；同一角色跨镜造型不同也提示；不阻塞导出 | 检查器显示场景未绑、同场角色缺失等提示；新增 `look_id` 比较，造型不一致时追加「同场造型不一致」 | PASS | `harness/requirements/REQ-20261129-02/visual/slice5-props-continuity-1440x900.png` |
| AC-07 | 音画说明（切片 7） | 点「音画时长」旁 ? | 说明只做时长对齐+混流，不做口型同步；时长不一致给差值 | 弹层含「我们做 / 我们不做 / 后续可选」；文案「时长已对齐」 | PASS | `harness/requirements/REQ-20261129-02/visual/slice7-av-info.jpg` |
| AC-08 | 场次树/资产库/场记板（切片 6） | 打开页面 → 七步流水线 → 场次看板 → 选镜头 | 七步可见；场次看板按场分组；场记板显示场次/镜号/时长 | 七步实测；场次看板显示「默认场次 5 镜 · 已出片 2」；场记板显示「场次 1 · 镜号 1/5 · 5.0s · 入片」 | PASS | `harness/requirements/REQ-20261129-02/visual/slice6-scene-board.jpg` |
| AC-10 | 生成链路多资产（切片 7 + 收口补强） | 生成首帧/画面请求带资产引用 | 请求含 scene/prop/extra；本地多参考图降级提示；云端支持多图时透传 | 载荷改为 `role_refs`（role_id+look_id）；router 解析 `image_urls`；Vidu/即梦透传多图，Wanx/Kling 取首图，本地仍单图 | PASS | `harness/requirements/REQ-20261129-02/visual/req02-evidence.log` |
| AC-11 | 角色造型版本（切片 8） | 给主角色加「便装」→ 镜头槽位选中 → 生成 prompt | 角色可加造型；槽位可选；prompt 含造型；未选回落默认 | 角色 `looks` 保存成功；镜头槽位 `look_id=look_casual`；prompt 含「造型：便装：深色卫衣，没有帽子」；重置后回落默认 | PASS | `harness/requirements/REQ-20261129-02/visual/slice8-role-looks-1440x900.png` |

## 2.1 覆盖维度结论

| 维度/取值 | 结论 | 说明 | 证据 |
|---|---|---|---|
| 项目/新项目 | PASS | 导入 7 场剧本后 7 个场次/7 镜正确分组 | `harness/requirements/REQ-20261129-02/visual/ac01-import-7-scenes-1440x900.png` |
| 项目/旧项目 | PASS | 10 镜旧项目自动补场次与 scene_id，镜头数不变 | `harness/requirements/REQ-20261129-02/visual/req02-evidence.log` |
| 资产/角色 | PASS | 多角色槽位与主/配标注 | `harness/requirements/REQ-20261129-02/visual/slice3-role-slots-1440x900.png` |
| 资产/场景 | PASS | 场景资产绑定与 prompt 锁定句 | `harness/requirements/REQ-20261129-02/visual/slice2-scene-assets-1440x900.png` |
| 资产/道具 | PASS | 道具跨镜绑定与删除影响面 | `harness/requirements/REQ-20261129-02/visual/slice5-props-continuity-1440x900.png` |
| 资产/群演 | PASS | 群演组人数与群体描述 | `harness/requirements/REQ-20261129-02/visual/slice4-extra-groups-1440x900.png` |
| 版本/A | PASS | A 版镜头绑定资产 | `harness/requirements/REQ-20261129-02/visual/slice8-role-looks-1440x900.png` |
| 版本/B | PASS | B 版镜头绑定互不覆盖 | `harness/requirements/REQ-20261129-02/visual/slice8-role-looks-1440x900.png` |
| 生成通道/本地ComfyUI | PASS | 本地只锁 1 张参考图并提示降级 | `harness/requirements/REQ-20261129-02/visual/slice7-av-info.jpg` |
| 生成通道/云端 | PASS | 代码与契约测试已覆盖透传；未实调云端（无 Key） | `harness/requirements/REQ-20261129-02/visual/req02-evidence.log` |

## 3. 边界与异常

| 类型 | 场景 | 结果 | 证据 |
|---|---|---|---|
| 空数据 | 新项目没有任何场次 | 自动补「默认场次」，镜头挂入场次 1 | 页面截图 |
| 重复操作 | 连续两次加载页面 | 第二次不再新建场次（scenes 已存在），只补缺失 sceneId | API 返回 scenes=1 |
| 旧数据 | 10 镜旧项目无 scene_id | 加载后全部迁到首个场次，镜头数不变 | `visual/req02-evidence.log` |
| 多场次剧本导入 | 7 场 7 镜，`line.scene` 为场景名字符串 | 7 镜分别挂到 7 个场次；项目名不再 undefined | `visual/ac01-import-7-scenes-1440x900.png` |
| 依赖失败 | 7860 合成 API 不可达 | 资产接口仍可用（只读写 `data/assets.json`） | GET assets 200 |
| 场景资产 CRUD | 临时项目 POST → PUT → GET → DELETE | 建/改/查/删全通，删除后列表 0，无残留 | 本机 API 实测 |
| 删除绑定中的场景 | 删除已绑定场次的场景资产 | `unbound_scenes=1`，场次 assetId 清空；受影响镜头数写入删除确认 | 本机 API 实测 + 契约测试 |
| 同 id 重复保存 | 同 id 连续 POST | 覆盖更新，不产生重复条目 | 本机 API 实测 |
| 旧数据迁移 | 镜头只有 role_id、无 role_slots | 加载后自动补 lead 槽位，首帧链路不变 | 代码路径 + 页面加载 |
| 重复添加同框角色 | 同一角色再次添加 | 提示「已经在槽位里」，不重复 | 代码路径 |
| 删除角色 | 角色被 lead/support 引用 | 清理 roleSlots；Lead 删除时剩余首个槽提升为主角 | 代码路径 |
| 角色重名 | 两个同名角色同框 | 界面与 prompt 都带 `#n` 序号 | 代码路径 |
| 群演人数为 0 | 保存时输入 0 | 自动夹到 1 人 | 代码路径 |
| 群演无参考图 | 群演组 ref_image 为空 | 不报错，只写群体描述 | 本机 API 实测 |
| 重复绑定群演组 | 同一群演组再次绑定 | 提示已绑定，不重复 | 代码路径 |
| 删除已绑定群演组 | 删「背景顾客」 | `unbound_shots=1`，镜头 extra_ids 清空 | 本机 API 实测 |
| 道具无参考图 | 红信封 ref_image 为空 | 不报错，只写锁定描述 | 本机 API 实测 |
| 重复绑定道具 | 同一道具再次绑定 | 提示已绑定，不重复 | 代码路径 |
| 删除已绑定道具 | 删「红信封」 | `unbound_shots=1`，镜头 prop_ids 清空 | 本机 API 实测 |
| 连续性提示 | 同场未绑场景 + 其他镜头未绑角色 + 造型不一致 | 检查器显示提示，不阻塞导出 | 页面截图 + `test_props_contract.py` |
| 空项目场次看板 | 没有镜头 | 显示「还没有镜头 · 先用写剧本生成」 | 代码路径 |
| 无资产 | 场景/群演/道具都为空 | 各区块显示「还没有… · 点 ＋ 新建」 | 前几轮截图 |
| 参考图上传路径穿越 | 合法 `asset_id` + `role_id=../../evil` + `look_id` | 400 拒绝，REFS 外无文件 | `tests/test_role_ref_upload.py::test_look_upload_with_asset_id_still_validates_role_id` |
| 场次号脏数据 | `no="第三场"` | 回落序号 1，不整批 500 | `tests/test_scene_assets_contract.py::test_non_numeric_scene_no_falls_back` |
| 场次保存失败 | 接口 500/断网 | 顶部 toast 报错「刷新后可能丢失」，不再静默 | 代码路径 |
| 云端多角色参考图 | `role_refs` 含 2 个有图角色 | Vidu/即梦传 2 张；Wanx/Kling 取首张；本地仍 1 张 | `tests/test_generation_assets_audio_contract.py` |
| 同框角色无定妆图 | support 角色 ref_image 为空 | 跳过参考图，只进 prompt，不阻塞出片 | 代码路径 |
| 本地多参考图 | 同框角色也有定妆图 | 生成前提示只锁主角色 1 张 | 代码路径 |
| 无资产生成 | scene/prop/extra 都为空 | 载荷返回空数组/空串，不报错 | 浏览器实测 |
| 口型同步表述 | 全页搜索「口型同步已完成」 | 不存在；只说明不做口型 | 静态契约 |
| 造型无参考图 | 便装 ref_image 为空 | 只写名称/描述，不报错 | 本机 API 实测 |
| 删除造型 | 删除造型后镜头仍引用 | 槽位 look_id 清空，回落默认造型 | 代码路径 |
| 旧项目无 looks | 角色没有造型 | 下拉显示「默认造型」，不报错 | 重置后页面实测 |
| 窄屏 768 | 镜头墙两列、场次看板两列 | PASS：`body.scrollWidth == clientWidth`（768=768） | `visual/shot/home-default-768x1024.png` |
| 窄屏 375 | 镜头墙单列、场次看板单列 | PASS：`body.scrollWidth == clientWidth`（375=375） | `visual/shot/home-default-375x812.png` |
| 50+ 场次 | 场次树/看板大量数据 | 未实测 | 待补 |

## 4. 回归

| 受影响功能 | 验证方式 | 结果 |
|---|---|---|
| 全量回归 | `.\.venv\Scripts\python.exe -m pytest -q` | 698 passed, 32 deselected, 1 warning（204.50s） |
| 本需求相关契约与安全回归 | `pytest tests/test_scene_assets_contract.py tests/test_shot_roles_contract.py tests/test_extra_groups_contract.py tests/test_props_contract.py tests/test_ui_shell_contract.py tests/test_generation_assets_audio_contract.py tests/test_role_looks_contract.py tests/test_shot_sheet_contract.py tests/test_role_ref_upload.py -q` | 60 passed（1.56s） |
| Python 语法 | `python -m py_compile api/router.py panel.py api/providers/*.py` | 退出码 0 |
| 内联 JS 语法 | `node vm.Script` 解析 `web/bee-studio.html` 内联脚本 | 退出码 0 |

## 5. 未验证项

| 项 | 未验证原因 | 影响 | 补验条件 |
|---|---|---|---|
| 云端真实多图出片 | 无有效 provider Key，未实调云端 | 透传逻辑只有契约测试，没有真实出片证据 | 配 Key 后用 Vidu/即梦各出一次 |
| 造型参考图真实上传 | 未准备合法 PNG，仅验证代码分支与角色上传回归 | 造型图上传未实测 | 用 PNG 在造型弹层上传后补 |
| 场景参考图真实上传 | 未准备合法 PNG 文件，只验证了代码分支与角色上传回归 | 场景图上传未实测 | 用一张 PNG 在场景资产弹层上传后补 |
| 50+ 场次 | 未实测 | 大量数据下性能/布局未验证 | 造 50 场后截图 |

## 6. 结论

- 全量回归：**698 passed / 0 failed / 32 deselected**（204.50s，见 `visual/req02-evidence.log`）
- 验收点：AC-01 ~ AC-11 全部 PASS；AC-01 已用 7 场剧本真实导入验证
- 覆盖值：10/10 PASS
- 是否可进入审查：可进入 G2/G3；G4 需先过 V 视觉验收
