# coding: utf-8
"""逐镜清单工作台 · 切片 A 的静态守卫（REQ-20261129-01）。

只证明「入口、字段与落库链路还在」，不启浏览器：
- 中栏有「镜头墙 / 清单表」分段与容器；
- 起止时间由 computeShotTimes 统一计算；
- 保存载荷包含清单字段，避免刷新后丢数据。
"""
from __future__ import annotations

import re
from pathlib import Path

HTML = Path(__file__).resolve().parents[1] / "web" / "bee-studio.html"
SRC = HTML.read_text(encoding="utf-8")


def test_center_view_switch_exists() -> None:
    assert 'id="centerViewSeg"' in SRC
    assert 'data-view="wall"' in SRC
    assert 'data-view="sheet"' in SRC
    assert 'id="shotSheet"' in SRC


def test_shot_times_recomputed_in_one_place() -> None:
    assert "function computeShotTimes(" in SRC
    # 加载后与切换视图后都要重算，避免读回旧值
    assert "loaded.forEach(computeShotTimes)" in SRC
    assert "function renderShotSheet(" in SRC


def test_sheet_columns_cover_doc_requirements() -> None:
    for col in ("起-止", "时长", "画面描述", "配音", "语气", "画面大字", "心色", "首帧", "自检", "画面"):
        # 表头允许带 title 等属性（如「心色」的仅记录说明）
        assert re.search(rf"<th[^>]*>{re.escape(col)}</th>", SRC), f"清单表缺少列：{col}"


def test_new_fields_are_persisted() -> None:
    for key in ("version", "start_sec", "end_sec", "caption",
                "emotion_color", "checklist", "first_frame_status",
                "first_frame_url", "priority"):
        assert f"{key}:" in SRC, f"保存载荷缺少字段：{key}"


def test_first_frame_review_gate_exists() -> None:
    # 三态与闸门：未通过不许出片，批量也跳过
    assert "function firstFrameRole(" in SRC
    assert "function ffStatusOf(" in SRC
    assert "先审首帧：通过后才允许生成画面" in SRC
    assert "镜首帧未通过，已跳过" in SRC
    assert 'id="ffModal"' in SRC
    assert 'id="ffApprove"' in SRC and 'id="ffReject"' in SRC


def test_shot_checklist_gate_exists() -> None:
    # 逐镜自检：可增删勾选；未勾完不许导出；重新出片后自检失效
    assert "function renderChecklist(" in SRC
    assert 'id="ckList"' in SRC and 'id="ckAddBtn"' in SRC
    assert "镜自检未勾完，先复检再导出" in SRC
    assert "画面已更新，自检项已重置，请复检" in SRC
    assert "ck-badge" in SRC


def test_caption_rule_and_export_exist() -> None:
    # 屏幕大字：12 字上限、一键拆行、SRT 导出入口
    assert "const CAPTION_MAX = 12" in SRC
    assert "function splitCaption(" in SRC
    assert 'id="capCount"' in SRC and 'id="capSplitBtn"' in SRC
    assert "/api/bee/captions/" in SRC
    assert 'id="exportCaptionsBtn"' in SRC


def test_first_screen_does_not_wait_for_other_loaders() -> None:
    # 项目列表必须先加载，不能再被模型/音色等加载器串住
    assert "projectsLoaded" in SRC
    assert "加载项目中…" in SRC
    idx_sync = SRC.index("syncProjectsFromDB();")
    idx_models = SRC.index("loadAllModels()")
    assert idx_sync < idx_models, "syncProjectsFromDB 必须先于 loadAllModels 启动"


def test_ab_versions_and_platform_preset_exist() -> None:
    assert 'id="versionSeg"' in SRC and 'id="copyVersionBtn"' in SRC
    assert "function switchProjectVersion(" in SRC
    assert "function copyVersionTo(" in SRC
    assert "function applyPlatformPreset(" in SRC
    assert 'id="platformModal"' in SRC and 'id="platformChip"' in SRC
    # 两版必须一起落库，否则切版后另一版丢镜头
    assert "...(proj.versions.A || []), ...(proj.versions.B || [])" in SRC
    # 单镜 3 秒上限提示
    assert "镜超 3s" in SRC


