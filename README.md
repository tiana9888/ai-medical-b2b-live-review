# AI医疗B端直播稿件审核

版本：0.1.1（2026-12-27）

一个用于 WorkBuddy 的审核技能：系统检查 AI 医疗 B 端直播的两类物料——口播稿与直播 PPT。

## 能力范围

- **直播稿件（口播稿）**：开场钩子、痛点、产品价值、案例证据、内容节奏、互动设计、转化引导、结尾 CTA、关注引导
- **直播 PPT**：论点与分论点结构、金句标准、版式规范、章节独立、与稿件一致性
- **利他性（用户视角）**：稿件看五问（主语、收益、岗位、退出条件、当天动作），PPT 看每页“用户所得”；量化线为“你”不低于 8‰、“我们”不高于 2‰
- **合规与去 AI 味**：医疗内容红线、引流合规、破折号/顿号/翻案句等 AI 痕迹指标

输出带 P0/P1/P2 优先级、可定位原句、可直接替换的审核报告。

本技能不绑定特定厂商与产品。文中的行业场景（体检、随访、药企、器械、健康管理）仅作示例，可按自身业务替换。

## 目录结构

```
ai-medical-b2b-live-review/
├── SKILL.md                      # 主流程与判定速查
├── references/
│   ├── script-review.md          # 稿件七段结构与逐段合格线
│   ├── ppt-review.md             # PPT 页面结构、金句、版式
│   └── compliance.md             # 医疗红线、引流合规、去 AI 味
├── examples/
│   └── review-report-example.md  # 审核报告示例
└── scripts/
    └── check_structure.py        # 结构与红线初筛
```

## 安装（团队用）

克隆到 WorkBuddy 的用户级技能目录：

```bash
git clone https://github.com/tiana9888/ai-medical-b2b-live-review.git \
  ~/.workbuddy/skills/ai-medical-b2b-live-review
```

克隆后重启 WorkBuddy 或新建会话，技能自动加载。不方便用 Git 的同事，可在仓库页点 Code → Download ZIP，解压到 `~/.workbuddy/skills/` 下，目录名保持 `ai-medical-b2b-live-review`。

## 更新

```bash
cd ~/.workbuddy/skills/ai-medical-b2b-live-review && git pull
```

## 团队协作

审核标准、案例库、清单项的增补，走 Issue 或 Pull Request。修改前先说明要解决的具体审核场景，避免把个人偏好写成通用规则。

## 快速开始

1. 克隆或解压到 `~/.workbuddy/skills/ai-medical-b2b-live-review`
2. 重启 WorkBuddy 或新建会话
3. 在对话里说“审核这份直播稿”或“看看这份直播 PPT”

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

支持 `.md` / `.txt`；`.docx` 需先导出文本。脚本输出论点字数、分论点条数、破折号密度、互动指令数、绝对化与导流敏感词等指标，结论仍需人工复核。否定提示仅为人工复核标记，不自动豁免整行；连续破折号按一个标点统计。

回归测试：`python3 -B scripts/test_check_structure.py`（合成文本，不代表平台审核结果）。
