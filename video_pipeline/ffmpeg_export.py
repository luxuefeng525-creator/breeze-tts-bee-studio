"""ffmpeg 本地合成管线（切片 D）。

输入：shots 列表，每段带：
  video_path   —— 本地视频文件路径（mp4），可空=黑屏占位
  start_sec    —— 入点（秒）
  end_sec      —— 出点（秒）
  voice_path   —— 配音音频（wav），可空=静音
  subtitle     —— 字幕文本（SRT 用）

输出：
  output_dir/project/{project_id}.mp4   —— 最终合成（H.264 / AAC / 内嵌字幕）
  output_dir/project/{project_id}.zip   —— 各分镜原视频 + 配音 + 剧本 + SRT
"""
from __future__ import annotations
import json, os, re, subprocess, zipfile, tempfile, shutil, datetime
from dataclasses import dataclass
from pathlib import Path


FFMPEG = shutil.which("ffmpeg") or "ffmpeg"
FFPROBE = shutil.which("ffprobe") or "ffprobe"


@dataclass
class ShotSegment:
    shot_id: str
    video_path: str = ""
    start_sec: float = 0.0
    end_sec: float = 5.0
    voice_path: str = ""
    subtitle: str = ""
    scene_no: int = 1
    # 该镜头对应剧本的混音成品（含 ambience/BGM 铺底）；非空时优先于 voice_path
    mix_path: str = ""


# ------------------------------------------------------------------
# 子进程封装（核心：所有 ffmpeg 命令的 cwd 都设为 tmpdir，
# 这样 subtitles filter 在 Windows 下看不到盘符，不会崩溃）
# ------------------------------------------------------------------
def _run(cmd: list[str], timeout: float = 600.0, cwd: str | None = None) -> subprocess.CompletedProcess:
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                       encoding="utf-8", errors="replace", cwd=cwd)
    if r.returncode != 0:
        tail = (r.stderr or "").strip().splitlines()[-5:]
        raise RuntimeError(f"ffmpeg 失败 (rc={r.returncode}): {' '.join(cmd[:3])}\n"
                           + "\n".join(tail))
    return r


def _ffprobe_duration(path: str) -> float:
    try:
        r = _run([FFPROBE, "-v", "error", "-show_entries", "format=duration",
                  "-of", "default=noprint_wrappers=1:nokey=1", path])
        return float(r.stdout.strip() or "0")
    except Exception:
        return 0.0


def _is_media(path: str) -> bool:
    """可读媒体：本地真实文件，或 http(s) 直链（ffmpeg 能直接拉流）。

    只判 os.path.isfile 会把网络 URL 当成"没有素材"，整段静音/黑屏。
    """
    if not path:
        return False
    return os.path.isfile(path) or path.startswith(("http://", "https://"))


