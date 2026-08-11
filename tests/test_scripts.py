from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[1]


def make_image(path: Path, size: tuple[int, int], color: tuple[int, int, int]) -> None:
    image = Image.new("RGB", size, color)
    draw = ImageDraw.Draw(image)
    draw.line((0, 0, size[0], size[1]), fill=(255, 255, 255), width=max(2, size[0] // 40))
    image.save(path, "JPEG", quality=95)


class ScriptTests(unittest.TestCase):
    def test_pair_and_prepare_project(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            originals = root / "originals"
            surreal = root / "surreal"
            pairs = root / "pairs"
            originals.mkdir()
            surreal.mkdir()
            make_image(originals / "DSC00001.jpg", (640, 360), (30, 80, 120))
            make_image(surreal / "01_DSC00001_surreal.jpg", (640, 360), (10, 40, 70))
            make_image(originals / "DSC00002.jpg", (360, 640), (120, 80, 30))
            make_image(surreal / "02_DSC00002_surreal.jpg", (360, 640), (70, 40, 10))

            pair_script = ROOT / "scripts" / "make_yes_but_pairs.py"
            completed = subprocess.run(
                [
                    sys.executable,
                    str(pair_script),
                    "--original-dir",
                    str(originals),
                    "--surreal-dir",
                    str(surreal),
                    "--output-dir",
                    str(pairs),
                    "--target-mb",
                    "2",
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            manifest = json.loads((pairs / "yes-but-manifest.json").read_text(encoding="utf-8"))
            self.assertEqual([item["layout"] for item in manifest["pairs"]], ["top-bottom", "left-right"])
            self.assertTrue(all((pairs / item["output"]).stat().st_size <= 2 * 1024 * 1024 for item in manifest["pairs"]))

            cover = root / "cover.png"
            Image.new("RGB", (360, 640), (8, 42, 56)).save(cover)
            project = root / "reel-project"
            prepare_script = ROOT / "scripts" / "prepare_remotion_project.py"
            completed = subprocess.run(
                [
                    sys.executable,
                    str(prepare_script),
                    "--pairs-dir",
                    str(pairs),
                    "--cover-art",
                    str(cover),
                    "--output-project",
                    str(project),
                    "--location",
                    "Test Museum",
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            generated = (project / "src" / "generated-manifest.ts").read_text(encoding="utf-8")
            self.assertIn('"location": "Test Museum"', generated)
            self.assertEqual(len(list((project / "public" / "photos").glob("*.jpg"))), 2)

    def test_skill_frontmatter_has_no_placeholders(self) -> None:
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(skill.startswith("---\nname: build-surreal-yes-but-reel\n"))
        self.assertNotIn("TODO", skill)


if __name__ == "__main__":
    unittest.main()
