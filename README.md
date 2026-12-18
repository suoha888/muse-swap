# ![MuseSwap · Muse 专属视频换角技能](docs/cover-zh.jpeg)

**中文** · [English](README.en.md)　|　作者 [@SUOHA_AI](https://x.com/SUOHA_AI)

把一段已有视频和人物参考图整理成 **Muse 可执行的换角 ZIP**。在智能体里选人、确认造型，再把 ZIP 交给 Muse。先看一个有代表性的试片，确认后再做全片。

支持只换脸、只换妆或整体换角。Skill 负责分析和本地打包，视频生成及返修在 Muse 中完成。

## 效果演示

点击动图下载带原声的完整 MP4。 [全部视频 · All five videos](https://github.com/suoha888/muse-swap/releases/tag/demos-v1)

### 01　同屏对比 · 上方原片，下方 Muse 换角 · 17.9 s

同一屏幕上下对照。留意刀刃前两个人物的表情变化、转头和反应节奏。

[![同屏对比 · 上方原片，下方 Muse 换角](demos/01-comparison.gif)](https://github.com/suoha888/muse-swap/releases/download/demos-v1/01-comparison.mp4)

### 02　APT. · 26.5 s

主唱和鼓手同时换角。可以对照两人摘戴墨镜、搭肩和跟拍摇头的动作。

| 原片 | Muse 换角版 |
| :---: | :---: |
| [![02　APT. · 26.5 s 原片](demos/02-apt-original.gif)](https://github.com/suoha888/muse-swap/releases/download/demos-v1/02-apt-original.mp4) | [![02　APT. · 26.5 s Muse 换角版](demos/02-apt-recast.gif)](https://github.com/suoha888/muse-swap/releases/download/demos-v1/02-apt-recast.mp4) |

### 03　功夫 / Kung Fu Hustle · 42.5 s

从「四眼仔！我认得你！」这句对白开始，对比真人原片与动画角色同框的效果，留意说话和听话时的表情。

| 原片 | Muse 换角版 |
| :---: | :---: |
| [![03　功夫 / Kung Fu Hustle · 42.5 s 原片](demos/03-kungfu-original.gif)](https://github.com/suoha888/muse-swap/releases/download/demos-v1/03-kungfu-original.mp4) | [![03　功夫 / Kung Fu Hustle · 42.5 s Muse 换角版](demos/03-kungfu-recast.gif)](https://github.com/suoha888/muse-swap/releases/download/demos-v1/03-kungfu-recast.mp4) |

## 安装

需要 Git、Python 3.9 或更新版本，以及能从命令行调用的 `ffmpeg` 和 `ffprobe`。打包脚本只用 Python 标准库。

以下命令为三个本地智能体安装同一套 Skill。只用一个平台时把 `all` 换成 `codex`、`claude` 或 `antigravity`。Windows 可将 `python3` 换为 `py -3`。


```sh
git clone https://github.com/suoha888/muse-swap.git
cd muse-swap
python3 install.py all
```

| 智能体 | 个人技能目录 | 新会话中调用 |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `~/.agents/skills/` | `$muse-swap` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/` | `/muse-swap` |
| [Antigravity](https://antigravity.google/docs/skills/) | `~/.agents/skills/` | 请使用 muse-swap 帮我给视频换角。 |

Codex 与 Antigravity 共用一份。安装器跳过已有目标目录，旧版用户请先检查是否在其他路径装过同名技能。追加 `--dry-run` 预览路径，或用 `--project /项目路径` 仅安装到指定项目。其他兼容 Agent Skills 的工具可以运行 `python3 install.py custom --skills-dir /技能目录`。

不支持自动发现时，可直接让智能体读取 [SKILL.md](SKILL.md) 并按说明执行。完整流程需要本地文件访问、运行命令、查看画面和理解音频的能力。OpenAI 界面元数据可选，打包脚本无需厂商专用接口。

## 第一次使用

> 请使用 muse-swap，把开场拿麦克风的人换成图一，鼓手换成图二。保留原声和其他人。

1. 上传原片，或提供本地路径。智能体根据画面、出场时间和动作列出候选人物。
2. 选人并提供参考照。缺图时，描述想要的造型即可获得五视图提示词。确认人物对应关系后，智能体准备交接包。
3. 将整个 ZIP 上传至 Muse，发送下方文字。查看带原声试片，满意后回复「通过」。

> 请解压附件，先读 00_START.txt、AGENTS.md 和 timeline.json。每次只提交对应的 segments 正文，原片段与人物图作为媒体输入。先只做指定试片给我确认。通过后复用试片，在预算内完成余段、质检、返修及交付。遇到拦截或预算不足就停止并报告。

## 交接包里有什么

| 文件 | 用途 |
| --- | --- |
| `00_START.txt`、`AGENTS.md` | 试片顺序、审批和返修规则 |
| `media/` | 原片交接副本、角色图和可选裁图 |
| `segments/` | 每段独立的短提示词，按段内秒数描述动作和首尾状态 |
| `timeline.json`、`jobs/`、`frames/` | 绝对帧、拼接区间、关键帧和逐镜质检 |
| `dialogue.json`、`edges.json` | 台词、口型、遮挡和局部出镜 |
| `SHA256SUMS` | 包内文件完整性校验 |

例如，27 fps 原片中第 225 帧的动作，放在从第 178 帧开始的片段里，提示词写成「约 1.741 秒戴上眼镜」。质检仍核对原片第 225 帧。

每段提示词建议控制在 1,000 字符以内，超过 4,000 会停止打包。默认每个需生成的段落一次，试片计入，另有全片共享的两次返修。时长和次数都是可调整的计划值。成包小于 25,000,000 字节，超限先移除可选裁图，再尝试压缩视频。可变帧率或带旋转信息的视频需先单独处理。

## 开发与验证

普通使用无需手写 JSON。维护者可在仓库根目录运行以下命令。测试用 FFmpeg 在临时目录创建合成素材，无需 Muse 账号。

```sh
python3 -m unittest discover -s tests -v
```

[Skill 工作流](SKILL.md) · [计划格式与示例](references/plan.md) · [定妆照](references/portrait.md) · [Muse 执行说明](assets/AGENTS.md)

独立社区项目。交接包包含用户提供的媒体，上传前请核对文件。仓库只包含工具、说明和测试。
