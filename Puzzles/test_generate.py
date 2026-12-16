import json
import tempfile
import unittest
from pathlib import Path

from generate import build, configuration


class BankTests(unittest.TestCase):
    def test_three_views(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build(root, 20, "3d-views")
            for path in root.rglob("*.json"):
                puzzle = json.loads(path.read_text(encoding="utf8"))
                visual = puzzle["visual"]
                matches = []
                for letter, model in zip(puzzle["options"], visual["models"], strict=True):
                    views = visual["views"]
                    front, side = views["Front"], views["Right side"]
                    faces = [list("...") for _ in front]
                    right = [list("..") for _ in side]
                    top = [list("..."), list("...")]
                    for y, row in enumerate(model):
                        for x, height in enumerate(row):
                            for z in range(1, height+1):
                                colour = visual["paint"][y][x]
                                top[y][x] = faces[-z][x] = colour
                                right[-z][1-y] = colour
                    if all(["".join(row) for row in grid] == clue
                           for grid, clue in [(faces,front), (right,side), (top,views["Top"])]):
                        matches.append(letter)
                self.assertEqual(matches, [puzzle["answer"]], puzzle["id"])

    def test_append_and_rerun(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build(root, 2, "dice", "hard")
            before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
            build(root, 2, "dice", "hard")
            self.assertEqual(before, {p: p.read_bytes() for p in root.rglob("*") if p.is_file()})
            build(root, 3, "dice", "hard")
            for path in root.rglob("*.json"):
                if path.name != "hard-dice-3.json":
                    self.assertEqual(before[path], path.read_bytes())
            self.assertEqual(3, len(list(root.rglob("*.json"))))

    def test_duplicate_roll_even_with_different_question_and_level(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for level, rolls in [("easy", [2,5]), ("hard", [5,2])]:
                uid = level + "-dice-1"
                folder = root / level / "dice"
                folder.mkdir(parents=True)
                (folder / (uid+".json")).write_text(json.dumps(dict(
                    id=uid, category="Numbered dice", difficulty=level, question=str(rolls),
                    pattern=rolls, answer="7")), encoding="utf8")
            with self.assertRaisesRegex(ValueError, "Duplicate puzzle"):
                build(root, 1, "dice")
            self.assertFalse((root / "index.csv").exists())
        self.assertNotEqual(configuration("dice", {"pattern":[2,5]}),
                            configuration("dice", {"pattern":[3,4]}))


if __name__ == "__main__":
    unittest.main()
