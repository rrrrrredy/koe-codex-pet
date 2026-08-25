#!/usr/bin/env python3
"""Check the publishable Xiaohongshu caption for length and blocked phrasing."""

from __future__ import annotations

import re
import sys
from pathlib import Path


BLOCKED = [
    re.compile(r"不是.{0,30}而是", re.S),
    re.compile(r"我的判断"),
    re.compile(r"我的答案"),
]


def section(text: str, start: str, end: str) -> str:
    if start not in text or end not in text:
        raise ValueError(f"missing section marker: {start} / {end}")
    return text.split(start, 1)[1].split(end, 1)[0].strip()


def main() -> int:
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "xiaohongshu/post.md")
    text = path.read_text(encoding="utf-8")
    title = section(text, "# 主标题", "# 正文")
    body = section(text, "# 正文", "# 话题")
    topics = section(text, "# 话题", "# 另外 5 个标题")
    caption = "\n".join([title, body, topics])
    errors = []
    if len(caption) > 1000:
        errors.append(f"caption has {len(caption)} characters; maximum is 1000")
    for pattern in BLOCKED:
        if pattern.search(caption):
            errors.append(f"blocked phrase matched: {pattern.pattern}")
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        return 1
    print(f"PASS: caption has {len(caption)} characters")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
