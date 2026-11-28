# 接手指南（引擎自动生成，勿手改）

- 生成时间：2026-11-28 23:38
- 需求：REQ-20261128-03
- 当前阶段：test
- 项目：F:\TTS2\breeze-tts

## 1. 现在做到哪
- 验收点：3/3 有结论与证据
- 未过：无
- 覆盖取值：未声明

## 2. 门禁最新结论
- G1: PASS
- G2: PASS
- G3: 未开始
- G4: 未开始
- 最近执行：G2 PASS（2026-11-28 23:38）

## 3. 阻塞
- 无

## 4. 下一步（来自 state.md）
- 1. G3 独立只读审查（本单 L1 多文件，需审 diff）
- 2. G4 发布门禁 + 人确认
- 3. 两关过后把 stage 置 done，HANDOFF 指向下一包

## 5. 接手三步
1. 读本文件与 `harness/requirements/REQ-20261128-03/state.md`
2. 跑 `node harness/engine/harness.mjs status REQ-20261128-03` 与 `probe` 确认通道
3. 按「下一步」做；门禁只认退出码，禁止凭聊天记忆续接
