"""Everyday visual reasoning. Each generator receives a seeded Random."""
from collections import Counter
from itertools import permutations


def lift(rank, n, r, make):
    top = 12 + rank * 4
    stops = sorted(r.sample(range(1, top + 1), r.randint(5, 7) + rank),
                   reverse=r.choice([True, False]))
    start = stops.pop(0 if not rank else r.randint(1, 2))
    ahead = [s for s in stops if (s - start) * (stops[-1] - start) > 0]
    route = ahead + [s for s in reversed(stops) if s not in ahead]
    end = r.choice(route[len(ahead):] if rank == 2 else ahead[1:])
    ride = route[:route.index(end)+1]
    before = rank > 0 and n % 2 == 0
    rule = " It reverses only after the last lit floor ahead." if rank == 2 else ""
    question = (f"Neha boards here and exits on floor {end}. The lift stops only at lit floors.{rule} "
                "After boarding, how many times do the doors open "
                + ("before her exit floor?" if before else "including her exit?"))
    panel = dict(start=start, top=top, up=stops[-1] > start, lit=sorted(stops))
    return make(question, len(ride)-before, [panel, end, before], visual=panel,
                explanation="Stops: " + " → ".join(map(str, ride)) +
                (". Exclude the final stop." if before else ". Count the final stop too."))


def clock(rank, n, r, make):
    h = r.randrange(12)
    m = r.randrange(0, 60, [15, 5, 1][rank])
    target = f"{h or 12}:{m:02}"
    options = ["Neither", "Hour hand", "Minute hand", "Both"]
    error = r.choice([0, 0, 0, 1, 2, 3]) if not rank else r.randrange(4)
    hour = 30*h + m/2
    minute = 6*m
    face = dict(target=target, hour=(hour + (30 if not rank else r.choice([-15, 15]))) % 360
                if error & 1 else hour, minute=(minute + [90, 30, 12][rank]) % 360
                if error & 2 else minute)
    if not rank:
        question = "Does the clock match the time below it?"
        answer = "No" if error else "Yes"
        choices = ["Yes", "No"]
    else:
        question = "Which hands need adjusting to match the time below the clock?"
        answer, choices = options[error], options
    return make(question, answer, face, visual=face, options=choices,
                explanation=f"At {target}, the long blue hand belongs at minute {m} and the short "
                f"hand {m}/60 of the way from {h or 12} to {h+1}. Hands to adjust: {options[error]}.")


def cart(rank, n, r, make):
    shops = ["Mela", "Tara", "Utsav", "Rang", "Neel"][:3+rank]
    size = r.choice("SML")
    days = r.sample(range(1, 7), len(shops))
    totals = r.sample(range(650, 1101, 25), len(shops))
    rows = []
    for i, shop in enumerate(shops):
        fee = r.choice([0, 30, 50, 80])
        price = r.randrange(300, 501, 25)
        stock = r.choice("SML".replace(size, "")) if rank and i == len(shops)-1 else size
        rows.append([shop, stock, price, totals[i]-price-fee, fee, days[i]])
    r.shuffle(rows)
    fast = rank == 2 and n % 2
    eligible = [i for i, row in enumerate(rows) if row[1] == size]
    costs = [sum(row[2:5]) for row in rows]
    times = [row[-1] for row in rows]
    limits, objective = (costs, times) if fast else (times, costs)
    limit = sorted(limits[i] for i in eligible)[-2 if rank else -1]
    valid = [i for i in eligible if limits[i] <= limit]
    best = min(valid, key=objective.__getitem__)
    goal = (f"delivers fastest within ₹{limit}" if fast else
            "is cheapest" + (f" with delivery in at most {limit} days" if rank else ""))
    question = f"Meera needs a size {size} kurta and one scarf from the same shop. Which shop {goal}? Include delivery."
    detail = "; ".join(f"{rows[i][0]}: ₹{costs[i]}, {times[i]}d" for i in valid)
    return make(question, rows[best][0], [sorted(rows), size, goal], visual=dict(rows=rows),
                options=[row[0] for row in rows], explanation="Qualifying shops (kurta + scarf + fee): " + detail + ".")


