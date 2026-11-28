---
req_id: REQ-20261128-06
stage: design
status: active
owner: 峰哥
updated: 2026-11-28
---

# 方案设计

## 1. 现状

- 相关入口：仓库根 `test_panel.py`（36KB）由 pytest 默认收集；`base_url` 夹具在进程内真起面板，合成类用例直连 7860。
- 现有数据流：`pytest -q` → 收集 `test_panel.py` + `tests/` → 合成用例依赖本机 GPU 与 7860 冷启动/换模型。
- 现有同类实现：`_req` 已为 409 留了 `TTS_ALLOW_BUSY_SKIP` 逃生口，但 `RemoteDisconnected` 无兜底。

## 2. 方案

| 方案 | 做法 | 优点 | 代价 | 结论 |
|---|---|---|---|---|
| A | `pytest.ini` 注册 `real_tts` 标记 + `addopts = -m "not real_tts"`，给 15 条合成用例加装饰器 | 默认套件确定性；命令行 `-m real_tts` 可覆盖；零新依赖 | 默认套件不再覆盖合成回归，需要单独跑 | 选用 |
| B | 只用 `-k` / `--deselect` 在文档里写命令 | 不改代码 | 靠人记命令，迟早漏跑或误跑 | 否决 |
| C | 引入 `pytest-rerunfailures` 自动重试 | 表面变绿 | 掩盖真实不稳定；新增依赖 | 否决 |

选定：方案 A。

## 3. 模块与改动点

| 文件/模块 | 改动 | 原因 |
|---|---|---|
| `pytest.ini` | 新增：`markers` + `addopts` | R-01/R-03 |
| `test_panel.py` | 15 个测试函数加 `@pytest.mark.real_tts` | R-02 |

## 4. 接口与数据结构

```text
输入：pytest 命令行（-m real_tts 可选）
输出：默认套件退出码；-m real_tts 时只收集 15 条
存储：无
```

## 5. 权限与边界

- 谁能触发：开发者本机。
- 越权处理：不适用。
- 只读边界：测试选择，不读写业务数据。

## 6. 影响面

- 调用方：任何跑 `pytest` 的人 / agent。
- 共享状态：无。
- 兼容性：`pytest tests/...` 指定文件运行时同样受 `addopts` 影响（会排除标记用例）；需要时加 `-m real_tts`。

## 7. 回退思路

- 回退触发条件：默认套件漏掉必须常跑的真实回归。
- 回退步骤：删掉 `pytest.ini` 的 `addopts` 一行（标记与注册保留），即恢复原来的全量执行。

## 8. 未决问题

| 问题 | 影响 | 待定方 |
|---|---|---|
| 是否要一个 `make smoke-tts` 之类的一键入口 | 便利性，不影响正确性 | 峰哥 |