def test_multi_role_voice_sync_and_priority_exist() -> None:
    # 多角色：主角色仍是 lead 槽；换角色必须把首帧打回待审，否则旧图还在
    assert 'id="shotRoleSel"' in SRC and 'id="shotRoleHint"' in SRC
    assert "function renderShotRole(" in SRC
    assert "function syncLeadSlot(" in SRC
    assert "syncLeadSlot(shot, rid); shot.first_frame_status = 'pending'" in SRC
    # 配音：角色默认音色可一键采用
    assert 'id="voiceHint"' in SRC and "function renderVoiceHint(" in SRC
    assert "useRoleVoice" in SRC
    # 音画同步：配音实际时长 vs 镜头时长
    assert 'id="avSyncHint"' in SRC and "function renderAvSync(" in SRC
    # 出片优先级：批量出片按 priority 升序（0 是合法值，不能被 || 当缺省）
    assert 'id="shotPriority"' in SRC
    assert "const _prio = s => Number.isFinite(Number(s.priority)) ? Number(s.priority) : 1" in SRC


def test_publish_metrics_endpoints_exist() -> None:
    # 发布与指标：入口 + 两版指标落库 + 字幕下载
    assert 'id="pubSave"' in SRC and 'id="pubSummary"' in SRC
    assert "function renderPublish(" in SRC
    router = (HTML.resolve().parents[1] / "api" / "router.py").read_text(encoding="utf-8")
    assert "CREATE TABLE IF NOT EXISTS ab_metrics" in router
    assert "/api/bee/metrics/" in router
    assert "def _captions_text(" in router


def test_target_duration_and_trim_exist() -> None:
    """R-05：目标总时长（18/25/自定义）+ 入片隐藏 + 砍尾重排。"""
    # 目标按时长档位展示与切换
    assert "function getTargetDuration(" in SRC
    assert "function setTargetDuration(" in SRC
    assert 'data-target="18"' in SRC and 'data-target="25"' in SRC
    # 隐藏镜头不占时间轴：computeShotTimes 要跳过 hidden
    assert "if (s.hidden) { s.start_sec = null; s.end_sec = null; return; }" in SRC
    # 清单表有入片列与勾选
    assert 'data-action="inc"' in SRC
    assert '<th>入片</th>' in SRC
    # 均分与砍尾
    assert "function distributeDurations(" in SRC
    assert "function trimToTarget(" in SRC
    assert 'data-action="trim"' in SRC and 'data-action="distribute"' in SRC
    # 导出/批量生成必须跳过隐藏镜头
    assert "!s.hidden && (s.videoReady || s.audioUrl || s.prompt)" in SRC
    assert "!s.hidden && !s.videoReady" in SRC


def test_g01_g04_still_gen_and_export_specs_exist() -> None:
    """G-01 首帧静帧生成 / G-02 导出规格 / G-03 转场 / G-04 ASS / G-09 差值。"""
    root = HTML.resolve().parents[1]
    router = (root / "api" / "router.py").read_text(encoding="utf-8")
    ff = (root / "video_pipeline" / "ffmpeg_export.py").read_text(encoding="utf-8")
    # G-01：按镜出静帧，服务端解析角色参考图
    assert 'parts[2] == "first-frame"' in router
    assert "function genFirstFrame(" in SRC
    assert "/api/bee/first-frame/" in SRC
    # G-02/G-03：规格与转场透传
    assert "resolution: exportRes" in SRC and "fade: 0.3" in SRC
    assert "def _size_for(" in ff and "xfade" not in ff  # 用淡入淡出而非 xfade
    assert "fade=t=in" in ff
    # G-04：烧录用屏幕大字 + ASS 样式
    assert "subtitle: s.caption || ''" in SRC
    assert "def build_ass(" in ff
    assert "subtitles=subtitles.ass" in ff
    # G-09：两版差值
    assert "B−A：" in SRC


