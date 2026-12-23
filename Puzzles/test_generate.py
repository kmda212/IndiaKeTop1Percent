import json
import tempfile
import unittest
from pathlib import Path

from generate import build, configuration, puzzle
from mixed import card_score


class BankTests(unittest.TestCase):
    def test_lift_routes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build(root, 20, "lift-stops")
            for path in root.rglob("*.json"):
                item = json.loads(path.read_text(encoding="utf8"))
                panel = item["visual"]
                floor = panel["start"]
                step = 1 if panel["up"] else -1
                remaining = set(panel["lit"])
                goal = int(item["question"].split("exits on floor ")[1].split(".")[0])
                self.assertIn(goal, remaining)
                stops = 0
                while goal in remaining:
                    if not any((s-floor)*step > 0 for s in remaining):
                        step *= -1
                    floor += step
                    self.assertIn(floor, range(1, panel["top"]+1))
                    if floor in remaining:
                        remaining.remove(floor)
                        stops += 1
                self.assertEqual(int(item["answer"]), stops - ("before her exit" in item["question"]))

    def test_status_expiry_boundary(self):
        def minutes(label):
            h, m = map(int, label.split()[0].split(":"))
            return h*60 + m + (1440 if "tomorrow" in label else 0)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build(root, 20, "status-expiry")
            for path in root.rglob("*.json"):
                item = json.loads(path.read_text(encoding="utf8"))
                rows = item["visual"]["rows"]
                durations = [minutes(d.replace("h ", ":").rstrip("m")) for _, _, d in rows]
                starts = [minutes(t) for _, t, _ in rows]
                ends = [a+b for a, b in zip(starts, durations)]
                if "visible at" in item["question"]:
                    t = minutes(item["question"].split("visible at ")[1].split("?")[0])
                    expected = sum(s <= t for s in starts) - sum(e <= t for e in ends)
                elif "first" in item["question"]:
                    expected = rows[ends.index(min(ends))][0]
                else:
                    expected = rows[durations.index(max(durations))][0]
                self.assertEqual(item["answer"], str(expected))

    def test_calendar_pack(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build(root, 20, "calendars")
            original = {p: p.read_bytes() for p in root.rglob("*.json")}
            build(root, 40, "calendars")
            self.assertTrue(all(p.read_bytes() == content for p, content in original.items()))
            new = [json.loads(p.read_text(encoding="utf8")) for p in root.rglob("*.json") if p not in original]
            self.assertEqual(len(new), 60)
            pack = {p["subtype"]: p for p in new}
            self.assertEqual(len(pack), 60)
            for name in ("Calendar rotation", "Missing calendar square"):
                item = pack[name]
                rows = item["visual"]["weeks"]
                self.assertEqual(rows[1][1], "?")
                self.assertEqual(int(item["answer"]), rows[0][1] + 7)
                self.assertEqual(int(item["answer"]), rows[2][1] - 7)
            torn = pack["Torn calendar"]
            visible = sum(n for row in torn["visual"]["weeks"] for n in row if isinstance(n, int))
            self.assertEqual(sum(range(1, 32)) - visible, int(torn["answer"]))

    def test_elimination_stall_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build(root, 1, "elimination-puzzles")
            for path in root.rglob("*.json"):
                data = json.loads(path.read_text(encoding="utf8"))
                self.assertNotIn("[", data["question"])
                limit, stalls = data["pattern"]
                self.assertEqual(sorted(data["visual"]), stalls)
                matches = [str(i) for i, (price, food, status) in enumerate(data["visual"], 1)
                           if price < limit and food == "veg" and status == "open"]
                self.assertEqual(matches, [data["answer"]])

    def test_water_flow(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build(root, 2, "water-flow")
            for path in root.glob("*/water-flow/*.json"):
                data = json.loads(path.read_text(encoding="utf8"))
                times = {}
                for label, tank in zip(data["options"], data["visual"], strict=True):
                    rate = tank["inlet"] - tank["drain"]
                    if not tank["blocked"]:
                        rate += tank["extra"]
                    self.assertGreater(rate, 0)
                    times[label] = tank["capacity"] / rate
                self.assertEqual([k for k in times if times[k] == min(times.values())], [data["answer"]])

    def test_window_grids(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build(root, 1, "counting-squares")
            for count, level in enumerate(("easy", "medium", "hard"), 1):
                path = root / level / "counting-squares" / f"{level}-counting-squares-1.json"
                data = json.loads(path.read_text(encoding="utf8"))
                self.assertEqual(len(data["visual"]), count)
                total = sum(min(x, y) for rows, cols in data["visual"]
                            for x in range(1, cols+1) for y in range(1, rows+1))
                self.assertEqual(total, int(data["answer"]))

    def test_card_score_in_display_order(self):
        data = card_score(["10♠", "6♦", "5♣", "8♥", "9♥"], puzzle)
        self.assertEqual(data["answer"], "18")
        self.assertEqual(data["explanation"], "10 − 10 + 6 − 5 + 8 + 9 = 18")

    def test_mixed_cards_cover_documented_patterns(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build(root, 40, "card-games")
            types = []
            for path in root.rglob("*.json"):
                puzzle = json.loads(path.read_text(encoding="utf8"))
                if "subtype" in puzzle:
                    self.assertGreater(int(puzzle["id"].split("-")[-1]), 20)
                    types.append(puzzle["subtype"])
            self.assertEqual(len(types), 60)
            self.assertEqual(len(set(types)), 25)

    def test_next_repeated_time(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build(root, 20, "repeating-numbers")
            for path in root.rglob("*.json"):
                puzzle = json.loads(path.read_text(encoding="utf8"))
                kind, start, *_ = puzzle["pattern"]
                if kind != "time":
                    continue
                if puzzle["difficulty"] == "hard":
                    start += int(puzzle["question"].split("runs ")[1].split()[0])
                self.assertEqual(int(puzzle["answer"]),
                                 min((t-start)%1440 or 1440 for t in (0, 671, 1342)))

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
