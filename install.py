"""Install a portable copy of muse-swap. No network or external packages."""

import argparse
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parent
FILES = (
    "SKILL.md",
    "agents/openai.yaml",
    "scripts/pack.py",
    "assets/AGENTS.md",
    "assets/AGENTS.en.md",
    "references/plan.md",
    "references/plan.en.md",
    "references/portrait.md",
    "references/portrait.en.md",
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "target", choices=["all", "codex", "claude", "antigravity", "custom"]
    )
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument(
        "--project",
        type=Path,
        help="Install under this project instead of your home directory",
    )
    scope.add_argument(
        "--skills-dir", type=Path, help="Parent directory for custom installations"
    )
    parser.add_argument(
        "--dry-run", action="store_true", help="List destinations without writing"
    )
    args = parser.parse_args()
    if (args.target == "custom") != bool(args.skills_dir):
        parser.error("Use custom together with --skills-dir")
    base = (args.project or Path.home()).expanduser().resolve()
    if args.project and not base.is_dir():
        parser.error("Project does not exist / 项目目录不存在")
    if args.skills_dir:
        parents = [args.skills_dir.expanduser().resolve()]
    else:
        folders = (
            [".agents", ".claude"]
            if args.target == "all"
            else [".claude" if args.target == "claude" else ".agents"]
        )
        parents = [base / folder / "skills" for folder in folders]
    missing = [cmd for cmd in ("ffmpeg", "ffprobe") if not shutil.which(cmd)]
    if missing:
        print("Missing tools / 运行前请安装:", ", ".join(missing), file=sys.stderr)
    for item in FILES:
        if not (ROOT / item).is_file():
            parser.error(f"Missing source file: {item}")
    for parent in parents:
        dst = parent / "muse-swap"
        if dst.exists() or dst.is_symlink():
            print("Skipped existing / 保留已有目录:", dst)
            continue
        print("Destination / 安装位置:", dst)
        if args.dry_run:
            continue
        dst.mkdir(parents=True, exist_ok=False)
        for item in FILES:
            (dst / item).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / item, dst / item)


if __name__ == "__main__":
    main()