def test_g06_g10_params_are_labeled_honestly() -> None:
    """G-06 运镜 / G-10 fidelity：本地没有参数，必须标「仅记录 / 不支持」。"""
    assert "fidelity: 'high'" in SRC
    assert "运镜" in SRC and "仅记录" in SRC
    assert "参考图保真度" in SRC and "本地不支持" in SRC
    assert "input_fidelity=high" in SRC
    assert "不会伪造给 ComfyUI" in SRC


def test_g08_emotion_color_is_hint_only() -> None:
    """G-08 心色：只作人工检查提示，不伪造调色能力。"""
    assert "心色仅作人工检查提示" in SRC
    assert 'title="仅作人工检查提示，不参与生成或导出调色"' in SRC


def test_anchor_chain_and_audio_controls_exist() -> None:
    """人物一致性：首帧锚点 + 末帧接续；G-05/G-07：语速与环境音。"""
    root = HTML.resolve().parents[1]
    router = (root / "api" / "router.py").read_text(encoding="utf-8")
    ff = (root / "video_pipeline" / "ffmpeg_export.py").read_text(encoding="utf-8")
    # 出片锚点：审过的首帧优先于角色参考图
    assert "function firstFrameAnchor(" in SRC
    assert "function ffNeedsReview(" in SRC
    assert "image_path: stillPath" in SRC
    # 段间连续：出片后取末帧；下一镜可接上一镜末帧
    assert "function captureLastFrame(" in SRC
    assert 'data-ff="chain-prev"' in SRC
    assert 'parts[2] == "last-frame"' in router
    # G-05/G-07 入口与透传
    assert 'id="platformSpeed"' in SRC and 'id="platformAmbient"' in SRC
    assert "voice_speed: exportSpeed" in SRC and "ambient: exportAmbient" in SRC
    assert "speed=voice_speed" in ff and "def build_ambient(" in ff
    # 视频 URL 必须能映射回本地文件，否则导出是黑屏
    assert '("/api/videos/", "videos")' in router


def test_lock_sentence_and_unified_negative_exist() -> None:
    """人物一致性：项目级角色锁定句 + 统一负面词，出图/出片共用。"""
    root = HTML.resolve().parents[1]
    router = (root / "api" / "router.py").read_text(encoding="utf-8")
    comfy = (root / "api" / "providers" / "comfyui.py").read_text(encoding="utf-8")
    assert "function buildShotPrompt(" in SRC
    assert "function getLockSentence(" in SRC and "function getNegativePrompt(" in SRC
    assert 'id="platformLock"' in SRC and 'id="platformNeg"' in SRC
    # 出片与静帧都要走统一 prompt / 负面词
    assert "prompt: buildShotPrompt(project, shot) || shot.title" in SRC
    assert SRC.count("negative: getNegativePrompt(project)") >= 2
    # 后端负面词透传到本地工作流
    assert 'str(body.get("negative", "") or "")' in router
    assert "req.negative or _NEGATIVE" in comfy


def test_review_fixes_are_landed() -> None:
    """G3 审查修复：拖拽重排落库、检查器编辑落库、批量出片失败汇总、标题转义。"""
    # RV-03：drop 重排后必须重算起止并 autosave，否则刷新丢顺序/时间轴陈旧
    drop = SRC[SRC.index("card.addEventListener('drop'"):]
    drop = drop[:drop.index("wall.appendChild(card)")]
    assert "computeShotTimes(getActiveProject())" in drop
    assert "_debounceAutosave()" in drop
    # RV-04：检查器里 prompt / 音色 / 情绪三类编辑都要触发保存
    insp = SRC[SRC.index("// 检查器里的编辑必须落库"):]
    insp = insp[:insp.index("// -------------------------- Toolbar buttons")]
    assert insp.count("_debounceAutosave()") >= 3
    # RV-05：批量出片要收集成功/失败，不能一律报「完成」
    assert "const ok = await generateVideo(" in SRC
    assert "失败或未完成第" in SRC
    # RV-06：镜头标题与角色名必须转义，不能直插 innerHTML
    assert '<div class="shot-title">${escapeHtml(shot.title)}</div>' in SRC
    assert '<span class="char-dot"></span>${escapeHtml(shot.char)}' in SRC


