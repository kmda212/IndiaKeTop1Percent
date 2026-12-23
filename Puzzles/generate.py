"""Append puzzles up to a target count and rebuild the catalogue."""
import argparse
import csv
import hashlib
import io
import json
import random
import re
from pathlib import Path

from calendar_pack import challenge
from daily_visuals import daily
from everyday import everyday
from mixed import mixed
from visual import visual
from reasoning import reasoning

ROOT = Path(__file__).resolve().parent
LEVELS = ("easy", "medium", "hard")


REQUIREMENTS = ROOT.parent / "Requirements" / "GameRequirements.md"


def categories():
    text = REQUIREMENTS.read_text(encoding="utf8")
    result = {}
    for name in re.findall(r"^\| (?!Category |---)([^|]+?) \|", text, re.M):
        key = re.sub("[^a-z0-9]+", "-", name.lower()).strip("-")
        if key == "numbered-dice":
            key = "dice"
        if key in result:
            raise ValueError(f"Duplicate category: {key}")
        result[key] = name
    if not result:
        raise ValueError("No categories found")
    return result


def puzzle(question, answer, pattern, **details):
    return dict(question=question, answer=str(answer), pattern=pattern, **details)


def configuration(key, data):
    pattern = data["pattern"]
    if key == "dice":
        pattern = sorted(pattern)
    return key, json.dumps(pattern, sort_keys=True, ensure_ascii=False)


def fingerprint(data):
    if not data["question"].strip() or not data["answer"].strip():
        raise ValueError("Missing question or answer")
    content = {k: data[k] for k in ("question", "preview", "visual") if k in data}
    if "options" in data:
        options = sorted(data["options"])
        if len(set(options)) != len(options) or data["answer"] not in options:
            raise ValueError(f"Invalid choices: {data}")
        content["options"] = options
    encoded = json.dumps(content, sort_keys=True, ensure_ascii=False).casefold()
    return hashlib.sha256(encoded.encode()).hexdigest()


def build(root, target, category=None, difficulty=None):
    names = categories()
    rows, seen, patterns, pending = {}, set(), set(), {}
    player = {}

    def register(path, data):
        level, key, filename = path.relative_to(root).parts
        uid = data["id"]
        if (level not in LEVELS or data["category"] != names[key] or data["difficulty"] != level
                or not re.fullmatch(f"{level}-{key}-[1-9][0-9]*", uid) or filename != uid + ".json"):
            raise ValueError(f"Inconsistent puzzle metadata: {path}")
        digest = fingerprint(data)
        config = configuration(key, data)
        if digest in seen or config in patterns:
            raise ValueError(f"Duplicate puzzle: {uid}")
        seen.add(digest)
        patterns.add(config)
        number = int(uid.split("-")[-1])
        rows[level, key, number] = (uid, level, key, names[key], path.relative_to(root).as_posix(), digest)
        player[level, key, number] = json.dumps(
            {k: v for k, v in data.items() if k != "pattern"}, ensure_ascii=False)

    for path in root.rglob("*.json"):
        register(path, json.loads(path.read_text(encoding="utf8")))

    for rank, level in enumerate(LEVELS):
        for key, name in names.items():
            if category not in (None, key) or difficulty not in (None, level):
                continue
            existing = [n for l, k, n in rows if (l, k) == (level, key)]
            for offset in range(target - len(existing)):
                number = max(existing, default=0) + offset + 1
                uid = f"{level}-{key}-{number}"
                for attempt in range(500):
                    rng = random.Random(f"{uid}:{attempt}")
                    data = (challenge(REQUIREMENTS, level, number, puzzle)
                            if key == "calendars" and 21 <= number <= 40 else
                            mixed(key, rank, number, rng, puzzle)
                            or daily(key, rank, number, rng, puzzle)
                            or everyday(key, rank, rng, puzzle) or visual(key, rank, rng, puzzle)
                            or reasoning(key, rank, rng, puzzle))
                    if not data:
                        raise ValueError(f"Missing generator: {key}")
                    if configuration(key, data) not in patterns and fingerprint(data) not in seen:
                        break
                else:
                    raise ValueError(f"Expand the {key} templates before adding {uid}")
                path = root / level / key / (uid + ".json")
                record = dict(id=uid, category=name, difficulty=level, language="en", seconds=60, **data)
                register(path, record)
                pending[path] = record

    for path, record in pending.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("x", encoding="utf8", newline="\n") as out:
            json.dump(record, out, indent=2, ensure_ascii=False)
            out.write("\n")
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(("id", "difficulty", "type", "category", "path", "sha256"))
    ordered = sorted(rows, key=lambda x: (LEVELS.index(x[0]), *x[1:]))
    for key in ordered:
        writer.writerow(rows[key])
    index = root / "index.csv"
    if not index.exists() or index.read_text(encoding="utf8") != buffer.getvalue():
        index.write_text(buffer.getvalue(), encoding="utf8", newline="\n")
    # A classic script works from file:// where fetch of local JSON is blocked.
    bundle = root / "bank.js"
    script = "const puzzles = [\n" + ",\n".join(player[k] for k in ordered) + "\n];\n"
    if not bundle.exists() or bundle.read_text(encoding="utf8") != script:
        bundle.write_text(script, encoding="utf8", newline="\n")
    print(f"{len(pending)} added; {len(rows)} indexed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=int, default=20, help="Minimum per type and level")
    parser.add_argument("--category", choices=categories())
    parser.add_argument("--difficulty", choices=LEVELS)
    args = parser.parse_args()
    if args.target < 1:
        parser.error("target must be positive")
    build(ROOT, args.target, args.category, args.difficulty)
