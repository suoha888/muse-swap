# ![MuseSwap · Video role-swap skill for Muse](docs/cover-en.jpeg)

[中文](README.md) · **English**　|　Author [@SUOHA_AI](https://x.com/SUOHA_AI)

Turn an existing video and character references into **a Muse handoff ZIP**. Choose the cast in your agent, review one challenging test clip in Muse, then approve the rest of the video.

Choose a face-only edit, makeup change or full recast. The skill analyzes footage and packages files locally. Muse handles rendering and repairs.

## Demos

Click any preview to download the full MP4 with sound. [全部视频 · All five videos](https://github.com/suoha888/muse-swap/releases/tag/demos-v1)

### 01　Original above, Muse recast below · 17.9 s

Watch the two characters react to the blade. Compare their expressions and the timing of each head turn.

[![Original above, Muse recast below](demos/01-comparison.gif)](https://github.com/suoha888/muse-swap/releases/download/demos-v1/01-comparison.mp4)

### 02　APT. · 26.5 s

Follow the singer and drummer as they pass the sunglasses between them.

| Original | Muse recast |
| :---: | :---: |
| [![02　APT. · 26.5 s Original](demos/02-apt-original.gif)](https://github.com/suoha888/muse-swap/releases/download/demos-v1/02-apt-original.mp4) | [![02　APT. · 26.5 s Muse recast](demos/02-apt-recast.gif)](https://github.com/suoha888/muse-swap/releases/download/demos-v1/02-apt-recast.mp4) |

### 03　功夫 / Kung Fu Hustle · 42.5 s

Compare the live-action dialogue with the stylized characters in the same setting. Watch the reactions of the listeners.

| Original | Muse recast |
| :---: | :---: |
| [![03　功夫 / Kung Fu Hustle · 42.5 s Original](demos/03-kungfu-original.gif)](https://github.com/suoha888/muse-swap/releases/download/demos-v1/03-kungfu-original.mp4) | [![03　功夫 / Kung Fu Hustle · 42.5 s Muse recast](demos/03-kungfu-recast.gif)](https://github.com/suoha888/muse-swap/releases/download/demos-v1/03-kungfu-recast.mp4) |

## Install

You need Git, Python 3.9 or later, and both `ffmpeg` and `ffprobe` on your PATH. The packer uses only the Python standard library.

Install for all three local agents, or replace `all` with `codex`, `claude` or `antigravity`. On Windows use `py -3` if needed.


```sh
git clone https://github.com/suoha888/muse-swap.git
cd muse-swap
python3 install.py all
```

| Agent | Personal skills directory | Start a fresh session |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `~/.agents/skills/` | `$muse-swap` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/` | `/muse-swap` |
| [Antigravity](https://antigravity.google/docs/skills/) | `~/.agents/skills/` | Use the muse-swap skill to recast my clip. |

Codex and Antigravity share one copy. The installer skips existing destinations. Check for an older copy in a legacy directory first. Use `--dry-run` to preview or `--project /path/to/project` for a workspace install. For other Agent Skills hosts, run `python3 install.py custom --skills-dir /path/to/skills`.

If discovery is unavailable, point the agent at [SKILL.md](SKILL.md) and ask it to follow the workflow. Full operation requires local file and shell access plus visual and audio understanding. Check which capabilities your host provides. The optional OpenAI UI metadata does not affect the packer.

## First project

> Use muse-swap to replace the person holding the mic at the start with image one and the drummer with image two. Keep everyone else and the original audio.

1. Attach your video or provide its local path. Your agent identifies candidates by appearance, first appearance time and actions.
2. Choose the people and supply reference photos. If you need a reference, describe the look to get a five-view image prompt. Confirm the cast mapping to build the ZIP.
3. Upload the entire ZIP to Muse and send the message below. Watch the test with sound and approve it when ready.

> Extract the ZIP and read 00_START.txt, AGENTS.md and timeline.json. Submit only the matching segment text and attach the source clip and character images separately. Render just the test for my approval. Once approved, reuse it and finish the remaining segments, checks, repairs and delivery within budget. Stop and report any block or insufficient budget.

## Inside the handoff

| Files | Purpose |
| --- | --- |
| `00_START.txt`, `AGENTS.md` | Test order, approval and repair rules |
| `media/` | Source copy, character sheets and optional crops |
| `segments/` | Short prompts with clip-relative times and opening and closing states |
| `timeline.json`, `jobs/`, `frames/` | Absolute frames, edit ranges, visual anchors and shot checks |
| `dialogue.json`, `edges.json` | Speakers, lip timing, occlusions and partial appearances |
| `SHA256SUMS` | Checksums for the packaged files |

For a 27 fps clip starting at source frame 178, putting on glasses at frame 225 becomes “At 1.741 s, put on the glasses.” Quality checks still use frame 225.

Aim for 1,000 characters per prompt. The packer rejects prompts exceeding 4,000. Each generated segment gets one initial attempt, including the test. Two extra repairs are shared by default. Durations and attempt budgets are adjustable planning values. The archive must stay below 25,000,000 bytes. The packer drops optional crops before trying video compression. Variable frame rates and rotation metadata require separate preparation.

## Development and verification

Your agent writes the plan for you. To verify the packer, run the following command from the repository root. The tests create synthetic media with FFmpeg in a temporary directory and run without a Muse account.

```sh
python3 -m unittest discover -s tests -v
```

[Skill workflow](SKILL.md) · [Plan format and example](references/plan.en.md) · [Character sheets](references/portrait.en.md) · [Muse execution guide](assets/AGENTS.en.md)

Independent community project. The ZIP contains user-supplied media. Check the files before sharing. This repository includes only tooling, documentation and tests.