def test_caption_export_is_version_scoped() -> None:
    """RV-02：A/B 两版同表，字幕导出必须按当前版过滤。"""
    root = HTML.resolve().parents[1]
    router = (root / "api" / "router.py").read_text(encoding="utf-8")
    assert 'qs.get("version"' in router
    assert 'version=ver' in router
    assert 'def _captions_text(shots: list, fmt: str = "srt", version: str = "") -> str:' in router
    assert "version=${ver}" in SRC


def test_export_signature_matches_router() -> None:
    """RV-01：router 透传的导出参数必须在 compose 签名里真实存在。"""
    import inspect
    from video_pipeline import ffmpeg_export
    sig = inspect.signature(ffmpeg_export.compose)
    for p in ("resolution", "fps", "fade", "voice_speed", "ambient"):
        assert p in sig.parameters, f"compose 缺少导出参数：{p}"
    root = HTML.resolve().parents[1]
    router = (root / "api" / "router.py").read_text(encoding="utf-8")
    assert "fps=export_fps" in router and "voice_speed=export_speed" in router
    assert "ambient=export_ambient" in router


def test_emotion_color_and_res_downgrade_are_visible() -> None:
    """RV-07 心色可录入；RV-08 本地降级与手改标记都要如实显示。"""
    assert "const EMOTION_COLORS = ['中性', '暖', '冷', '压抑', '明快'];" in SRC
    assert 'data-action="ecolor"' in SRC
    assert "shot.emotion_color = sel.value" in SRC
    # 芯片按实际出片画幅显示，不照抄预设；手改后清「没改过」的假象
    assert "（本地降级）" in SRC
    assert "分辨率已手改" in SRC
    assert "function _markPlatformResManual(" in SRC
    assert "_markPlatformResManual(getActiveProject())" in SRC


def test_toast_text_is_readable_on_panel() -> None:
    """toast 用深色面板底，必须显式给字色。

    tokens.css 的 .toast 是「浅底深字」反色胶囊；本页只覆盖了背景，
    字色仍继承深色 → 实测 #0F1013 字 on #17181C 底，等于看不见。
    """
    block = SRC[SRC.index(".toast {"):]
    block = block[:block.index("}")]
    assert "color: var(--text)" in block, "toast 未显式指定字色，会继承 tokens.css 的深色字"
    assert "word-break: break-word" in block
    # 长错误不能 3 秒就消失：展示时长按字数放大，并支持点击关闭
    assert "Math.min(12000, Math.max(3200" in SRC
    assert "t.addEventListener('click', (e) => {" in SRC
    # urllib3/堆栈收进「详情」：点详情不关提示，展开时暂停自动消失
    assert "d.className = 'toast-detail'" in SRC
    assert "if (e.target.closest('.toast-detail')) return;" in SRC
    assert "detail.addEventListener('toggle'" in SRC


def test_generation_progress_lives_in_shot_preview() -> None:
    """出片进度必须长在镜头预览里，不能只靠右下角 toast。"""
    assert 'class="gen-progress"' in SRC
    assert "poll.progress" in SRC
    assert "gp-bar" in SRC and "gp-text" in SRC
    assert "3–10 分钟" in SRC
    # 排队时要说清「第几位 + 前面那单跑到哪」，不能只写「排队中」
    assert "排队第 ${q.position} 位" in SRC


