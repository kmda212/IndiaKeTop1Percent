from itertools import product
from math import prod


WORDS = """LAMP KITE TREE MILK CAKE BOAT RAIN FISH BOOK ROAD STAR MOON DOOR BALL BELL HAND SAND
PARK SHOP RICE BIKE BIRD LEAF SALT CORN FORK BEAR WOLF DUCK PEAR
MANGO TIGER TABLE CHAIR HOUSE WATER TRAIN BREAD GREEN CLOCK GLASS BRUSH GRAPE LEMON
SUGAR RIVER HORSE LIGHT SHEEP SHOES BEACH CLOUD PLANT SHIRT PLATE PIANO FLUTE APPLE BRICK
MARKET SCHOOL GARDEN WINDOW BASKET FLOWER ORANGE BANANA PENCIL CAMERA BRIDGE BOTTLE
TEMPLE CANDLE TURTLE PARROT FOREST PILLOW LADDER TOMATO POTATO CARROT BUTTER TICKET
MONKEY RABBIT COFFEE CHERRY PEPPER""".split()
NAMES = "Riya Dev Pia Arun Ravi Tara Asha Noor Kiran Ali Joy Jai".split()
DAYS = "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()
SEGMENTS = [set(s) for s in ("abcefg", "cf", "acdeg", "acdfg", "bcdf", "abdfg",
                             "abdefg", "acf", "abcdefg", "abcdfg")]


def clock(minutes):
    return f"{minutes // 60 % 24:02}:{minutes % 60:02}"


def match_score(score):
    start = [SEGMENTS[int(d)] for d in score]
    choices = [[(digit, len(old - new), len(new - old)) for digit, new in enumerate(SEGMENTS)
                if len(old - new) <= 1 and len(new - old) <= 1] for old in start]
    return max("".join(str(d) for d, _, _ in move) for move in product(*choices)
               if sum(a for _, a, _ in move) == sum(b for _, _, b in move) == 1)


def projections(model, paint, limit):
    front, side = [], []
    for z in range(limit, 0, -1):
        front.append("".join(next((paint[y][x] for y in (1, 0) if model[y][x] >= z), ".")
                             for x in range(3)))
        side.append("".join(next((paint[y][x] for x in (2, 1, 0) if model[y][x] >= z), ".")
                            for y in (1, 0)))
    return {"Front": front, "Right side": side,
            "Top": ["".join(colour if h else "." for colour, h in zip(colours, row))
                    for colours, row in zip(paint, model)]}


def three_views(d, r, q):
    limit = 2+d
    paint = ["".join(r.sample("BYRM", 3)) for _ in range(2)]
    heights = r.choices(range(1,limit+1), k=3)
    model = [heights.copy(), heights.copy()]
    gap, pair, other = r.sample(range(3), 3)
    model[r.randrange(2)][gap] = 0
    model[0][pair] = model[1][pair] = limit
    model[r.randrange(2)][other] = r.randint(1, limit)
    # Moving the single stack across the gap preserves the front view.
    while paint[0][pair] == paint[1][pair] or paint[0][gap] != paint[1][gap]:
        paint[1] = "".join(r.sample("BYRM", 3))
    if r.choice([True, False]):
        model[r.randrange(2)][pair] -= 1
    views = projections(model, paint, limit)
    choices = [model]
    for y in range(2):
        variant = [row.copy() for row in model]
        variant[y][pair] = limit if variant[y][pair] < limit else limit-1
        if projections(variant, paint, limit) == views:
            # A taller neighbour can hide the change. Alter the exposed stack instead.
            variant[y][pair] = model[y][pair]
            x = max(i for i, h in enumerate(model[y]) if h)
            variant[y][x] = 1 if model[y][x] > 1 else 2
        choices.append(variant)
    swapped = [row.copy() for row in model]
    swapped[0][gap], swapped[1][gap] = swapped[1][gap], swapped[0][gap]
    choices.append(swapped)
    r.shuffle(choices)
    letters = list("ABCD")
    return q("Which stack matches all three views? The dark edge marks the front. "
             "In the right-side view, the front is on the left.",
             letters[choices.index(model)], model, options=letters,
             visual=dict(views=views, paint=paint, models=choices))


