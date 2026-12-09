#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""直播物料结构与红线初筛。

用法：
    python3 check_structure.py <文件> [--json]

支持 .md / .txt；.docx 需先导出文本（或安装 python-docx）。
脚本只做初筛，结论需人工复核。
"""
import sys
import re
import json

ABSOLUTE = ["最便宜", "最低价", "最好", "最强", "最佳", "首个", "首创", "唯一", "彻底", "100%", "绝对"]
DIVERT = ["加微信", "加群", "扫码", "手机号", "企业微信", "私下成交"]
MEDICAL = ["治愈", "根治", "包好", "替代吃药", "药到病除"]
EXEMPT_MARKERS = ["不说", "禁止", "不可以", "不允许", "不承诺", "不能"]


def load(path):
    if path.lower().endswith(".docx"):
        try:
            from docx import Document
            doc = Document(path)
            return "\n".join(p.text for p in doc.paragraphs)
        except Exception as exc:
            print("读取 docx 失败，请先用 tencent-docx 导出文本：%s" % exc)
            sys.exit(2)
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def strip_md(s):
    return re.sub(r"^[#*\-\s]+|[#*\s]+$", "", s).strip()


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    path = sys.argv[1]
    as_json = "--json" in sys.argv
    text = load(path)
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    chars = len(re.sub(r"\s", "", text))

    points, subpoints = [], []
    for ln in lines:
        m = re.match(r"^\*{0,2}(?:论点|金句)[：:]\*{0,2}\s*(.+?)\*{0,2}$", ln)
        if m:
            points.append(m.group(1).strip())
        m2 = re.match(r"^\*{0,2}分论点[：:]\*{0,2}\s*(.+?)\*{0,2}$", ln)
        if m2:
            subpoints.append(m2.group(1).strip())

    dash = text.count("——") + text.count("—")
    dash_density = round(dash / chars * 1000, 2) if chars else 0

    long_points = [p for p in points if len(p) > 22]
    sub_items = []
    for sp in subpoints:
        parts = [x.strip() for x in re.split(r"[①②③④⑤⑥⑦⑧⑨⑩]|｜|\|", sp) if x.strip()]
        sub_items.append(parts)
    bad_sub = [p for parts in sub_items for p in parts if len(p) > 12]
    sub_count_bad = [i for i, parts in enumerate(sub_items) if not (2 <= len(parts) <= 3)]

    interact = [l for l in lines if ("扣" in l or "评论区" in l)]
    entry = [l for l in lines if ("点关注" in l or "刚进来的" in l)]

    def scan(words):
        hits = []
        for l in lines:
            if any(m in l for m in EXEMPT_MARKERS):
                continue
            for w in words:
                if w in l:
                    hits.append({"word": w, "line": l[:40]})
        return hits

    absolute_hits = scan(ABSOLUTE)
    divert_hits = scan(DIVERT)
    medical_hits = scan(MEDICAL)

    report = {
        "file": path,
        "字数": chars,
        "非空行": len(lines),
        "论点数": len(points),
        "论点超22字": long_points,
        "分论点组数": len(subpoints),
        "分论点条数异常": sub_count_bad,
        "分论点超12字": bad_sub[:20],
        "破折号": dash,
        "破折号密度": dash_density,
        "互动指令行": len(interact),
        "进场话术行": len(entry),
        "绝对化命中": absolute_hits,
        "导流敏感命中": divert_hits,
        "医疗绝对表述命中": medical_hits,
    }

    if as_json:
        print(json.dumps(report, ensure_ascii=False, indent=1))
        return

    print("# 结构初筛\n")
    print("- 字数：%d，非空行：%d" % (chars, len(lines)))
    print("- 论点：%d 条，超 22 字 %d 条" % (len(points), len(long_points)))
    print("- 分论点：%d 组，条数异常 %d 组，单条超 12 字 %d 个"
          % (len(subpoints), len(sub_count_bad), len(bad_sub)))
    print("- 破折号：%d 个，密度 %.2f/千字（合格线 ≤2）" % (dash, dash_density))
    print("- 互动指令行：%d（合格线 ≥3）" % len(interact))
    print("- 进场话术行：%d" % len(entry))

    def show(title, items):
        print("\n## %s（%d）" % (title, len(items)))
        for it in items[:10]:
            if isinstance(it, dict):
                print("- [%s] %s" % (it["word"], it["line"]))
            else:
                print("- %s" % it)

    show("论点超 22 字", long_points)
    show("分论点超 12 字", bad_sub[:10])
    show("绝对化命中", absolute_hits)
    show("导流敏感命中", divert_hits)
    show("医疗绝对表述命中", medical_hits)

    print("\n> 初筛结果仅供定位，是否成立需按 references 的人工判据复核。")


if __name__ == "__main__":
    main()