def test_global_gen_bar_and_onboarding_exist() -> None:
    """进度条只长在镜头卡的图片区：刷新后后台任务要能接回原来那张卡。

    2026-11-29 用户要求「把进度条移到图片位置」：顶部那条状态条已删除，
    改为 JobResume 按 job.project_id/shot_id 把仍在跑的任务画回对应镜头卡。
    """
    assert 'id="genBar"' not in SRC and "GenBar." not in SRC
    assert "function videoProgress(" in SRC
    assert "const JobResume = (() => {" in SRC
    assert "JobResume.restore()" in SRC
    # 后端必须持久化任务归属，否则刷新后无从判断画回哪一镜
    assert "shot_id: shot.id" in SRC and "project_id: project.id" in SRC
    # 镜头 id 必须落库：只在内存里按下标生成，A/B 复制或刷新后绑定就断
    assert "id: sh.id ||" in SRC and "id: s.id || null" in SRC
    assert 'id="howToBtn"' in SRC and 'id="howToModal"' in SRC
    assert "bee-howto-seen" in SRC
    assert "三步做出第一条片子" in SRC
    assert "生成失败，点镜头卡的 🎬 重试" in SRC
    router = (HTML.resolve().parents[1] / "api" / "router.py").read_text(encoding="utf-8")
    assert "read_progress" in router
    assert 'for _col in ("project_id", "shot_id")' in router
    assert '"shot_id": shot_id' in router


def test_inline_script_has_no_premature_closing_tag() -> None:
    """内联 JS 里不能出现字面量结束标签，否则解析器提前截断脚本。

    2026-11-29 实测：一句注释里写了 script 结束标签，导致其后的「三步上手」绑定
    与全局状态条 restore 整段没执行 —— 按钮点了没反应、顶部状态条永远不出现，
    而页面本身不报任何错，排查成本极高。
    """
    close_tag = "</" + "script"
    inline = SRC.split("<script>", 1)[1].rsplit(close_tag, 1)[0]
    assert close_tag.lower() not in inline.lower()


def test_toolbar_has_primary_export_and_more_menu() -> None:
    """顶栏不再 8 个平级按钮：导出成片是主按钮，低频操作收进「更多」。

    2026-11-29 用户反馈界面看不出该点哪；终点动作必须比「字幕 / 怎么用」更显眼。
    """
    assert 'class="tb-btn primary" id="exportAllBtn"' in SRC
    assert 'id="toolbarMoreBtn"' in SRC and 'id="toolbarMoreMenu"' in SRC
    # 低频项必须真的在「更多」里，而不是留在顶栏
    menu_at = SRC.index('id="toolbarMoreMenu"')
    for el_id in ('copyVersionBtn', 'platformBtn', 'exportCaptionsBtn', 'howToBtn'):
        assert SRC.index(f'id="{el_id}"') > menu_at, el_id
    assert "function openPlatformModal" in SRC or "$('#platformBtn')?.addEventListener" in SRC


def test_shot_card_generate_is_one_line_plus_gear() -> None:
    """镜头卡出片入口：一行说清「做什么 · 画幅 · 花不花钱」，模型/分辨率收进齿轮。

    2026-11-29 用户反馈三层下拉容易点错；主按钮必须直接出片。
    """
    assert '② 生成画面' in SRC and '② 重新生成' in SRC
    assert "' · 免费'" in SRC
    assert 'data-action="video-settings"' in SRC
    assert 'data-gen="gen"' not in SRC
    # 齿轮菜单里仍要能换模型与分辨率
    assert 'data-menu="video"' in SRC and 'data-model=' in SRC and 'data-res=' in SRC


def test_export_landing_page_and_assets_hint() -> None:
    """导出后要能看到成片在哪；资产库折叠条要说明「可以不建」。"""
    assert 'id="exportDoneModal"' in SRC and 'id="edPath"' in SRC
    assert "function showExportDone(" in SRC
    # 没有 ZIP 时不该留一个复制 ZIP 的按钮
    assert "copyZip.hidden = !zip" in SRC
    # 剪贴板被拦截时要退回「选中路径」
    assert "document.execCommand('copy')" in SRC
    assert "没有可以不建" in SRC


