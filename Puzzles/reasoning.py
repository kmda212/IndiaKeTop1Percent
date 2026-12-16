from everyday import DAYS, NAMES, WORDS


EMOJI = {
    "🌧🧥": "raincoat", "☀🌻": "sunflower", "⭐🐟": "starfish", "🔥🚚": "fire truck",
    "🍯🐝": "honeybee", "🌙💡": "moonlight", "🏠🚤": "houseboat", "🦶⚽": "football",
    "📚🐛": "bookworm", "❄👨": "snowman", "🦷🪥": "toothbrush", "🧊🍵": "iced tea",
    "🍎🥧": "apple pie", "🥛🍫": "milk chocolate", "🌴🥥": "coconut palm",
    "🍌🍞": "banana bread", "🍋🍵": "lemon tea", "🍅🥣": "tomato soup",
    "🧀🍔": "cheeseburger", "🥕🍰": "carrot cake", "🥭🧃": "mango juice",
    "🧄🍞": "garlic bread", "🍄🍕": "mushroom pizza", "🥔🍟": "potato fries",
    "🐟🥪": "fish sandwich", "🥜🧈": "peanut butter", "🍇🧃": "grape juice",
    "🍓🍦": "strawberry ice cream", "🥚🥪": "egg sandwich", "🍊🧃": "orange juice",
}