def everyday(key, d, r, q):
    n = 3 + d
    a, b = r.sample(range(3, 16 + 6*d), 2)
    if key == "matchsticks":
        score = r.choice("23569") + "".join(r.choices("0123456789", k=d+1))
        return q(f"The matchstick scoreboard reads {score}. Using standard seven-segment digits, "
                 "move exactly one match to an empty segment. What is the largest possible score?",
                 match_score(score), score, visual=score)
    if key == "3d-views":
        return three_views(d, r, q)
    if key == "family-relationships":
        chain = r.choices(["mother", "father"], k=d+1)
        relation = r.choice(["sister", "brother", "mother", "father", "sister's daughter",
                             "brother's son", "sister's son", "brother's daughter",
                             "sister's husband", "brother's wife", "mother's sister", "father's brother"])
        # Trace from the last named parent, not from the player.
        pools = {"mother": ["Mira", "Pia", "Tara", "Uma"], "father": ["Raj", "Dev", "Jay", "Ram"]}
        names = []
        for role in chain:
            names.append(pools[role].pop(r.randrange(len(pools[role]))))
        clues = [f"{person} is {child}'s {role}" for person, child, role in
                 zip(names, ["Sam"] + names, chain)]
        labels = {"mother": "grandmother", "father": "grandfather", "sister": "aunt",
                  "brother": "uncle", "sister's husband": "uncle", "brother's wife": "aunt",
                  "mother's sister": "great-aunt", "father's brother": "great-uncle"}
        target = (["Sam"] + names)[-2]
        r.shuffle(clues)
        return q(". ".join(clues) + f". How is {names[-1]}'s {relation} related to {target}?",
                 labels.get(relation, "first cousin"), [chain, relation])
    if key == "queue-positions":
        leave = r.randint(1, a-1) if d else 0
        join = r.randint(2, 8) if d == 2 else 0
        text = f"At the ticket counter, {a} people are ahead of Pia and {b} behind her."
        if leave:
            text += f" {leave} from the front leave."
        if join:
            text += f" Another {join} join at the back."
        return q(text + " How many people are now in line, including Pia?", a+b+1-leave+join,
                 [min(a,b), max(a,b), leave, join])
    if key == "age-ordering":
        ages = sorted(r.sample(range(6, 22), n))
        names = r.sample(NAMES, n)
        clues = [f"{name} is {age}" for name, age in zip(names, ages)] if not d else [
            f"{names[i]} is {ages[i]-ages[i-1]} year(s) older than {names[i-1]}" for i in range(1,n)]
        r.shuffle(clues)
        pos = r.randrange(n)
        return q(". ".join(clues) + f". Youngest first, who bats in position {pos+1}?",
                 names[pos], [ages if not d else [y-x for x,y in zip(ages,ages[1:])], pos])
    if key in ("word-games", "word-jumbles", "codes-and-ciphers"):
        word = r.choice([w for w in WORDS if len(w) == 4+d])
        if key == "word-games":
            extra = r.sample(range(1, len(word)+d+1), d+1)
            letters = iter(word)
            sign = "".join(r.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") if i in extra else next(letters)
                           for i in range(len(word)+d+1))
            return q(f"A shop sign reads {sign}. Cross out positions {sorted(extra)} "
                     "(count from 1 on the original). What remains?", word, word)
        if key == "codes-and-ciphers":
            code = "-".join(str(ord(c)-64) for c in word)
            return q(f"The treasure clue uses A=1 to Z=26. Decode {code}.", word, word)
        scrambled = word
        while scrambled == word:
            scrambled = "".join(r.sample(word, len(word)))
        options = [word] + r.sample([w for w in WORDS if len(w)==len(word) and sorted(w)!=sorted(word)],3)
        r.shuffle(options)
        return q(f"Which word did the sign painter mix up as {scrambled}?", word, sorted(word), options=options)
    if key == "item-frequency":
        items = r.sample("tea milk lime soda water lassi coffee".split(), n)
        counts = r.sample(range(1, n+6), n)
        orders = [item for item, count in zip(items, counts) for _ in range(count)]
        r.shuffle(orders)
        return q("Which drink sold most? Orders: " + ", ".join(orders),
                 items[counts.index(max(counts))], sorted(counts))
    if key == "visual-counting":
        board = [" ".join(r.choices("🍎🍊🍐🍋", k=n+2)) for _ in range(n)]
        return q("One sticker per apple. How many stickers does this crate need?",
                 sum(row.count("🍎") for row in board), board, visual=board)
    if key == "path-tracing":
        lane = start = r.randrange(n)
        rows = []
        for _ in range(3+2*d):
            left = r.randrange(n-1)
            rows.append(f"{left+1}-{left+2}")
            if lane in (left, left+1):
                lane = 2*left+1-lane
        return q(f"At the fair, follow ribbon {start+1}. Lanes are numbered 1 to {n} from the left. "
                 f"At each crossing two lanes swap: {', '.join(rows)}. Which lane does it finish in?",
                 lane+1, [start, rows])
    if key == "everyday-maths":
        price = 5*a
        discount = r.choice([10,20,30]) if d else 0
        fee = b if d==2 else 0
        total = price*b*(100-discount)/100 + fee
        text = f"Ravi buys {b} notebooks at Rs {price} each."
        if discount:
            text += f" He gets {discount}% off the books."
        if fee:
            text += f" Delivery costs another Rs {fee}."
        return q(text+" How many rupees does he pay?", f"{total:g}", [price,b,discount,fee])
    if key == "number-patterns":
        step = 0 if not d else r.randint(1, 3*d)
        amounts = [a+i*b+step*i*(i-1)//2 for i in range(6)]
        rule = "The increase stays constant." if not d else "The increase grows by the same amount each week."
        return q(f"Weekly savings in rupees: {amounts[:-1]}. {rule} What comes next?",
                 amounts[-1], amounts[:-1])
    if key == "direction-sense":
        compass = "north east south west".split()
        start = r.randrange(4)
        turns = r.choices([-1,1], k=3+2*d)
        route = ", ".join("left" if t<0 else "right" for t in turns)
        return q(f"A cyclist faces {compass[start]} and makes these quarter turns: {route}. "
                 "Which way is she facing now?", compass[(start+sum(turns))%4], [start, turns])
    if key in ("clocks", "alarm-clocks"):
        start = r.randrange(72, 120)*5
        duration = 5*r.randint(3, 18+12*d)
        delay = r.randint(3, 15) if d else 0
        if key == "clocks":
            text = f"The {clock(start)} train takes {duration} minutes."
            if delay:
                text += f" It leaves {delay} minutes late."
            if d==2:
                text += f" Add a further {b} minutes for an unscheduled stop."
            return q(text+" When does it arrive (24-hour time)?",
                     clock(start+duration+delay+(b if d==2 else 0)), text)
        night = 60*r.randint(18,23) + (r.randrange(12)*5 if d else 0)
        morning = start if d else start//60*60
        text = f"It is {clock(night)}. Your alarm is set for {clock(morning)} tomorrow."
        if d==2:
            text += f" You snooze it twice for {delay} minutes each."
        return q(text+" How many minutes from now until the final ring?",
                 1440-night+morning+(2*delay if d==2 else 0), [night,morning,delay if d==2 else 0])
    if key == "calendars":
        start = r.randrange(7)
        days = r.randint(2,10)+d*15
        extra = a if d==2 else 0
        text = f"On {DAYS[start]} you borrow a book due {days} days later."
        if extra:
            text += f" The library extends the due date by {extra} days."
        return q(text+" What weekday is it due?", DAYS[(start+days+extra)%7], [start, days+extra])
    if key in ("shape-counting", "counting-squares"):
        if key == "shape-counting":
            fans = [r.randint(2, 8) for _ in range(d+2)]
            return q(f"Separate triangular flags have {fans} small triangular panels respectively. "
                     "All seams run from the apex to the base. How many triangles of all sizes "
                     "can you trace in total?", sum(x*(x+1)//2 for x in fans), sorted(fans))
        h = r.randint(2,4+d)
        w = r.randint(h,11)
        grids = [[h,w]] + [[r.randint(2,4),r.randint(4,7)] for _ in range(d)]
        total = sum((x-i)*(y-i) for x,y in grids for i in range(min(x,y)))
        subject = "this window" if len(grids) == 1 else "all these windows combined"
        return q(f"How many squares of all sizes can you trace along the pane edges in {subject}?",
                 total, sorted(grids), visual=grids)
    if key == "comparing-areas":
        rugs = {}
        while len(rugs)<n:
            sides = sorted(r.choices(range(2, 7+3*d), k=2))
            rugs[prod(sides)] = sides
        return q("Which rug covers the most floor? Give its number, starting at 1. "
                 f"Sizes in metres: {list(rugs.values())}", list(rugs).index(max(rugs))+1, sorted(rugs.values()))
    if key == "common-sense":
        place = r.randint(2,40)
        passed = r.randint(2,5) if d else 0
        gain = r.randint(1,passed) if d==2 else 0
        text = f"You pass the runner in position {place}."
        if passed:
            text += f" Then {passed} runners pass you."
        if gain:
            text += f" You overtake {gain} of them."
        return q(text+" No other places change. What position are you in?", place+passed-gain,
                 [place,passed,gain])
    if key == "card-games":
        suit = r.choice("hearts diamonds clubs spades".split())
        start = r.randint(2, 11-n)
        cards = list(range(start,start+n))
        missing = cards.pop(r.randrange(1,n-1))
        r.shuffle(cards)
        return q(f"Your {suit} are {cards}. Which {suit} card completes a run of {n} consecutive ranks?",
                 missing, [suit,sorted(cards)])
