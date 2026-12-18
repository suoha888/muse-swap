import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class InstallTest(unittest.TestCase):
    def test_isolated_installs(self):
        with tempfile.TemporaryDirectory(prefix="Skill test ") as folder:
            root = Path(folder)

            def install(*args):
                subprocess.run(
                    [sys.executable, ROOT / "install.py", *args],
                    cwd=root,
                    capture_output=True,
                    check=True,
                )

            install("all", "--project", root, "--dry-run")
            self.assertFalse(list(root.iterdir()))
            install("all", "--project", root)
            install("custom", "--skills-dir", root / "other")
            for parent in (".agents/skills", ".claude/skills", "other"):
                dest = root / parent / "muse-swap"
                for src in (
                    "SKILL.md",
                    "references/plan.md",
                    "assets/AGENTS.en.md",
                    "scripts/pack.py",
                    "references/portrait.en.md",
                ):
                    self.assertEqual(
                        (dest / src).read_bytes(), (ROOT / src).read_bytes()
                    )
                self.assertFalse((dest / ".git").exists())
            entry = root / ".claude/skills/muse-swap/SKILL.md"
            entry.write_text("local edits")
            install("claude", "--project", root)
            self.assertEqual(entry.read_text(), "local edits")
