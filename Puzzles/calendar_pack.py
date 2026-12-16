"""Curated calendar challenges for IDs 21–40 in each level."""
from functools import lru_cache


@lru_cache
def read_pack(requirements):
    text = requirements.read_text(encoding="utf8")
    section = text.split("#### Calendars — puzzle patterns\n", 1)[-1].split("\n#### ", 1)[0]
    pack = {"easy": [], "medium": [], "hard": []}
    for line in section.splitlines():
        if line.startswith(("> | Easy |", "> | Medium |", "> | Hard |")):
            level, name, question, answer, explanation = line[4:-2].split(" | ")
            pack[level.lower()].append((name, question, answer, explanation))
    if any(len(rows) != 20 for rows in pack.values()):
        raise ValueError("Expected 20 calendar challenges per level in GameRequirements.md")
    return pack


def grid(first=1, last=31, width=7, hidden=(), marked=(), replacements=None, **style):
    replacements = replacements or {}
    cells = ["?" if n in hidden else replacements.get(n, n) for n in range(first, last+1)
             if (n-first) % 7 < width]
    cells += [None] * (-len(cells) % width)
    return dict(weeks=[cells[i:i+width] for i in range(0, len(cells), width)],
                marked=list(marked), **style)


GRIDS = {
    "Missing calendar date": grid(12, 18, hidden=[15]),
    "Incorrect date": grid(replacements={18: 19}),
    "Missing calendar square": grid(8, 24, width=3, hidden=[16]),
    "Calendar diagonal": grid(last=28, marked=[2, 10], hidden=[18]),
    "Calendar memory": grid(marked=[4, 13, 22]),
    "Swapped dates": grid(replacements={9: 23, 23: 9}),
    "Calendar rotation": grid(4, 20, width=3, hidden=[12], rotated=True),
    "Torn calendar": grid(-1, 31, hidden=[8, 9, 15, 16], replacements={-1: None, 0: None}),
    "Calendar sum": grid(),
    "Birthday detective": grid(),
    "Wedding planner": grid(last=30),
    "Calendar puzzle pieces": grid(hidden=[10, 11, 17, 18]),
    "Calendar bingo": grid(last=28),
    "Vacation planning": grid(last=28, marked=[10, 19]),
    "Calendar maze": grid(last=21, marked=[10]),
}

CHOICES = {
    "Month transition": ["1 May", "2 May", "3 May", "4 May"],
    "Impossible date": ["31 January", "31 March", "31 April", "31 May"],
    "Leap year": ["1 March", "29 February", "2 March"],
    "Calendar memory": ["4, 12, 22", "4, 13, 21", "4, 13, 22", "5, 13, 22"],
    "Swapped dates": ["9, 16", "9, 23", "16, 23", "9, 30"],
    "Appointment conflicts": ["Dance and cricket", "Dance and tuition", "Tuition and cricket"],
    "EMI payments": ["28 February", "1 March", "29 February"],
    "Subscription expiry": ["3 April", "4 April", "5 April", "6 April"],
    "Bank holidays": ["3, 17", "9, 23", "10, 24", "11, 25"],
    "Year transition": ["4 January", "5 January", "6 January", "7 January"],
    "Calendar sum": ["14, 15, 16", "15, 16, 17", "16, 17, 18", "9, 16, 23"],
    "Calendar puzzle pieces": ["10 11 / 16 17", "9 10 / 16 17", "10 11 / 17 18", "10 11 / 18 19"],
    "Rotating work shifts": ["Asha", "Bala", "Charu"],
    "Leap-year exception": ["2000", "2024", "2100", "2400"],
    "Identical calendars": ["2029", "2030", "2031", "2032"],
    "Missing month": ["July and September", "September and November", "October and November"],
    "Mystery month": ["April", "June", "September", "November"],
}


def challenge(requirements, level, number, puzzle):
    name, question, answer, explanation = read_pack(requirements)[level][number-21]
    details = {}
    if name in CHOICES:
        details["options"] = CHOICES[name]
    if name in GRIDS:
        details["preview" if name == "Calendar memory" else "visual"] = GRIDS[name]
    return puzzle(question, answer, ["calendar", name], subtype=name,
                  explanation=explanation, **details)
