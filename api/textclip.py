"""错误文案限长：保留尾部，别把真正的原因切掉。

从 `api/router.py` 抽出来，供 router 与各 provider 入口共用。
不依赖任何项目内模块，避免反向 import router 时拖入密钥加载等副作用。
"""
from __future__ import annotations


def clip_reason(text, limit: int = 200) -> str:
    """把异常/失败文案限长，但保留**尾部**——异常类型、Errno、连接细节都在末尾。

    旧写法从头部硬切 200 字，实测界面只剩「Failed to e」，
    `[WinError 10061]` / `getaddrinfo failed` 这些真正能定位问题的信息全丢。
    空值给占位，避免界面出现 "None" 或空括号。
    """
    try:
        t = "" if text is None else str(text).strip()
    except Exception:
        # 异常对象的 __str__ 自己再抛错时，不能让它覆盖原始故障
        return "未知原因"
    if not t:
        return "未知原因"
    if len(t) <= limit:
        return t
    tail = t[-limit:]
    # 在尾部窗口里找**第一个**分隔符：这样既避开开头可能的半词，
    # 又能把该分隔符之后的完整内容（通常正是 Errno / 连接细节）全留下。
    # 用最后一个分隔符会把 `[WinError 10061]` 这种关键类型当成“前缀”切掉。
    cuts = [p for p in (tail.find(" "), tail.find("，"), tail.find("；")) if p >= 0]
    cut = min(cuts) if cuts else -1
    # 只在切出来的尾巴还够长时才切断：否则会切成一两个字符的残句
    if cut > 0 and len(tail) - cut - 1 >= 12:
        return "…" + tail[cut + 1:]
    return "…" + tail
