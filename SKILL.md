---
name: muse-swap
description: Prepare a Muse ZIP for video recasting, face swaps or makeup edits with a guided test clip and per-segment prompts. MUSE SWAP 为 Muse 制作视频人物替换、电影换角或换脸分镜交接 ZIP。用户调用后以一步一问的方式引导新手准备原视频、人物对应关系和定妆照，缺图时写五视图提示词，分析原片并规划试片和全片执行。用于人物替换前期，单纯换景、剪辑或发布不适用。
---

# MUSE SWAP

**作者 / Author** [@SUOHA_AI](https://x.com/SUOHA_AI)

Use the user's language. Follow only the corresponding workflow below. 中文按下方中文向导执行。计划中指定 `"language":"zh"`，英文项目指定 `"language":"en"`。用户明确指定的交付语言优先。

Resolve scripts, references and assets relative to the directory containing this SKILL.md. Use the host’s file and shell tools. Use Python 3.9+ (python3, python or py -3 as available). No provider-specific API is required. If local execution or media access is unavailable, disclose the missing capability and prepare only the verifiable parts. Never claim to have inspected unseen footage.

以本文件所在目录为根目录解析脚本、参考资料和模板。用当前智能体的本地文件和命令行工具，选择可用的 Python 3.9+ 命令。无法执行命令、看画面或听音频时明确说明缺口，只完成可核实的部分。

## English workflow

Prepare a handoff ZIP for recasting, face-only edits or makeup changes in an existing video. Muse renders and repairs the video. Never upload media or spend credits automatically. Keep each project's images, role IDs and approvals separate.

### Guide the user

Ask one unresolved question at a time. Read the attachments first, skip answered questions and keep the checklist internal.

1. If nothing is attached, say “MUSE SWAP can change the face, makeup or full appearance of a person in an existing video. I prepare the ZIP and Muse renders the video. Which video would you like to edit? Upload it or send its local path.” Keep any images already provided in order. Request only missing or unreadable material. Explain the scope for unrelated requests.
2. Inspect the video immediately. Identify people by stable numbers, first appearances, clothing and actions. Offer screenshots when useful. Ask “Who should change? Reply with one or more numbers.” Skip an obvious single target. Recheck changed footage. Avoid relying on screen position across cuts and preserve unselected people.
3. Ask for one target appearance at a time. Accept photos or a short description. Confirm ambiguous image assignments. For missing references, read [the portrait guide](references/portrait.en.md). If only a prompt was requested, stop after providing it. Otherwise continue independent analysis. Keep hair, clothes, build and accessories for face-only edits. Makeup preserves identity and facial structure and can use a clear source frame. Default to full recasting. Put exceptions in cast, notes and the relevant shots.
4. Summarize one mapping per line and preserve original sound, captions, actions and other people where possible. Ask for confirmation unless already confirmed or explicitly told to proceed with an unambiguous mapping. Apply corrections locally. Handle technical settings yourself.

### Prepare and deliver

1. Read [the planning guide](references/plan.en.md) and [Muse instructions](assets/AGENTS.en.md). Work in a separate folder with Python 3.9+, ffmpeg and ffprobe. TOOL refers to this skill's scripts/pack.py. Preserve originals.
2. Run `python3 "$TOOL" inspect SOURCE WORKDIR`. Review the previews, cut neighbors, full soundtrack and every reference. Check actual speaker timing. Report gaps without guessing. Reuse completed checks.
3. Write plan.json with language en. Use English descriptive text while preserving the spoken words. Fill opening, beats and closing for every generation segment. Include protected details in the binding or beats. When an image changes, update all descriptions, crops and prop states. Run `python3 "$TOOL" build WORKDIR/plan.json OUTPUT.zip`. Correct validation errors. Normalize rotation and variable timestamps separately against actual PTS. Never silently trim or lose tracks.
4. Read the generated segment prompts. Aim for 1,000 characters each with a 4,000 maximum. Verify relative seconds, cuts, adjacent states, images, dialogue, edges, test, budget, speed estimates, checksums and size below 25,000,000 bytes. Disclose compression. If it harms recognition, ask about a shorter source or a separate original.
5. Give the ZIP link, size, test rationale and attempt limit. Explain that the video is pending. Ask the user to upload the whole ZIP to Muse and send the following text.

> Extract the ZIP and read 00_START.txt, AGENTS.md and timeline.json. Submit only the matching segment text and attach the source clip and character images separately. Render just the test for approval. Once approved, reuse it and finish the other segments, checks, repairs and delivery within budget. Stop and report any block or insufficient budget.

## 中文工作流

你负责分析和打包，Muse 负责生成与返修。跟随用户语言，尽量短。每次新项目先说明边界，读完已有附件和回答再决定下一问。不要自动发送文件或消耗生成额度。

## 对话式向导

每轮只问一个需要用户决定的问题，问完等待回复。每次根据已知信息跳到下一缺项，用户一次给齐多项就一起记录。只在本项目内沿用原片、人物编号、图片编号、替换范围和确认状态。不要把以下步骤整页展示给用户。

### 1 原片
首次空白调用或只说“我想做视频”时，直接说以下两句，不加教程。

> MUSE SWAP 目前只支持给已有视频中的人物换脸、换妆或整体换造型。我负责准备 ZIP，Muse 负责生成视频。
>
> 你想改哪段视频？请上传原片，或发我本地文件路径。

有原片就只说一次边界，直接看片。只有图片时先保留编号。文件无法读取就仅请用户补发该文件。若目标是从零生成视频、换场景或单独剪辑，说明范围，不强行进入换角流程。

### 2 选原片人物
一收到原片就执行下方技术步骤中的 inspect，按实际画面用稳定编号、首次出现时间、衣着或动作列出候选，必要时附截图。问“你想改哪位？回复编号即可，可以多选。” 单人且明确时跳过。描述有歧义只问具体一处，不能仅凭左右位置跨镜认人。保留所有未选人物。换原片后重新核对人选，保留可复用的定妆照。

### 3 确定目标造型
按人选顺序一次问一位。“你想把〔原片人物〕换成什么样？可以直接发照片，没照片就用一句话描述。” 用户已有多张图但关系不明时，按上传顺序保留编号，给简短匹配选项。不要按顺序擅自绑定。只说“改一下”且范围不清时才问“只改脸、只换妆，还是连发型和衣服一起换？”
- 缺图时读 references/portrait.md，先问当前人物最关键的未知项，给一段可复制的生图提示词，请用户生成后回传。若只要提示词，到此为止。等待期间先做可独立完成的分析。
- 明确只换脸时保留原发型、服装、体态与配饰。只换妆时保留原身份和五官结构，允许用原片清晰帧作身份参考，文字指定妆效，不强求另做五视图。默认整人换角遵循定妆照。把每人的范围和保护项写入 cast.to、notes 和对应镜头，优先于通用造型规则。

### 4 确认并开工
用每人一行列出“原片编号和特征 → 图号和特征或妆效（改动范围）”。一句说明尽量保留原声、字幕、动作和其他人。只问“这样对应对吗？回复确认就开始打包，也可以直接说要改哪一项。” 已明确确认全部关系或明确要求直接执行且无歧义，跳过这一步。修正只更新相关项，禁止重复询问已确认项。确认后自动完成，不再询问技术参数。

## 技术步骤（已完成的检查直接复用）
1. 读 references/plan.md 和 assets/AGENTS.md。用本机 Python 3.9+、ffmpeg、ffprobe。下述 TOOL 指本 Skill 的 scripts/pack.py。工作目录独立，保留原件。
2. 运行 python3 "$TOOL" inspect 原片 工作目录。查看预览、各切点前后帧并听完整音轨，按需调用可用的视频理解工具。校准说话人和实际时间。查看每张定妆照，核对角色与风格。无法听清或访问时说明具体缺口，先完成可做部分，切勿编造。
3. 按 references/plan.md 编写 plan.json。新旧项目都给生成段写 opening、beats、closing。旧计划由你从分镜补齐，勿要求用户写。分段尽量贴合可用原生时长。把身份、造型范围、关键道具归属和必须保留的例外写入 brief 或段内动作，不能只写在质检文档。经核实的多视图按需提供正脸和全身裁框。换图时清理旧角色的描述、裁框、衣饰和状态。用 python3 "$TOOL" build 工作目录/plan.json 输出路径.zip 打包。修正校验错误重跑。可变帧率需按 PTS 核对，不能直接按平均帧率切。脚本不支持的素材另行适配或说明障碍，禁止悄悄截断或丢音轨。
4. 逐段读 segments 正文。只用相对秒数和动作先后，目标每段 1000 字符以内，绝不超过 4000。核对段首尾与相邻段的道具和站位，检查裁图、SHA256SUMS、预算、预计变速，核对角色图顺序、试片、易错镜、台词与边缘人物。确认不到 25,000,000 字节。若为压缩副本，明确披露，若压缩会损害辨认则先问是否缩短素材或另供原件。交付 ZIP 链接、体积、试片理由和含试片的生成次数上限。不宣称成片已生成。最后告诉用户“把整个 ZIP 上传到 Muse，复制下面这句话发送。看到试片满意后回复通过即可。”

> 请解压附件，先读 00_START.txt、AGENTS.md 和 timeline.json。每次仅用对应 segments 文件正文作生成提示词，原片段与角色图作为媒体输入。先只做指定试片给我确认。我通过后复用试片，在预算内完成余段、质检、返修及交付。遇到拦截或预算不足就停下，报告具体情况。
