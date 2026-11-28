---
req_id: REQ-20261129-02
stage: release
status: active
owner: 峰哥
updated: 2026-11-29
---

# 发布与回退

## 1. 发布内容

| 项 | 内容 |
|---|---|
| 变更摘要 | Bee Studio 增加场次实体、场景/道具/群演资产、多角色槽位、角色造型、连续性提示、七步流水线、场记板、生成链路多资产与音画边界说明 |
| 涉及模块 | `web/bee-studio.html`、`api/router.py`、`panel.py`、`api/providers/*`、`tests/test_*_contract.py` |
| 配置变更 | 无新增必填配置；云端多图透传需原有 provider Key，参考图跨公网仍需 `BEE_PUBLIC_BASE` |
| 数据变更 | 新增 `scenes` 表（SQLite `data/bee_tasks.db`）；新增 `data/assets.json`；`scripts.shots_json` 扩展字段，旧 `role_id` 继续保留 |

## 2. 发布前检查

- [x] 全量 pytest 通过（698 passed / 32 deselected）
- [x] 全量 Python `py_compile` 与前端内联 JS 语法检查通过
- [x] 回退步骤已核对（见第 4 节）
- [x] 监控点已明确（见第 5 节）
- [x] G3 验证门禁 PASS（峰哥 2026-11-29 05:29 确认）
- [x] V 视觉验收通过（峰哥 2026-11-29 05:29 确认）
- [ ] 发布窗口已确认

## 3. 发布步骤

```text
1. 在 breeze-tts 目录运行 .\.venv\Scripts\python.exe -m pytest -q，确认 698 passed、0 failed
2. 运行 .\.venv\Scripts\python.exe -m py_compile api/router.py panel.py，确认退出码 0
3. 停掉占用 7861 的 panel.py 进程，再运行 python panel.py 重新加载 router/panel
4. 打开 http://127.0.0.1:7861/bee-studio.html，确认左侧场次树、资产库、右侧场记板可见
5. 选一个镜头，确认生成首帧/画面请求体包含 role_refs / prop_ids / extra_ids / scene_asset_id
6. 异常处理：任一步失败立即停止发布，按第 4 节回退
```

## 4. 回退

- 触发条件：旧项目打开后镜头丢失；场次/资产接口连续 500；生成链路因多图字段报错；面板无法启动
- 回退步骤：

```text
1. 停止 7861 面板进程
2. 将 web/bee-studio.html、api/router.py、panel.py、api/providers/* 回退到发布前版本
3. 保留 data/assets.json 与 scenes 表不删（新表不影响旧链路）
4. 重新启动 python panel.py，打开旧项目确认镜头数与 role_id 正常
5. 验证点：旧项目镜头数不变、首帧/画面生成可正常发起
```

- 数据回滚：无需删除数据；`scenes` 表与 `assets.json` 可保留，旧链路只读 `scripts.shots_json.role_id`

## 5. 发布后监控

| 观察项 | 正常范围 | 观察时长 | 异常动作 |
|---|---|---|---|
| 面板启动与首页加载 | HTTP 200，无 JS 报错 | 10 分钟 | 回退前端与 router |
| 旧项目镜头数 | 与发布前一致 | 首次打开 | 立即回退并导出 shots_json 核对 |
| 场次/资产接口 | 200，无 500 | 30 分钟 | 回退 router/panel |
| 生成请求 | 带 role_refs，且 provider 接受载荷 | 首个生成任务 | 回退到单图 image_url |
| 导出成片 | 有音轨、时长不变 | 首个导出任务 | 回退 ffmpeg 相关改动 |

## 6. 验收

- 验收人：峰哥
- 验收时间：2026-11-29 05:56
- 结论：通过，同意发布（G1~G4 + V 全绿）
