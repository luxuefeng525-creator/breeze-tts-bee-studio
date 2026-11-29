---
req_id: REQ-20261129-01
stage: release
status: active
owner: 峰哥
updated: 2026-11-29
---

# 发布与回退

## 1. 发布内容

| 项 | 内容 |
|---|---|
| 变更摘要 | Bee Studio 逐镜拍摄清单工作台（R-01~R-09 / AC-01~AC-09）：清单表驱动时间轴、首帧审片闸门、逐镜自检、屏幕大字与字幕导出、A/B 双版本与目标时长、平台参数预设、按序出片、发布清单与指标；含 G3 审查 10 项修复与 V 视觉验收 |
| 涉及模块 | `web/bee-studio.html`、`api/router.py`、`video_pipeline/ffmpeg_export.py`、`tests/`（契约与回归） |
| 配置变更 | 无（未改端口 / 环境变量 / 启动参数） |
| 数据变更 | `scripts.shots_json` 增 `start_sec`、`end_sec`、`caption`、`emotion_color`、`checklist`、`first_frame_status`、`first_frame_url`、`priority`、`version` 九个键（老数据按默认值兜底）；`data/bee_tasks.db` 新增 `ab_metrics` 表（`CREATE TABLE IF NOT EXISTS`，无迁移）；无破坏性变更 |

## 2. 发布前检查

- [x] G3 验证门禁 PASS（2026-11-29 17:35）
- [x] 回退步骤已核对（见 §4）
- [x] 监控点已明确（见 §5）
- [x] 发布窗口：本机单用户，无固定窗口；发布前后各做一次打开验证

## 3. 发布步骤

```text
1. 备份数据：Copy-Item data\bee_tasks.db data\bee_tasks.db.bak-20261129
2. 取代码：git pull origin main（当前应到 951e4cc 或更新）
3. 跑回归：.\.venv\Scripts\python.exe -m pytest -q  → 期望 708 passed / 32 deselected
4. 重启面板：结束现有 panel.py 进程后重新 .\.venv\Scripts\python.exe panel.py
5. 验证点：打开 http://127.0.0.1:7861/bee-studio.html
   - 项目列表正常加载，中栏「清单表」可切换
   - A/B 版切换与目标 18s / 25s 可保存
   - 「⬇️ 字幕」返回 200，且只含当前版
6. 异常处理：若首屏空白或接口 5xx，按 §4 回退
```

## 4. 回退

- 触发条件：发布后出现首屏空白 / 清单表无法保存 / 导出 5xx，且 10 分钟内无法定位
- 回退步骤：

```text
1. git checkout 7c80fe0   # G3 修复前的上一稳定提交
2. 恢复数据（仅在确认库被改坏时）：Copy-Item data\bee_tasks.db.bak-20261129 data\bee_tasks.db -Force
3. 重启面板并打开 bee-studio.html 复验
```

- 数据回滚：`shots_json` 新增键对旧前端无影响，通常不需要回滚库；仅当 `ab_metrics` 写入异常时用备份还原。

## 5. 发布后监控

| 观察项 | 正常范围 | 观察时长 | 异常动作 |
|---|---|---|---|
| `/api/bee/scripts` 响应 | 500ms 以内 | 发布后 10 分钟 | 查 DB 锁 / 回退 |
| 浏览器控制台报错 | 0 条 error | 打开与切换清单表各一次 | 记录并定位，必要时回退 |
| 清单保存 | autosave 提示「已保存」 | 改一镜时长后 | 查 `/api/bee/script/{id}/shots` 状态码 |
| 字幕 / 成片导出 | 200 且文件非空 | 各做一次 | 回退 |

## 6. 验收

- 验收人：峰哥
- 验收时间：2026-11-29
- 结论：通过（G2 全量 703→708 回归、G3 审查 10 项修复、V 视觉验收 5 张矩阵均 PASS；发布后按 §5 监控）
