"""Offline smoke tests using the examples from both planning guides."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "scripts/pack.py"


class HandoffTest(unittest.TestCase):
    def test_guides(self):
        with tempfile.TemporaryDirectory() as folder:

            def run(*args):
                return subprocess.run(args, cwd=folder, capture_output=True, check=True)

            run(
                "ffmpeg",
                "-v",
                "error",
                "-f",
                "lavfi",
                "-i",
                "color=blue:s=320x180:r=25:d=6",
                "-f",
                "lavfi",
                "-i",
                "sine=frequency=440:duration=6",
                "-c:v",
                "libx264",
                "-c:a",
                "aac",
                "clip.mp4",
            )
            run(
                "ffmpeg", "-v", "error", "-i", "clip.mp4", "-frames:v", "1", "actor.png"
            )
            run(sys.executable, PACK, "inspect", "clip.mp4", "analysis")
            work = Path(folder)
            self.assertEqual(
                json.loads((work / "analysis/meta.json").read_text())["frames"], 150
            )
            for lang, suffix in [("zh", ""), ("en", ".en")]:
                guide = (ROOT / "references" / f"plan{suffix}.md").read_text(
                    encoding="utf-8"
                )
                plan = json.loads(guide.split("```json")[1].split("```")[0])
                self.assertEqual(plan["language"], lang)
                path = work / "plan.json"
                path.write_text(json.dumps(plan))
                run(sys.executable, PACK, "build", path, lang + ".zip")
                with zipfile.ZipFile(work / (lang + ".zip")) as z:
                    self.assertIsNone(z.testzip())
                    for line in z.read("SHA256SUMS").decode().splitlines():
                        digest, name = line.split("  ")
                        self.assertEqual(
                            hashlib.sha256(z.read(name)).hexdigest(), digest
                        )
                    t = json.loads(z.read("timeline.json"))
                    self.assertEqual(t["language"], lang)
                    self.assertNotIn("budget", t)
                    self.assertEqual(
                        z.read("media/source.mp4"), (work / "clip.mp4").read_bytes()
                    )
                    self.assertEqual(
                        z.read("AGENTS.md"),
                        (ROOT / "assets" / f"AGENTS{suffix}.md").read_bytes(),
                    )
                    prompt = z.read("segments/G01.txt").decode()
                    self.assertIn("S01 [0,150) " + plan["shots"][0]["action"], prompt)
                    self.assertIn(plan["segments"][0]["direction"], prompt)
                    self.assertIn(plan["cast"]["A"]["to"], prompt)
                    self.assertNotIn("tolerance_ms", prompt)
                    self.assertLess(len(prompt), 1000)
                    for name in (
                        "00_START.txt",
                        "jobs/S01.txt",
                        "segments/G01.txt",
                        "AGENTS.md",
                    ):
                        self.assertEqual(
                            any(
                                "\u4e00" <= c <= "\u9fff" for c in z.read(name).decode()
                            ),
                            lang == "zh",
                            name,
                        )
                plan["segments"][0]["direction"] = "a" * 4001
                path.write_text(json.dumps(plan))
                with self.assertRaises(subprocess.CalledProcessError) as failure:
                    run(sys.executable, PACK, "build", path, "invalid.zip")
                self.assertIn(b"4000", failure.exception.stderr)
                self.assertFalse((work / "invalid.zip").exists())
