# MUSE SWAP

[中文](README.md) · **English**　|　Author [@SUOHA_AI](https://x.com/SUOHA_AI)

Turn an existing video and character references into **a Muse handoff ZIP**. Choose the cast in Codex, review one challenging test clip in Muse, then approve the rest of the video.

Choose a face-only edit, makeup change or full recast. The skill analyzes footage and packages files locally. Muse handles rendering and repairs.

## Install

You need Git, Python 3.9 or later, and both `ffmpeg` and `ffprobe` on your PATH. The packer uses only the Python standard library.

```sh
git clone https://github.com/suoha888/muse-swap.git "${CODEX_HOME:-$HOME/.codex}/skills/muse-swap"
```

Back up local changes if a skill with the same name already exists. Open a new Codex session and type `$muse-swap`. You can start with just the source clip.

## First project

> $muse-swap Replace the person holding the mic at the start with image one and the drummer with image two. Keep everyone else and the original audio.

1. Attach your video or provide its local path. Codex identifies candidates by appearance, first appearance time and actions.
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

Codex writes the plan for you. To verify the packer, run the following command from the repository root. The tests create synthetic media with FFmpeg in a temporary directory and run without a Muse account.

```sh
python3 -m unittest discover -s tests -v
```

[Skill workflow](SKILL.md) · [Plan format and example](references/plan.en.md) · [Character sheets](references/portrait.en.md) · [Muse execution guide](assets/AGENTS.en.md)

Independent community project. The ZIP contains user-supplied media. Check the files before sharing. This repository includes only tooling, documentation and tests.