# ------------------------------------------------------------------
# 所有内部函数都用相对路径（cwd = tmpdir）
# ------------------------------------------------------------------
def build_concat_list(shots: list[ShotSegment], tmpdir: Path,
                      cwd: Path, width: int = 1280, height: int = 720,
                      fps: int = 30, fade: float = 0.3) -> tuple[Path, list[float]]:
    list_path = tmpdir / "concat.txt"
    durations: list[float] = []
    lines: list[str] = []

    for i, s in enumerate(shots):
        clip_rel = f"clip_{i:03d}.mp4"
        dur = max(0.5, round(s.end_sec - s.start_sec, 2))
        durations.append(dur)

        # 统一尺寸/帧率，否则 concat 会因为参数不一致失败；
        # 片段间 0.3s 淡入淡出，避免硬切造成跳帧感。
        vf = (f"scale={width}:{height}:force_original_aspect_ratio=decrease,"
              f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps={fps}")
        f = max(0.0, min(float(fade or 0), dur / 2 - 0.01))
        if f > 0.01:
            vf += f",fade=t=in:st=0:d={f:.3f},fade=t=out:st={dur - f:.3f}:d={f:.3f}"

        if not _is_media(s.video_path):
            # 黑屏占位；成片音频统一来自 build_audio_mix，这里不需要音轨
            _run([FFMPEG, "-y",
                 "-f", "lavfi", "-i", f"color=c=black:s={width}x{height}:r={fps}:d={dur}",
                 "-vf", vf, "-an",
                 "-c:v", "libx264", "-pix_fmt", "yuv420p", clip_rel], cwd=str(cwd))
        else:
            ss = f"{s.start_sec:.3f}"
            t = f"{dur:.3f}"
            _run([FFMPEG, "-y",
                 "-ss", ss, "-i", s.video_path,
                 "-t", t, "-vf", vf, "-an",
                 "-c:v", "libx264", "-preset", "veryfast", clip_rel],
                 cwd=str(cwd))
        lines.append(f"file '{clip_rel}'")

    list_path.write_text("\n".join(lines), encoding="utf-8")
    return list_path, durations


def build_audio_mix(shots: list[ShotSegment], durations: list[float],
                    tmpdir: Path, cwd: Path, speed: float = 1.0) -> tuple[Path, dict]:
    """逐镜头生成音轨：优先用该镜头的 mix.wav（含 ambience/BGM 铺底），
    其次用配音 voice_path，两者都缺则该段静音。

    speed：配音语速倍率（0.85/0.9 表示放慢）。用 atempo 变速不变调，
    再用 apad + -t 精确截到镜头时长，避免变速后把画面拖短。

    返回 (音频路径, 来源统计{"mix","voice","silent"})。分镜各自绑剧本，
    混响应按镜头取，不能拿 A 场的铺底盖到 B 场上。
    """
    seg_list: list[str] = []
    stat = {"mix": 0, "voice": 0, "silent": 0}
    try:
        sp = float(speed)
    except (TypeError, ValueError):
        sp = 1.0
    af = "apad"
    if 0.5 <= sp <= 2.0 and abs(sp - 1.0) > 0.01:
        af = f"atempo={sp:.3f},apad"

    for i, s in enumerate(shots):
        d = durations[i]
        seg_rel = f"voice_{i:03d}.wav"
        src = ""
        if s.mix_path and _is_media(s.mix_path):
            src, stat["mix"] = s.mix_path, stat["mix"] + 1
        elif _is_media(s.voice_path):
            src, stat["voice"] = s.voice_path, stat["voice"] + 1

        if src:
            # apad 先把不足时长补成静音再 -t 精确截到本镜头时长：
            # 素材比镜头短时不许让成片被 -shortest 拖短画面（需求边界反例）。
            _run([FFMPEG, "-y", "-i", src, "-af", af,
                  "-t", f"{d:.3f}", "-ac", "2", "-ar", "44100", seg_rel],
                 cwd=str(cwd))
        else:
            stat["silent"] += 1
            _run([FFMPEG, "-y",
                  "-f", "lavfi", "-i", f"anullsrc=channel_layout=stereo:sample_rate=44100:duration={d:.3f}",
                  seg_rel], cwd=str(cwd))
        seg_list.append(seg_rel)

    concat_audio = tmpdir / "audio_concat.txt"
    concat_audio.write_text("\n".join(f"file '{p}'" for p in seg_list), encoding="utf-8")
    out = tmpdir / "mixed_audio.wav"
    _run([FFMPEG, "-y", "-f", "concat", "-safe", "0",
          "-i", "audio_concat.txt", "-c", "copy", "mixed_audio.wav"],
         cwd=str(cwd))
    return out, stat


def measure_volume(path: str) -> float | None:
    """测成片 mean_volume(dB)。探测失败返回 None——音量只是交付信息，不该让导出失败。"""
    try:
        r = _run([FFMPEG, "-hide_banner", "-i", path,
                  "-af", "volumedetect", "-f", "null", "-"], timeout=120.0)
    except Exception:
        return None
    m = re.search(r"mean_volume:\s*(-?\d+(?:\.\d+)?)", r.stderr or "")
    return float(m.group(1)) if m else None


def build_srt(shots: list[ShotSegment], durations: list[float],
              out_dir: Path) -> Path:
    """在给定目录下生成 srt 文件（相对路径友好）。"""
    srt_path = out_dir / "subtitles.srt"
    t0 = 0.0

    def _fmt(t: float) -> str:
        h = int(t // 3600); m = int((t % 3600) // 60); s = t % 60
        return f"{h:02d}:{m:02d}:{s:06.3f}".replace(".", ",")

    with open(srt_path, "w", encoding="utf-8") as srt:
        for i, s in enumerate(shots):
            if not s.subtitle.strip():
                t0 += durations[i]
                continue
            t1 = t0 + durations[i]
            srt.write(f"{i+1}\n")
            srt.write(f"{_fmt(t0)} --> {_fmt(t1)}\n")
            srt.write(f"{s.subtitle.strip()}\n\n")
            t0 = t1
    return srt_path


# G-04：烧录用 ASS。SRT 无法表达「上 1/3、白字深描边、居中」，只会用播放器默认样式。
_CAPTION_MAX = 12


def _ass_time(t: float) -> str:
    t = max(0.0, t)
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = t % 60
    return f"{h:d}:{m:02d}:{s:05.2f}"


def _wrap_caption(text: str, limit: int = _CAPTION_MAX) -> str:
    """单行不超过 12 字（按码点切），多余折行；花括号会破坏 ASS 解析，换成全角。"""
    text = (text or "").strip().replace("{", "（").replace("}", "）")
    text = text.replace("\r", "").replace("\n", " ")
    if not text:
        return ""
    lines = [text[i:i + limit] for i in range(0, len(text), limit)]
    return "\\N".join(lines)


def build_ass(shots: list[ShotSegment], durations: list[float],
              out_dir: Path, width: int = 1920, height: int = 1080) -> Path:
    """生成烧录字幕（上 1/3 居中、白字深描边），字号与边距按分辨率缩放。"""
    ass_path = out_dir / "subtitles.ass"
    font = max(18, round(height * 0.067))
    outline = max(2, round(height / 270))
    shadow = max(1, round(height / 540))
    margin_v = max(24, round(height * 0.10))
    header = (
        "[Script Info]\n"
        "ScriptType: v4.00+\n"
        "WrapStyle: 2\n"
        "ScaledBorderAndShadow: yes\n"
        f"PlayResX: {width}\n"
        f"PlayResY: {height}\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, "
        "BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, "
        "BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"Style: BeeTop,Microsoft YaHei,{font},&H00FFFFFF,&H000000FF,&H00000000,&H64000000,"
        f"-1,0,0,0,100,100,0,0,1,{outline},{shadow},8,80,80,{margin_v},1\n\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    t0 = 0.0
    lines: list[str] = []
    for i, s in enumerate(shots):
        text = (s.subtitle or "").strip()
        if not text:
            t0 += durations[i]
            continue
        t1 = t0 + durations[i]
        lines.append(f"Dialogue: 0,{_ass_time(t0)},{_ass_time(t1)},BeeTop,,0,0,0,,{_wrap_caption(text)}")
        t0 = t1
    ass_path.write_text(header + "\n".join(lines) + "\n", encoding="utf-8")
    return ass_path


# ------------------------------------------------------------------
# 主入口
# ------------------------------------------------------------------
def build_ambient(duration: float, tmpdir: Path, cwd: Path) -> Path | None:
    """G-07：一条贯穿全片的极轻环境底噪（约 -30dB）。

    用布朗噪声 + 低通模拟夜晚城市/房间底噪，全片一条轨，
    段间淡入淡出时环境音天然连续，不会出现听觉跳切。
    """
    if duration <= 0.2:
        return None
    out = tmpdir / "ambient.wav"
    fade_out_at = max(0.0, duration - 0.8)
    af = (f"lowpass=f=500,highpass=f=60,volume=0.032,"
          f"afade=t=in:st=0:d=0.6,afade=t=out:st={fade_out_at:.3f}:d=0.8")
    try:
        _run([FFMPEG, "-y", "-f", "lavfi",
              "-i", f"anoisesrc=color=brown:duration={duration:.3f}:amplitude=0.35:sample_rate=44100",
              "-af", af, "-ac", "2", "-ar", "44100", "ambient.wav"], cwd=str(cwd))
    except Exception:
        return None
    return out if out.is_file() else None


def mix_ambient(mixed: Path, ambient: Path, tmpdir: Path, cwd: Path) -> Path | None:
    """把环境底噪垫到配音下面；失败就回退原音轨，不让导出因铺底失败而中断。"""
    try:
        _run([FFMPEG, "-y", "-i", mixed.name, "-i", ambient.name,
              "-filter_complex", "[0:a][1:a]amix=inputs=2:duration=first:normalize=0[a]",
              "-map", "[a]", "-ac", "2", "-ar", "44100", "mixed_audio_amb.wav"],
             cwd=str(cwd))
    except Exception:
        return None
    out = tmpdir / "mixed_audio_amb.wav"
    return out if out.is_file() else None


# G-02：导出规格。前端把平台预设的 resolution/fps 透传进来，缺省 720p/30fps。
_RES_MAP = {"1080p": (1920, 1080), "720p": (1280, 720), "480p": (854, 480), "576p": (1024, 576)}


def _size_for(resolution: str) -> tuple[int, int]:
    r = (resolution or "720p").lower()
    if r in _RES_MAP:
        return _RES_MAP[r]
    m = re.match(r"(\d{3,4})\s*[x×]\s*(\d{3,4})", r)
    if m:
        return int(m.group(1)), int(m.group(2))
    return _RES_MAP["720p"]


def compose(shots: list[ShotSegment], output_dir: Path,
            resolution: str = "720p", preset: str = "medium",
            fps: int = 30, fade: float = 0.3,
            voice_speed: float = 1.0, ambient: bool = True) -> dict:
    # 全片没有任何可用音轨时直接拒绝：宁可明确报错，也不交付让人误以为成功的哑片
    has_mix = any(s.mix_path and _is_media(s.mix_path) for s in shots)
    has_voice = any(_is_media(s.voice_path) for s in shots)
    if not has_mix and not has_voice:
        return {"mp4_path": "", "zip_path": "", "duration_total": 0,
                "shots_count": len(shots), "error": "无可用配音/声效素材，导出已取消",
                "audio_source": "none", "audio_level_db": None,
                "silent_shots": len(shots)}

    output_dir.mkdir(parents=True, exist_ok=True)
    tmpdir = Path(tempfile.mkdtemp(prefix="bee-export-"))
    width, height = _size_for(resolution)
    try:
        fps_i = max(1, min(60, int(fps or 30)))
    except (TypeError, ValueError):
        fps_i = 30

    try:
        concat_list, durations = build_concat_list(
            shots, tmpdir, tmpdir, width=width, height=height, fps=fps_i, fade=fade)
        _mixed_audio, audio_src = build_audio_mix(shots, durations, tmpdir, tmpdir, speed=voice_speed)
        # G-07：垫一条贯穿全片的极轻环境底噪；失败回退原音轨
        audio_path = _mixed_audio
        ambient_ok = False
        if ambient:
            amb = build_ambient(sum(durations), tmpdir, tmpdir)
            if amb:
                merged = mix_ambient(_mixed_audio, amb, tmpdir, tmpdir)
                if merged:
                    audio_path = merged
                    ambient_ok = True
        audio_in = audio_path.name
        # ZIP 里留一份 SRT（给剪辑软件），烧录用 ASS（上 1/3、白字深描边）
        build_srt(shots, durations, tmpdir)
        build_ass(shots, durations, tmpdir, width=width, height=height)

        # 串视频（每段已在 build_concat_list 里统一尺寸/帧率）
        _run([FFMPEG, "-y", "-f", "concat", "-safe", "0",
              "-i", "concat.txt",
              "-c:v", "libx264", "-preset", preset, "-crf", "23",
              "-pix_fmt", "yuv420p", "full_video.mp4"],
             cwd=str(tmpdir))

        # 最终合成：视频 + 音频 + 烧字幕（全部相对路径 + cwd=tmpdir）
        has_subtitle = any(s.subtitle.strip() for s in shots)
        if has_subtitle:
            cmd = [FFMPEG, "-y",
                   "-i", "full_video.mp4", "-i", audio_in,
                   "-map", "0:v", "-map", "1:a",
                   "-c:v", "libx264", "-preset", preset, "-crf", "23",
                   "-vf", "subtitles=subtitles.ass",
                   "-c:a", "aac", "-b:a", "192k", "-shortest",
                   str(output_dir / "final.mp4")]
        else:
            cmd = [FFMPEG, "-y",
                   "-i", "full_video.mp4", "-i", audio_in,
                   "-map", "0:v", "-map", "1:a",
                   "-c:v", "libx264", "-preset", preset, "-crf", "23",
                   "-c:a", "aac", "-b:a", "192k", "-shortest",
                   str(output_dir / "final.mp4")]
        _run(cmd, cwd=str(tmpdir))

        # 6. ZIP 打包（tmpdir 全部中间产物 + output_dir 最终 mp4）
        zip_path = output_dir / "export.zip"
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            # tmpdir 全部
            for root, _, files in os.walk(tmpdir):
                for fname in files:
                    fpath = Path(root) / fname
                    zf.write(fpath, f"assets/{fname}")
            # 最终产物（从 output_dir 打一份副本，避免跟 assets 目录混）
            final_path = output_dir / "final.mp4"
            if final_path.is_file():
                zf.write(final_path, "final.mp4")
            # manifest
            manifest = {
                "exported_at": datetime.datetime.now().isoformat(),
                "duration_total_sec": sum(durations),
                "shots_count": len(shots),
                "shots": [
                    {"scene_no": s.scene_no, "shot_id": s.shot_id,
                     "start_sec": s.start_sec, "end_sec": s.end_sec,
                     "subtitle": s.subtitle, "video_path": s.video_path,
                     "voice_path": s.voice_path}
                    for s in shots
                ]
            }
            zf.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2))

        level = measure_volume(str(output_dir / "final.mp4"))
        return {
            "mp4_path": str(output_dir / "final.mp4"),
            "zip_path": str(zip_path),
            "duration_total": round(sum(durations), 2),
            "shots_count": len(shots),
            "error": "",
            "audio_source": "mix" if audio_src["mix"] else "voice",
            "audio_level_db": level,
            "silent_shots": audio_src["silent"],
            "width": width,
            "height": height,
            "fps": fps_i,
            "voice_speed": voice_speed,
            "ambient": ambient_ok,
        }
    except subprocess.TimeoutExpired:
        return {"mp4_path": "", "zip_path": "", "error": "ffmpeg 超时（>600s）"}
    except Exception as e:
        return {"mp4_path": "", "zip_path": "", "error": str(e)[:300]}
    finally:
        try:
            shutil.rmtree(tmpdir, ignore_errors=True)
        except Exception:
            pass
