---
req_id: REQ-20261128-05
stage: design
status: active
owner: 峰哥
updated: 2026-11-28
---

# 方案设计

## 1. 现状

- 相关入口：`api/providers/comfyui.py` 的 `ComfyUIProvider.generate()`（router 的 `POST /api/video/generate` 与批量端点都会走到）。
- 现有数据流：`generate()` → （仅 I2V）`_flush_comfy_cache()` → `_require_online(2500|700)` → 低于门槛才 `_free_tts_vram()` → 提交 `/prompt`。
- 现有同类实现：`_free_tts_vram`、`_flush_comfy_cache`、`_release_if_idle`、`_gpu_free_mb` 都已存在且被真实出片验证过，本次只是改「什么时候调」。

## 2. 方案

| 方案 | 做法 | 优点 | 代价 | 结论 |
|---|---|---|---|---|
| A | 新增 `_preflight_vram(heavy)`：清缓存 → 按目标值让卡 → 走既有硬门槛 | 改动集中一处；复用已验证的卸载/清理函数；不碰测试锁死的门槛常量 | 重型出片前多等几秒让卡 | 选用 |
| B | 给 7860 加闲置自动卸载 | 卡长期空闲 | 闲置后第一次合成多等约 85 秒，用户可感知 | 否决 |
| C | 改 ComfyUI 启动参数（`--lowvram`/`--reserve-vram`） | 不动业务代码 | 需要重启 8188，且低显存模式会全面变慢，无法按任务分档 | 否决 |

选定：方案 A。

## 3. 模块与改动点

| 文件/模块 | 改动 | 原因 |
|---|---|---|
| `api/providers/comfyui.py` | 新增两个目标常量 + `_preflight_vram()`；`generate()` 改调它 | R-01/R-02/R-03 |
| `tests/test_comfyui_vram_preflight.py` | 新增 4 条用例 | 锁死「什么时候让卡」 |

## 4. 接口与数据结构

```text
输入：generate(req) 里的 is_i2v / engine，决定 heavy 与目标值
输出：无返回值；低于硬门槛时抛 ProviderError（文案沿用既有格式）
存储：无
外部调用：POST 8188/free、POST 7860/v1/model/unload、nvidia-smi 子进程
```

## 5. 权限与边界

- 谁能触发：面板内任何一次出片请求。
- 越权处理：不适用，全部本机。
- 只读边界：不读写业务数据；只在内存里判断显存。

## 6. 影响面

- 调用方：`api/router.py` 的视频生成与批量分支（间接）。
- 共享状态：整卡显存；出片期间语音被暂停（下一次合成自动重载）。
- 兼容性：无接口变化；硬门槛常量保持不变，既有测试不受影响。

## 7. 回退思路

- 回退触发条件：让卡后出片仍失败，或用户不接受语音重载等待。
- 回退步骤：把 `generate()` 里的一行 `_preflight_vram` 换回原来的两行（清缓存 + `_require_online`），或把目标常量调回 2500。

## 8. 未决问题

| 问题 | 影响 | 待定方 |
|---|---|---|
| SVD 是否有独立实测快档值 | 目标值暂用 5200（与 5B 同档，偏保守） | 下次真实出片时补测 |