def time_text(t):
    return f"{t//60%24:02}:{t%60:02}" + (" tomorrow" if t >= 1440 else "")


def status(rank, n, r, make):
    names = ["Photo", "Poll", "Video", "Song", "Note"][:3+rank]
    step = [60, 30, 15][rank]
    base = [420, 720, 1080][rank]
    starts = sorted(r.sample(range(base, base+360, step), len(names)))
    while True:
        durations = r.sample(range(60, 541, step), len(names))
        ends = [a+b for a, b in zip(starts, durations)]
        if len(set(ends)) == len(names):
            break
    rows = [[name, time_text(t), f"{d//60}h {d%60:02}m"] for name, t, d in zip(names, starts, durations)]
    mode = n % 3
    if mode == 0:
        when = r.choice(sorted(ends)[:-1])
        question = f"How many statuses are visible at {time_text(when)}? Each disappears exactly at expiry."
        answer = sum(a <= when < b for a, b in zip(starts, ends))
        options = list(map(str, range(len(names)+1)))
    elif mode == 1:
        question, answer, options = "Which status disappears first?", names[ends.index(min(ends))], names
    else:
        question, answer, options = "Which status stays up for the longest duration?", names[durations.index(max(durations))], names
    detail = ", ".join(f"{name}: {time_text(t)}" for name, t in zip(names, ends))
    return make("Anu posts these today. " + question, answer, [starts, durations], visual=dict(rows=rows),
                options=options, explanation="Add each lifetime to its posting time. Expiries: " + detail +
                (". Compare durations, not expiry times." if mode == 2 else "."))


def returns(rank, n, r, make):
    brands = r.sample("Aara Tara Kites Nila Sutra Ritu Naya Mela Loom Indi Zaraa Mora".split(),
                      r.randint(3, 5)+rank)
    tags = brands + r.choices(brands, k=3+rank*2)
    r.shuffle(tags)
    counts = Counter(tags)
    rule = ""
    if rank == 1:
        rule = f" {brands[0]} collects its own clothes."
        del counts[brands[0]]
    if rank == 2:
        rule = f" {brands[0]} and {brands[1]} share one counter."
        counts[brands[0]+"/"+brands[1]] = counts.pop(brands[0])+counts.pop(brands[1])
    repeat = rank == 2 and n % 2 == 0
    goal = "How many counters receive at least two items?" if repeat else "How many counters must Ravi visit?"
    return make(f"Each brand has its own return counter unless stated otherwise.{rule} {goal}",
                sum(v >= (2 if repeat else 1) for v in counts.values()),
                [sorted(tags), rule, repeat], visual=dict(tags=tags),
                explanation="Items per counter: " + ", ".join(f"{k}: {v}" for k, v in counts.items()) + ".")


def illustrated(make, r, question, board, correct, others, why):
    choices = [correct, *others]
    r.shuffle(choices)
    letters = list("ABCD")
    return make(question, letters[choices.index(correct)], [board, sorted(choices)],
                options=letters, visual=dict(board=board, choices=choices), explanation=why)


def outfit(rank, n, r, make):
    cap, jeans, shirt, spare = r.sample("blue red green purple orange black".split(), 4)
    match = "cap" if n % 2 else "shirt"
    shoes = cap if match == "cap" else shirt
    correct = [cap, shirt, jeans, shoes]
    rules = [f"{jeans} jeans", f"a {shirt} shirt"]
    if rank:
        rules.append(f"shoes matching the {match}")
    if rank == 2:
        rules.append(f"no {spare} cap")
    others = [[cap, shirt, spare, shoes], [cap, spare, jeans, spare if match == "shirt" else shoes]]
    if rank == 2:
        others[r.randrange(2)] = [spare, shirt, jeans, spare if match == "cap" else shirt]
    others.append([cap, shirt, jeans, spare] if rank else [shirt, jeans, shirt, cap])
    return illustrated(make, r, "Find Priya’s outfit: " + ", ".join(rules) + ".", None, correct, others,
                       f"The {cap} cap, {shirt} shirt, {jeans} jeans and {shoes} shoes meet every rule.")