def test_shot_card_has_generation_protection_and_cancel() -> None:
    """重新生成的保护：生成中按钮禁用 + 预览区能停止。

    本地单卡长片可能跑几十分钟；没有取消入口只能等，重复点击又会排进队列。
    """
    assert "function setShotGenerating(" in SRC
    assert "btn.disabled = true" in SRC and "⏳ 生成中…" in SRC
    assert "function ensureCancelButton(" in SRC and "gp-cancel" in SRC
    assert "async function cancelVideoJob(" in SRC
    assert "/api/video/cancel/" in SRC
    # 取消后不能当失败处理
    assert "includes('已取消')" in SRC
    # 停止不是瞬时：interrupt 只在一个采样步结束后生效，界面先「正在停止」，
    # 等 ComfyUI 队列里真没了才改口「已停止」（2026-11-30 实测 720p 要等约 4 分钟）
    assert "正在停止" in SRC
    assert "_videoCanceling" in SRC
    assert "p.queue && p.queue.state" in SRC
    router = (HTML.resolve().parents[1] / "api" / "router.py").read_text(encoding="utf-8")
    assert '"api", "video", "cancel"' in router
    assert "_CANCELED" in router
    # 轮询接口对 failed 的任务也要回传队列，否则前端无法判断何时真停
    assert 'job["queue"] = queue_state(job_id)' in router
    assert 'if job.get("status") == "running":\n                    job["queue"]' not in router
    # 显存占用：停止中显示「显卡还占着多少」，超时兜底不说假话
    assert 'job["gpu"] = vram_state()' in router
    assert "vram_state" in router
    assert "显存" in SRC and "仍在收尾" in SRC


def test_production_pipeline_and_upload_entry_exist() -> None:
    """制作流水线：六步 + 下一步 CTA；定妆图上传入口不能再藏起来。"""
    assert 'id="pipeNext"' in SRC
    assert "function renderPipeline(" in SRC
    assert SRC.count("data-step=") >= 6
    assert "renderPipeline();" in SRC
    # 上传入口：镜头面板 + 角色库每个角色
    assert 'id="uploadRoleImgBtn"' in SRC
    assert "function uploadRoleReference(" in SRC
    # 场景资产是可选步骤：没有资产不能被卡在第 2 步（2026-11-29 用户反馈）
    assert "const scenesReady = n > 0 && scenes.length > 0;" in SRC
    assert "（可跳过）" in SRC
    assert "function ensureProjectRole(" in SRC
    assert 'data-act="upload"' in SRC
    # 点「下一步」要能滚到上传按钮，而不是滚到面板底部
    assert "function scrollInspectorTo(" in SRC
    assert "scrollInspectorTo('#uploadRoleImgBtn')" in SRC


def test_shot_card_puts_preview_before_prompt() -> None:
    """镜头卡先画面后文字：预览区排在 prompt 之前，prompt 默认折两行。

    2026-11-30 用户反馈：卡片从上到下是标题 → prompt 长文 → 预览，
    画面被挤到最下面，一屏看不到两张卡。预览上移后先看到画面；
    prompt 保留两行 clamp，点击仍展开成 textarea 编辑。
    """
    start = SRC.index("card.innerHTML = `")
    end = SRC.index("const promptBox", start)
    card = SRC[start:end]
    assert 'class="shot-preview' in card and 'class="shot-prompt' in card
    assert card.index('class="shot-preview') < card.index('class="shot-prompt'), \
        "预览区必须排在 prompt 前面"
    assert "-webkit-line-clamp: 2" in SRC
    assert "点击编辑提示词" in SRC


def test_shot_wall_keeps_280_column_and_compact_preview() -> None:
    """列宽保持 280px（1440 两列），预览仍压到 96px 控高。

    2026-11-30 曾把列宽降到 240px 换一屏三张，265px 卡片里出片按钮折成两行、
    画面裁得太狠；用户要求回退列宽，只保留预览压高。
    """
    wall = SRC[SRC.index(".storyboard-wall {"):]
    wall = wall[:wall.index("}")]
    assert "minmax(280px, 1fr)" in wall
    preview = SRC[SRC.index(".shot-preview {"):]
    preview = preview[:preview.index("}")]
    assert "height: 96px" in preview
    assert "aspect-ratio" not in preview



