# AI医疗B端直播稿件审核

一个用于 WorkBuddy 的审核技能：系统检查 AI 医疗 B 端直播的两类物料——口播稿与直播 PPT。

## 能力范围

- **直播稿件（口播稿）**：开场钩子、痛点、产品价值、案例证据、内容节奏、互动设计、转化引导、结尾 CTA、关注引导
- **直播 PPT**：论点与分论点结构、金句标准、版式规范、章节独立、与稿件一致性
- **合规与去 AI 味**：医疗内容红线、引流合规、破折号/顿号/翻案句等 AI 痕迹指标

输出带 P0/P1/P2 优先级、可定位原句、可直接替换的审核报告。

## 目录结构

```
ai-medical-b2b-live-review/
├── SKILL.md                      # 主流程与判定速查
├── references/
│   ├── script-review.md          # 稿件七段结构与逐段合格线
│   ├── ppt-review.md             # PPT 页面结构、金句、版式
│   └── compliance.md             # 医疗红线、引流合规、去 AI 味
└── scripts/
    └── check_structure.py        # 结构与红线初筛
```

## 安装

把整个目录放到 WorkBuddy 的用户级技能目录：

```bash
git clone <repo-url> ~/.workbuddy/skills/ai-medical-b2b-live-review
```

或使用打包好的 zip 导入。

## 使用

在 WorkBuddy 中说：

- 审核这份直播稿
- 看看这份直播 PPT 能不能播
- 按 SOP 过一遍

技能会自动识别物料类型并进入审核流程。

## 结构初筛脚本

```bash
python3 scripts/check_structure.py <文件路径>
```

支持 `.md` / `.txt`；`.docx` 需先导出文本。脚本输出论点字数、分论点条数、破折号密度、互动指令数、绝对化与导流敏感词等指标，结论仍需人工复核。