LINES = ("012", "345", "678", "036", "147", "258", "048", "246")


def won(board):
    return any(board[int(line[0])] != "." and len({board[int(i)] for i in line}) == 1 for line in LINES)


def boards(rank, n, r, make):
    impossible = n % 2 == 0
    goal = "impossible" if impossible else "possible"
    if rank and n % 3:
        piece, name, rule = r.choice([("R", "rook", "along a row or column"),
                                      ("B", "bishop", "diagonally"), ("N", "knight", "in a 2-by-1 L")])
        # Kings at a1 and h8; keep the starting position out of check.
        def legal(a, b):
            dx, dy = abs(a%8-b%8), abs(a//8-b//8)
            return {"R": dx*dy == 0, "B": dx == dy, "N": dx*dy == 2}[piece]

        start = r.choice([i for i in range(64) if i not in (7, 56) and not legal(i, 7)])
        def position(i):
            cells = ["."]*64
            cells[7], cells[56], cells[i] = "k", "K", piece
            return "".join(cells)

        squares = [i for i in range(64) if i not in (start, 7, 56)]
        good = [i for i in squares if legal(start, i)]
        bad = [i for i in squares if i not in good]
        if len(good) < 3 and impossible:
            return boards(rank, n, r, make)
        dest = r.choice(bad if impossible else good)
        others = r.sample(good if impossible else bad, 3)
        why = f"A {name} moves {rule}. The move shown in the answer " + ("breaks" if impossible else "follows") + " that rule."
        return illustrated(make, r, f"Chess: White moves the {name} once. Which board is {goal}?",
                           position(start), position(dest), list(map(position, others)), why)

    cells = ["."]*9
    for i, mark in zip(r.sample(range(9), 2+rank), "XOXO"):
        cells[i] = mark
    start = "".join(cells)
    moves = ("X", "OX", "XOX")[rank]
    good, bad = {}, set()
    for path in permutations([i for i, c in enumerate(start) if c == "."], len(moves)):
        cells = list(start)
        for i, mark in zip(path, moves):
            if won(cells):
                break
            cells[i] = mark
        else:
            good["".join(cells)] = path
        cells = list(start)
        for i, mark in zip(path, moves):
            cells[i] = "O" if mark == "X" else "X"
        bad.add("".join(cells))
    # In two moves reversing the marks can itself be legal.
    bad.difference_update(good)
    for board in good:
        bad.add(board.replace(moves[0], "O" if moves[0] == "X" else "X", 1))
    if min(len(good), len(bad)) < 3:
        return boards(rank, n, r, make)
    correct = r.choice(sorted(bad if impossible else good))
    others = r.sample(sorted(good if impossible else bad), 3)
    why = ("Existing marks cannot change. Add only the stated marks in order, stopping at a win."
           if impossible else "Number cells 1–9 in reading order: " +
           ", then ".join(f"{m} in {i+1}" for m, i in zip(moves, good[correct])) + ".")
    if moves == "X" and not impossible:
        question = "Tic-tac-toe: It is X's turn. Which board could result if X places one mark in an empty square?"
    else:
        question = f"Tic-tac-toe: which board is {goal} after exactly {' → '.join(moves)}? Stop at a win."
    return illustrated(make, r, question, start, correct, others, why)


GENERATORS = {"lift-stops": lift, "analogue-clock-check": clock, "shopping-cart": cart,
              "status-expiry": status, "changing-room-returns": returns,
              "dress-the-mannequin": outfit, "board-game-moves": boards}


def daily(key, rank, number, rng, make):
    if key in GENERATORS:
        return GENERATORS[key](rank, number, rng, make)