def reasoning(key, d, r, q):
    n = 3+d
    a, b, c = r.sample(range(2, 14+4*d), 3)
    if key == "water-flow":
        pipes = {}
        while len(pipes)<n:
            rate = r.randint(1,4+d)
            time = r.randint(2,12)
            pipes[time] = [rate*time,rate]
        tanks = []
        for capacity, rate in pipes.values():
            drain = r.randint(1, 3) if n >= 4 else 0
            extra = r.randint(1, rate) if n == 5 else 0
            blocked = bool(extra and len(tanks) % 2 == 0)
            inlet = rate + drain - (0 if blocked else extra)
            tanks.append(dict(capacity=capacity, inlet=inlet, drain=drain, extra=extra, blocked=blocked))
        question = "All taps turn on together. Which empty tank fills first?"
        if n >= 4:
            question += " Each drain removes water at the rate shown from the start."
        if n == 5:
            question += " A crossed-out tap supplies no water."
        return q(question, list(pipes).index(min(pipes))+1, sorted(pipes.values()),
                 visual=tanks, options=[str(i+1) for i in range(n)])
    if key == "gear-rotation":
        teeth = r.sample(range(10,31,2),n)
        turns = teeth[-1]*r.randint(1,n)
        direction = "clockwise" if n%2 else "anticlockwise"
        return q(f"Meshed gears in a line have {teeth} teeth. The first turns {turns} times clockwise. "
                 "How many turns does the last make and in which direction?",
                 f"{turns*teeth[0]//teeth[-1]} {direction}", [teeth[0],teeth[-1],n,turns])
    if key == "balance-scales":
        factor = r.randint(2,n+1)
        extra = c if d else 0
        text = f"{a} identical apples balance {b} identical oranges."
        if extra:
            text += f" Put {extra} oranges with the apples on the new scale."
        return q(text+f" With {a*factor} apples on that side, how many oranges balance it?",
                 b*factor+extra, [a,b,factor,extra])
    if key == "pulleys":
        strands = r.randint(1,2+d)
        height = r.randint(2,25)
        slack = b if d else 0
        return q(f"A toy lift has {strands} supporting rope sections. Each must shorten by the lift's rise. "
                 f"With {slack} cm of slack to take up first, how many cm must you pull to raise it {height} cm?",
                 strands*height+slack, [strands,height,slack])
    if key == "domino-effect":
        reach = r.randint(3,8)
        gaps = r.choices(range(1,reach+1),k=3+2*d)
        gaps.insert(r.randint(1,len(gaps)), reach+1)
        return q(f"The first domino falls. A falling tile reaches at most {reach} cm. "
                 f"Successive gaps in cm: {gaps}. How many tiles fall, including the first?",
                 gaps.index(reach+1)+1, [reach,gaps])
    if key == "paper-folding":
        folds = r.randint(1,4)
        holes = r.randint(1,8)
        before = a if d else 0
        final = b if d==2 else 0
        text = f"Fold paper in half {folds} time(s) and punch {holes} holes through all layers."
        if before:
            text = f"Punch {before} holes in a flat sheet. " + text
        if final:
            text += f" Unfold once and punch {final} more through all remaining layers."
        return q(text+" No holes overlap or touch folds. How many holes when fully open?",
                 before+holes*2**folds+final*2**(folds-1), [folds,holes,before,final])
    if key == "ball-and-ramps":
        steps = r.choices([-1,1], k=n+2)
        start = r.randint(len(steps)+1,len(steps)+6)
        return q(f"A marble starts above basket {start}. Each ramp shifts it one basket in the arrow "
                 "direction. Basket numbers increase to the right. Where does it land?",
                 start+sum(steps), [start,steps], visual=" ".join("←" if x<0 else "→" for x in steps))
    if key == "container-capacity":
        volume = 500*a
        reserve = 50*c if d else 0
        size = 50*b
        return q(f"A stall has {volume} ml of juice and keeps {reserve} ml aside. "
                 f"How many full {size} ml bottles can it sell?", (volume-reserve)//size,
                 [volume,reserve,size])
    if key == "moving-mechanisms":
        parts = r.choices(["lever","rod"], k=n+1)
        start = r.choice(["up","down"])
        up = (start=="up") != (parts.count("lever")%2==1)
        return q(f"A puppet's input moves {start}. Each lever reverses motion; each rod preserves it. "
                 f"Links in order: {', '.join(parts)}. Which way does the hand move?",
                 "up" if up else "down", [start,parts])
    if key == "truth-and-lies":
        boxes = list("ABCDE"[:n])
        while True:
            signs = [(r.choice(boxes),r.choice([True,False])) for _ in boxes]
            counts = [sum((box==target)==positive for target,positive in signs) for box in boxes]
            unique = [i for i,count in enumerate(counts) if count and counts.count(count)==1]
            if unique:
                break
        winner = r.choice(unique)
        clues = [("In " if yes else "Not in ")+box for box,yes in signs]
        return q(f"One prize is in one of {boxes}. Exactly {counts[winner]} sign(s) are true. "
                 f"Signs: {', '.join(clues)}. Which box wins?", boxes[winner],
                 [sorted(signs),counts[winner]])
    if key == "who-owns-what":
        people = r.sample(NAMES,n)
        pets = r.sample("dog cat parrot fish rabbit turtle hamster".split(),n)
        clues = [f"{people[0]} owns the {pets[0]}"]
        for i in range(1,n-1):
            clues.append(f"{people[i]} owns either the {pets[i-1]} or the {pets[i]}")
        r.shuffle(clues)
        return q(f"{people} have one pet each from {pets}, all different. " + ". ".join(clues)
                 + f". Who owns the {pets[-1]}?", people[-1], dict(zip(people,pets)))
    if key == "seating-arrangements":
        row = r.sample(NAMES,n+1)
        clues = [f"{x} is immediately left of {y}" for x,y in zip(row,row[1:])]
        r.shuffle(clues)
        seat = r.randrange(1,n)
        return q("At the cinema: " + ". ".join(clues) + f". Who sits in seat {seat+1} from the left?",
                 row[seat], row)
    if key == "scheduling":
        days = r.sample(DAYS, 2*n-1 if d<2 else 7)
        groups = [[days[0]]+days[1:n], [days[0]]+days[n:]]
        if d==2:
            groups.append([days[0]]+r.sample(days[1:],4))
        return q(f"Each team's available days: {[r.sample(g,len(g)) for g in groups]}. "
                 "Which day works for everyone?", days[0], sorted(sorted(g) for g in groups))
    if key == "minimum-moves":
        row = r.sample(range(1,n+2),n+1)
        moves = sum(x>y for i,x in enumerate(row) for y in row[i+1:])
        return q(f"Books are numbered {row}. What is the minimum number of adjacent swaps "
                 "to put them in ascending order?", moves, row)
    if key == "route-optimization":
        routes = {}
        while len(routes)<3:
            legs = r.choices(range(1,10), k=n-1)
            routes[sum(legs)] = legs
        return q(f"Three delivery routes have these legs in km: {list(routes.values())}. "
                 "How long is the shortest route in km?", min(routes), sorted(sorted(x) for x in routes.values()))
    if key == "venn-diagrams":
        neither = r.randint(1,9) if d else 0
        text = f"Of {a+b+c+neither} pupils, {a+c} play cricket and {b+c} play football."
        if d==1:
            return q(text+f" {c} play both. How many play neither?", neither, [sorted([a,b]),c,neither])
        return q(text+f" {neither} play neither. How many play both?", c, [sorted([a,b]),c,neither])
    if key == "elimination-puzzles":
        limit = r.randint(5,15)*10
        winner = r.randint(2,limit//5-1)*5
        menu = [(winner,"veg","open"),(limit+a,"veg","open"),(limit-b,"meat","open")]
        if d:
            menu.append((limit-c,"veg","closed"))
        if d==2:
            menu.append((limit,"veg","open"))
        r.shuffle(menu)
        return q(f"Which open stall offers a vegetarian meal for less than ₹{limit}? Enter its stall number.",
                 menu.index((winner,"veg","open"))+1, [limit,sorted(menu)], visual=menu)
    if key == "emoji-puzzles":
        symbols = r.sample(list(EMOJI),d+1)
        options = {", ".join(EMOJI[s] for s in symbols)}
        answer = next(iter(options))
        while len(options)<4:
            other = symbols.copy()
            other[r.randrange(d+1)] = r.choice(list(EMOJI))
            options.add(", ".join(EMOJI[s] for s in other))
        return q("Which list matches these picture clues in order?", answer, symbols,
                 visual=" | ".join(symbols), options=sorted(options))
    if key == "picture-equations":
        m = d+1
        return q(f"At a stall, {m} × 🥭 + 🍌 costs Rs {m*a+b}. "
                 f"{m+1} × 🥭 + 🍌 costs Rs {(m+1)*a+b}. What does one 🍌 cost in rupees?",
                 b, [a,b])
    if key == "rebus-puzzles":
        word = r.choice([w for w in WORDS if len(w)==4+d])
        inside = r.choice("IN ON AT UP TO BY".split())
        cut = r.randrange(1,len(word))
        return q(f"Read this word picture as 'X inside Y'. Which two-letter word is hidden "
                 f"inside {word}?", inside, [word,inside,cut], visual=word[:cut]+inside+word[cut:])
    if key == "hidden-assumptions":
        total = a+b+c
        text = f"A farmer owns {total} sheep. All but {a} go indoors."
        if d:
            text += f" Then {b} come back out."
        if d==2:
            text += f" Half of those {b} (round down) go back in."
        return q(text+" How many remain outside?", a+(b if d else 0)-(b//2 if d==2 else 0),
                 [total,a,b if d else 0,d==2])
