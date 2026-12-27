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
EXEMPT_MARKERS = ["不说", "禁止", "不可以", "不允许", "不承诺", "不能", "别问"]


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

    dash = len(re.findall(r"—+", text))  # 连续破折号视作一个标点
    dash_density = round(dash / chars * 1000, 2) if chars else 0

    def clen(t):
        """按中文习惯计长：去空格与句末标点。"""
        return len(re.sub(r"\s", "", t).rstrip("。！？，"))

    long_points = [p for p in points if clen(p) > 22]
    sub_items = []
    for sp in subpoints:
        parts = [x.strip() for x in re.split(r"[①②③④⑤⑥⑦⑧⑨⑩]|｜|\|", sp) if x.strip()]
        sub_items.append(parts)
    bad_sub = [p for parts in sub_items for p in parts if clen(p) > 12]
    sub_count_bad = [i for i, parts in enumerate(sub_items) if not (2 <= len(parts) <= 3)]

    interact = [l for l in lines if ("扣" in l or "评论区" in l)]
    entry = [l for l in lines if ("点关注" in l or "刚进来的" in l)]

    # ---- 利他性（用户视角）初筛 ----
    you = text.count("你")
    us = text.count("我们") + text.count("本产品") + text.count("该方案") + text.count("我司")
    you_density = round(you / chars * 1000, 1) if chars else 0
    us_density = round(us / chars * 1000, 1) if chars else 0
    # 风险提示 / 退出条件
    EXIT_WORDS = ["先别", "别做", "别买", "别花", "不建议", "可以不", "暂时不", "先放",
                  "不用做", "不一定要", "过不了", "答不上"]
    exit_lines = [l for l in lines if any(w in l for w in EXIT_WORDS)]
    # 当天可执行动作
    ACT_WORDS = ["今天", "下班前", "现在就", "第一步", "打开", "打开", "翻最近", "回去看",
                 "填", "扣个", "打开电脑", "这一步"]
    act_lines = [l for l in lines if any(w in l for w in ACT_WORDS)]
    # 品牌方做主语的行
    brand_subject = [l for l in lines
                     if re.match(r"^(我们|本产品|我司|该方案|公司)", l)]
    brand_ratio = round(len(brand_subject) / len(lines) * 100, 1) if lines else 0

    def scan(words):
        hits = []
        for l in lines:
            for w in words:
                if w in l:
                    # 否定语境不能整行豁免：同一句仍可能有另一项真实风险。
                    # 仅作候选标记，由人工核对实际主张与句子语义。
                    hits.append({"word": w, "line": l[:40], "含否定提示": any(m in l for m in EXEMPT_MARKERS)})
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
        "第二人称你": you,
        "你密度": you_density,
        "第一人称我们等": us,
        "我们密度": us_density,
        "品牌方做主语行占比": brand_ratio,
        "风险提示行": len(exit_lines),
        "当天动作行": len(act_lines),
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
    print("- 第二人称\u201c你\u201d：%d 处，密度 %.1f/千字（合格线 \u22658）" % (you, you_density))
    print("- 第一人称\u201c我们/本产品/该方案\u201d：%d 处，密度 %.1f/千字（合格线 \u22642）" % (us, us_density))
    print("- 品牌方做主语行占比：%.1f%%（超 50%% 判整篇视角错位）" % brand_ratio)
    print("- 风险提示 / 退出条件行：%d（合格线 \u22652）" % len(exit_lines))
    print("- 当天可执行动作行：%d（每章应 \u22651）" % len(act_lines))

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
    show("风险提示原句", [l[:50] for l in exit_lines])

    print("\n> 初筛结果仅供定位，是否成立需按 references 的人工判据复核。")


if __name__ == "__main__":
    main()
