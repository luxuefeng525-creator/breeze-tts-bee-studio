---
req_id: REQ-20261128-04
stage: test
status: active
owner: 峰哥
updated: 2026-11-28
---

# 测试记录

> 本文件只记录执行结果，不记录开发自述。

## 1. 环境

- 代码版本：工作区 `f:\TTS2\breeze-tts`（main 基线 `143a250` + 未提交改动）
- 场景：本机现场；7861 面板、7860 TTS、8188 ComfyUI 全部在线（7861 于 23:11 重启、8188 于 23:10 冷启动 145 秒）
- 入口与参数：`.venv\Scripts\python.exe tools\smoke_matrix.py [--json ...]`；失败路径用 `--base/--tts/--comfyui http://127.0.0.1:7999`
- 数据准备：只读 GET，无 DB 写入、无临时文件

## 2. 验收点结果

| 验收点 | 场景 | 步骤 | 预期 | 实际 | 结论 | 证据 |
|---|---|---|---|---|---|---|
| AC-01 | 三服务探测 + 失败路径 | 1. 三服务在线跑一次；2. 全部指向 7999 死端口跑一次 | 在线 3 服务均 PASS；死端口全 FAIL 且退出码 1、无 traceback | 在线 `PASS`；死端口 `PASS 0 · WARN 1 · FAIL 17`，退出码 1 | PASS | `harness/requirements/REQ-20261128-04/logs/smoke-live.json` |
| AC-02 | 四页入口 | 对 `/`、`/bee-studio.html`、`/image-studio.html`、`/video-enhance.html` 各 GET 一次 | 四页 200 且标题标记命中 | 四页均 PASS（53004B / 65536B / 57801B / 15963B） | PASS | `harness/requirements/REQ-20261128-04/logs/smoke-live.json` |
| AC-03 | 只读 API 契约 | 11 个端口逐个 GET，断言 2xx + JSON | 全部 PASS | 重启后 18/18 PASS；重启前 `/api/providers`、`/api/cost/compare` 为 404 | PASS | `harness/requirements/REQ-20261128-04/logs/smoke-live.json` |

## 3. 边界与异常

| 类型 | 场景 | 结果 | 证据 |
|---|---|---|---|
| 空 | 死端口导致连接被拒 | 记 FAIL，继续跑后续项，不抛栈 | `harness/requirements/REQ-20261128-04/logs/smoke-failpath.txt` |
| 超时 / 极端值 | 单次探测 3 秒上限 | 超时转 FAIL 行，整体仍输出汇总 | 同左 |
| 预热 | 7860 返回 503 `{"status":"loading"}` | 判 WARN（适用冷启动 / 让路），不算坏 | 首次现场运行输出 |
| 依赖未就绪 | 8188 未启动 | 默认 WARN；`--require-comfyui` 时 FAIL | 首次现场运行输出（8188 未起时 WARN） |

## 4. 回归

| 受影响功能 | 验证方式 | 结果 |
|---|---|---|
| 现有工具链 | 只新增文件，`tools/` 下既有脚本未改动 | 无影响 |
| 后端 / 前端 | 未改任何产品代码 | 无影响 |
| 顺手验证的现场缺陷 | 重启 7861 前 `/api/providers`、`/api/cost/compare` 404；重启后 200 | 确认为长跑进程模块陈旧，非代码缺陷 |

## 5. 未验证项

| 项 | 未验证原因 | 影响 | 补验条件 |
|---|---|---|---|
| 8188 出片链路真实可用 | smoke 只探 `/system_stats`，不跑一次出片 | 不能证明模型权重齐全 | 需要时单独跑一次真实出片 |

## 6. 结论

- 验收点通过率：3/3
- 现场结果：18 项全 PASS（服务 3 / 页面 4 / API 11），退出码 0
- 是否可进入审查：是
