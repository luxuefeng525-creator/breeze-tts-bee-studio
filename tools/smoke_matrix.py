"""smoke_matrix.py — 一条命令验「现场还能不能跑」：服务 / 页面 / 只读 API。

用法：
    .venv\\Scripts\\python.exe tools\\smoke_matrix.py
    .venv\\Scripts\\python.exe tools\\smoke_matrix.py --require-comfyui --json logs/smoke.json

    --base / --tts / --comfyui 分别覆盖三个地址（也可用 TTS_PANEL_URL /
    TTS_ADAPTER_URL / COMFYUI_URL 环境变量，沿用 tools/p2_e2e.py 的既有约定）。

退出码：0 = 无 FAIL（WARN 可以接受）；1 = 有 FAIL。
只发只读 GET：不写业务数据、不启停服务、不占 GPU。
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

TIMEOUT = 3.0

# 四个页面入口 + 每页应有的标记（标题里的独有片段），防止 404/占位页混过长度检查
PAGES = [
    ("制声台", "/", "制声台"),
    ("视频工作台", "/bee-studio.html", "Bee Studio"),
    ("图片工坊", "/image-studio.html", "图片工坊"),
    ("视频超分", "/video-enhance.html", "视频超分"),
]

# 已在现场验证为 200 的只读端口（面板经 7861 直出或代理）
APIS = [
    ("音色列表", "/api/voices"),
    ("角色列表", "/api/roles"),
    ("历史记录", "/api/history"),
    ("运行状态", "/api/status"),
    ("TTS 模型", "/api/model"),
    ("路由清单", "/api/routes"),
    ("AI 模型", "/api/models"),
    ("剧本历史", "/api/scripts"),
    ("视频任务", "/api/bee/video/jobs"),
]

# 文档里声明存在、但现场曾出现 404 的端口：单独列出，失败时点名
APIS_OPTIONAL = [
    ("Provider 列表", "/api/providers"),
    ("成本对比", "/api/cost/compare?resolution=720p&duration=5"),
]


def fetch(url: str, timeout: float = TIMEOUT) -> tuple[int | None, bytes]:
    """返回 (状态码, 响应体)；连接失败时状态码为 None、响应体是错误文本。"""
    req = urllib.request.Request(url, headers={"Accept": "*/*"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read(65536)
    except urllib.error.HTTPError as e:
        try:
            return e.code, e.read(65536)
        except Exception:                                    # noqa: BLE001
            return e.code, b""
    except Exception as e:                                   # noqa: BLE001
        return None, str(e).encode("utf-8", "replace")


def check_services(base: str, tts: str, comfy: str, require_comfy: bool) -> list[dict]:
    items = []

    code, body = fetch(base + "/api/voices")
    ok = code == 200 and body.strip().startswith(b"[")
    items.append({
        "layer": "服务", "name": "7861 面板",
        "level": "PASS" if ok else "FAIL",
        "detail": f"{code} {len(body)}B" if ok else f"{code} {body.decode('utf-8', 'replace')[:120]}",
    })

    code, body = fetch(tts + "/health")
    text = body.decode("utf-8", "replace")
    if code == 200:
        level, detail = "PASS", f"200 {text[:80]}"
    elif code == 503 and ("loading" in text or "paused" in text):
        # 冷启动 20~95 秒 / 出片期间暂停，都属正常，不算坏
        level, detail = "WARN", f"503 预热或让路：{text[:80]}"
    else:
        level, detail = "FAIL", f"{code} {text[:120]}"
    items.append({"layer": "服务", "name": "7860 TTS", "level": level, "detail": detail})

    code, body = fetch(comfy + "/system_stats")
    if code == 200:
        items.append({"layer": "服务", "name": "8188 ComfyUI", "level": "PASS", "detail": "200"})
    else:
        level = "FAIL" if require_comfy else "WARN"
        items.append({
            "layer": "服务", "name": "8188 ComfyUI", "level": level,
            "detail": f"{code} 未启动（本地出片/超分不可用）",
        })
    return items


def check_pages(base: str) -> list[dict]:
    items = []
    for name, path, marker in PAGES:
        code, body = fetch(base + path)
        text = body.decode("utf-8", "replace")
        if code != 200:
            detail = (f"{path} 连接失败：{body.decode('utf-8', 'replace')[:80]}"
                      if code is None else f"{path} -> {code}")
            items.append({"layer": "页面", "name": name, "level": "FAIL", "detail": detail})
        elif len(body) < 2048:
            items.append({"layer": "页面", "name": name, "level": "FAIL",
                          "detail": f"{path} 仅 {len(body)}B，疑似占位页"})
        elif marker not in text:
            items.append({"layer": "页面", "name": name, "level": "FAIL",
                          "detail": f"{path} 缺少标记「{marker}」"})
        else:
            items.append({"layer": "页面", "name": name, "level": "PASS",
                          "detail": f"{path} 200 {len(body)}B"})
    return items


def check_apis(base: str, pairs: list[tuple[str, str]], layer: str) -> list[dict]:
    items = []
    for name, path in pairs:
        code, body = fetch(base + path)
        if code is None:
            level, detail = "FAIL", f"{path} 连接失败：{body.decode('utf-8', 'replace')[:80]}"
        elif not (200 <= code < 300):
            level, detail = "FAIL", f"{path} -> {code} {body[:80]!r}"
        elif not body.strip():
            level, detail = "FAIL", f"{path} 空响应"
        else:
            try:
                json.loads(body)
                level, detail = "PASS", f"{path} {code} {len(body)}B"
            except ValueError:
                level, detail = "FAIL", f"{path} {code} 非 JSON：{body[:60]!r}"
        items.append({"layer": layer, "name": name, "level": level, "detail": detail})
    return items


def main() -> int:
    ap = argparse.ArgumentParser(description="TTS2 冒烟矩阵：服务 / 页面 / 只读 API")
    ap.add_argument("--base", default=os.environ.get("TTS_PANEL_URL", "http://127.0.0.1:7861"))
    ap.add_argument("--tts", default=os.environ.get("TTS_ADAPTER_URL", "http://127.0.0.1:7860"))
    ap.add_argument("--comfyui", default=os.environ.get("COMFYUI_URL", "http://127.0.0.1:8188"))
    ap.add_argument("--require-comfyui", action="store_true",
                    help="ComfyUI 未启动时判 FAIL（默认只 WARN）")
    ap.add_argument("--json", metavar="PATH", help="把结果写成 JSON 留证")
    args = ap.parse_args()

    base = args.base.rstrip("/")
    tts = args.tts.rstrip("/")
    comfy = args.comfyui.rstrip("/")

    items = []
    items += check_services(base, tts, comfy, args.require_comfyui)
    items += check_pages(base)
    items += check_apis(base, APIS, "API")
    items += check_apis(base, APIS_OPTIONAL, "API(可选)")

    width = max(len(i["name"]) for i in items)
    for it in items:
        print(f"[{it['level']}] {it['layer']:<8} {it['name']:<{width}}  {it['detail']}")

    counts = {lv: sum(1 for i in items if i["level"] == lv) for lv in ("PASS", "WARN", "FAIL")}
    print(f"\n汇总：PASS {counts['PASS']} · WARN {counts['WARN']} · FAIL {counts['FAIL']}")

    if args.json:
        payload = {"base": base, "items": items, "counts": counts, "ok": counts["FAIL"] == 0}
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        print(f"结果已写入 {args.json}")

    return 0 if counts["FAIL"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
