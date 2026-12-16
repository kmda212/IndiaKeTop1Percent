import json
import tempfile
import unittest
from pathlib import Path

from generate import build, configuration


class BankTests(unittest.TestCase):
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
