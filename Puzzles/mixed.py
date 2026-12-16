from datetime import date, timedelta
from itertools import combinations, permutations

from everyday import clock, NAMES, WORDS


SUITS = "♥♦♣♠"
DECK = [f"{n}{s}" for s in SUITS for n in range(2, 11)]
PATTERNS = [
    ["Missing card", "Odd card out", "Suit counting", "Highest and lowest", "Simple card arithmetic"],
    ["Card memory", "Card swapping", "Hidden card", "Card elimination", "Card pyramid",
     "Card probability", "Card shuffling", "Best possible score"],
    ["Card arithmetic", "Card balancing", "Rummy-style grouping", "Card arrangement",
     "Card distribution", "Card flipping", "Card matrix (Sudoku)", "Card counting (guarantees)",
     "Card path", "Card deduction", "Last card standing", "Card magic trick"],
]


def mixed(key, d, number, r, q):
    if key == "repeating-numbers":
        return repeating(d, number, r, q)
    if key == "palindromes":
        return palindrome(d, number, r, q)
    if key == "card-games" and number > 20:
        kind = PATTERNS[d][(number-21) % len(PATTERNS[d])]
        data = cards(kind, r, q)
        data["subtype"] = kind
        data["pattern"] = [kind, data["pattern"]]
        return data


def repeating(d, number, r, q):
    if number % 3 == 1:
        target = r.choice([0, 671, 1342])
        minutes = r.randint(2, 58) if not d else r.randint(65, 97 if target == 0 else 265)
        start = (target-minutes) % 1440
        if not d and number == 1:
            start, minutes = 630, 41
        text = f"A 24-hour clock shows {clock(start)}."
        if d == 2:
            delay = r.randint(6, 30)
            text += f" It runs {delay} minutes slow. Your phone shows the correct time."
            minutes -= delay
        return q(text + " How many minutes until all four digits on " +
                 ("your phone" if d == 2 else "the clock") + " are identical?",
                 minutes, ["time", start])
    if number % 3 == 2:
        month = r.randint(2, 12)
        if not d:
            start = date(2028, month, r.randrange(1, month))
            if number == 2:
                start = date(2028, 12, 1)
        else:
            start = date(2028, month, r.randint(month+1, 28))
        target = start + timedelta(days=1)
        matches = 0
        while True:
            if target.day == target.month:
                matches += 1
                if matches == (2 if d == 2 else 1):
                    break
            target += timedelta(days=1)
        which = "second future" if d == 2 else "next"
        return q(f"Today is {start:%d %B %Y}. How many days until the {which} date "
                 "when day and month numbers match?", (target-start).days, ["date", start.isoformat()])
    width = 3+d
    target = int(str(r.randint(2, 9))*width)
    gap = r.randint(5, 85) if not d else r.randint(110, 985)
    step = r.choice([2, 3, 5]) if d == 2 else 1
    start = target - gap*step
    return q(f"A factory counter reads {start}. Each batch adds {step}. How many batches "
             "until every digit on the counter is the same?", gap, ["counter", start, step])


def palindrome(d, number, r, q):
    if not d and number == 1:
        return q("Which language name reads the same forwards and backwards in English?",
                 "Malayalam", "language", options=["Hindi", "Malayalam", "Tamil", "Telugu"])
    if not d and number % 2 == 0:
        age = 12 if number == 2 else r.randint(13, 86)
        return q(f"I turned {age} today. How many years until my age next reads the same "
                 "forwards and backwards?", 11-age%11, ["age", age])
    if not d:
        word = r.choice("LEVEL RADAR CIVIC KAYAK MADAM ROTOR REFER TENET STATS SOLOS NOON DEED PEEP".split())
        options = [word] + r.sample([w for w in WORDS if len(w)==len(word) and w!=w[::-1]], 3)
        r.shuffle(options)
        return q("Which word on the school poster reads the same in both directions?",
                 word, word, options=options)
    if number % 3 == 0:
        start = r.randrange(1440)
        hits = []
        for delta in range(1, 1441):
            digits = clock(start+delta).replace(":", "")
            if digits == digits[::-1]:
                hits.append(delta)
                if len(hits) == d:
                    break
        which = "next" if d == 1 else "second future"
        return q(f"A 24-hour clock reads {clock(start)}. How many minutes until the {which} "
                 "time that reads the same backwards, including leading zeros?",
                 hits[-1], ["clock", start])
    if number % 3 == 1:
        start = r.randint(1200, 8900) if d == 1 else r.randint(12000, 89000)
        end = start+1
        while str(end) != str(end)[::-1]:
            end += 1
        return q(f"The odometer reads {start} km. How many more whole kilometres until "
                 "the reading is a palindrome?", end-start, ["distance", start])
    start = r.randint(100, 790) if d == 1 else r.randint(1000, 7900)
    end = start+r.randint(25, 74)*(1 if d == 1 else 10)
    return q(f"How many ticket numbers from {start} to {end} inclusive read the same backwards?",
             sum(str(i)==str(i)[::-1] for i in range(start,end+1)), ["tickets",start,end])


def card_score(hand, q):
    score = 10
    steps = [str(score)]
    for card in hand:
        value = int(card[:-1])
        red = card[-1] in "♥♦"
        score += value if red else -value
        steps.append(f"{'+' if red else '−'} {value}")
    return q("You start with 10 points. Add the number on each red card (♥ or ♦) "
             "and subtract the number on each black card (♣ or ♠). "
             "What is your final score after all five cards?",
             score, sorted(hand), visual=hand, explanation=" ".join(steps) + f" = {score}")


def cards(kind, r, q):
    ranks = range(2, 11)
    if kind == "Missing card":
        rank = r.choice(ranks)
        suits = r.sample(SUITS, 4)
        return q("Which card completes all four suits of this rank?", f"{rank}{suits[0]}",
                 [rank, suits[0]], visual=[f"{rank}{s}" for s in suits[1:]],
                 options=[f"{rank}{s}" for s in SUITS])
    if kind == "Odd card out":
        a, b, c = r.sample(ranks, 3)
        hand = [f"{x}{r.choice(colour)}" for x in (a,b) for colour in ("♥♦","♣♠")]
        hand.append(f"{c}{r.choice(SUITS)}")
        r.shuffle(hand)
        return q("Pair equal ranks of opposite colours. Which rank is left over?", c, sorted(hand), visual=hand)
    if kind == "Suit counting":
        hand = r.sample(DECK, 10)
        suit = r.choice(hand)[-1]
        return q(f"How many cards show {suit}?", sum(c[-1]==suit for c in hand), sorted(hand), visual=hand)
    if kind == "Highest and lowest":
        hand = r.sample(ranks, 6)
        return q("How far apart are the highest and lowest cards?", max(hand)-min(hand),
                 sorted(hand), visual=hand)
    if kind == "Simple card arithmetic":
        values = r.sample(ranks, 5)
        hand = [f"{x}{r.choice('♥♦' if i<3 else '♣♠')}" for i,x in enumerate(values)]
        r.shuffle(hand)
        return card_score(hand, q)
    if kind == "Card memory":
        hand = r.sample(DECK, 9)
        pos = r.randint(2, 6)
        return q(f"Which card was number {pos} from the right?", hand[-pos], hand,
                 preview=hand, options=r.sample([hand[-pos]]+r.sample(hand[:3],3),4))
    if kind == "Card swapping":
        hand = sorted(r.sample(ranks, 7))
        i,j = sorted(r.sample(range(7), 2))
        hand[i],hand[j] = hand[j],hand[i]
        return q("Which two positions should swap to sort the cards from low to high? "
                 "Count from 1 and give the smaller position first.", f"{i+1}, {j+1}", hand, visual=hand)
    if kind == "Hidden card":
        value = r.choice([4,6,8,10])
        hand = [f"{value}♥", f"{value-2}♦", f"{value}♠", f"{value-1}♥", "3♣", "9♦"]
        r.shuffle(hand)
        return q(f"My card is red (♥ or ♦), even and higher than {value-2}. Which is it?",
                 f"{value}♥", sorted(hand), options=hand)
    if kind == "Card elimination":
        low = r.sample(range(2,7),4)
        hand = low + [13-x for x in low[:3]]
        r.shuffle(hand)
        return q("Remove pairs adding to 13 until none remain. Which value survives?",
                 low[-1], sorted(hand), visual=hand)
    if kind == "Card pyramid":
        a,b,c = r.sample(range(1,7),3)
        return q(f"Each card adds the two below it. The base is {a}, ?, {c} and the peak "
                 f"is {a+2*b+c}. Which value is missing?", b, [sorted([a,c]),b])
    if kind == "Card probability":
        red, black = r.sample(range(3,10), 2)
        return q(f"A bag holds {red} red and {black} black cards. After removing two red cards, "
                 "what is the chance of drawing red at random? Give the unreduced fraction.",
                 f"{red-2}/{red+black-2}", [red,black])
    if kind == "Card shuffling":
        hand = r.sample(ranks, 8)
        cut = r.randint(2, 5)
        return q(f"Top to bottom as shown. Move the top {cut} cards to the bottom in order, "
                 "then reverse the pile. What's second from the top?", hand[cut-2], [hand,cut], visual=hand)
    if kind == "Best possible score":
        hand = r.sample(ranks, 6)
        limit = r.randint(18,22)
        best = max(sum(group) for group in combinations(hand,3) if sum(group)<=limit)
        return q(f"Pick exactly three cards. What's the best total not exceeding {limit}?",
                 best, [sorted(hand),limit], visual=hand)
    return hard_cards(kind, r, q)


def hard_cards(kind, r, q):
    ranks = range(2,11)
    if kind == "Card arithmetic":
        a,b,c,d = r.sample(ranks,4)
        expressions = {f"({a} + {b}) × ({c} − {d})": (a+b)*(c-d),
                       f"{a} × {b} + {c} − {d}": a*b+c-d,
                       f"({a} + {c}) × {b} − {d}": (a+c)*b-d,
                       f"{a} × {c} − {b} + {d}": a*c-b+d}
        candidates = [k for k,v in expressions.items() if v>0 and list(expressions.values()).count(v)==1]
        if not candidates:
            return hard_cards(kind,r,q)
        answer = r.choice(candidates)
        return q(f"Which calculation uses the four cards to make {expressions[answer]}?",
                 answer, sorted([a,b,c,d]), visual=[a,b,c,d], options=list(expressions))
    if kind == "Card balancing":
        totals = {}
        for group in combinations(ranks,3):
            totals.setdefault(sum(group),[]).append(group)
        pairs = [(x,y) for groups in totals.values() for x,y in combinations(groups,2) if not set(x)&set(y)]
        x,y = r.choice(pairs)
        hand = r.sample(x+y,6)
        options = [group for group in combinations(hand,3) if sum(group)!=sum(x)]
        lines = [", ".join(map(str,g)) for g in [x]+r.sample(options,3)]
        return q("Which listed triple balances the sum of the remaining three cards?",
                 lines[0], sorted(hand), visual=hand, options=r.sample(lines,4))
    if kind == "Rummy-style grouping":
        suit = r.choice(SUITS)
        base = r.randint(2,6)
        hand = [f"{x}{suit}" for x in range(base,base+3)] + [f"10{s}" for s in SUITS if s!=suit]
        extra = f"{r.randint(2,8)}{r.choice([s for s in SUITS if s!=suit])}"
        return q("Discard one card to leave three equal ranks and a three-card run of one suit. Which card?",
                 extra, sorted(hand+[extra]), options=r.sample(hand+[extra],7))
    if kind == "Card arrangement":
        a,b,c = r.sample(ranks,3)
        hand = [f"{x}{s}" for x in (a,b,c) for s in ("♥","♠")]
        def valid(row):
            return all(x[-1]!=y[-1] and x[:-1]!=y[:-1] for x,y in zip(row,row[1:]))
        rows = list(permutations(hand))
        answer = r.choice([row for row in rows if valid(row)])
        options = [answer]+r.sample([row for row in rows if not valid(row)],3)
        return q("Which row has no neighbours of the same colour or rank?", " ".join(answer),
                 sorted(hand), options=[" ".join(row) for row in r.sample(options,4)])
    if kind == "Card distribution":
        names = r.sample(NAMES,4)
        values = sorted(r.sample(ranks,4))
        return q(f"{', '.join(names)} each get one of {values}. {names[1]} beats {names[0]}, "
                 f"{names[3]} beats {names[2]}, and {names[2]} beats {names[1]}. Higher wins. "
                 f"Who holds {values[2]}?", names[2], [values,names], options=r.sample(names,4))
    if kind == "Card flipping":
        n = r.randint(6,9)
        moves = r.sample(range(n-2),r.randint(2,4))
        state = ["↓" if sum(i<=x<i+3 for i in moves)%2 else "↑" for x in range(n)]
        # The leftmost card forces whether the first triple flips, then repeat to the right.
        return q("Each move flips three consecutive cards. How few moves make every arrow point up?",
                 len(moves), state, visual=state)
    if kind == "Card matrix (Sudoku)":
        suits = r.sample(SUITS,4)
        grid = [[suits[(i+j)%4] for j in range(4)] for i in r.sample(range(4),4)]
        blanks = r.sample(range(4),4)
        answer = "".join(row[j] for row,j in zip(grid,blanks))
        for row,j in zip(grid,blanks):
            row[j] = "?"
        options = {answer}
        while len(options)<4:
            i = r.randrange(4)
            options.add(answer[:i]+r.choice(SUITS)+answer[i+1:])
        return q("Each row and column needs each suit once. Fill the gaps from top to bottom.",
                 answer, grid, visual=grid, options=sorted(options))
    if kind == "Card counting (guarantees)":
        need = r.randint(3,9)
        removed = r.randint(6,11)
        return q(f"Remove {removed} hearts from a standard deck of 52. How many blind draws without "
                 f"replacement guarantee {need} cards of one suit?", 3*(need-1)+min(13-removed,need-1)+1,
                 [need,removed])
    if kind == "Card path":
        a,b,c = r.sample(ranks,3)
        x,y,z = r.sample(SUITS,3)
        grid = [[f"{a}{x}", f"{a}{y}", f"{c}{y}"],
                [f"{b}{x}", f"{b}{y}", f"{c}{z}"],
                [f"{a}{z}", f"{b}{z}", f"{c}{x}"]]
        if r.choice([True,False]):
            grid[2][0],grid[2][2] = grid[2][2],grid[2][0]
        paths = [[0]*3 for _ in grid]
        paths[0][0] = 1
        for i,row in enumerate(grid):
            for j,card in enumerate(row):
                for u,v in ((i-1,j),(i,j-1)):
                    if u>=0 and v>=0:
                        prev = grid[u][v]
                        if card[-1]==prev[-1] or card[:-1]==prev[:-1]:
                            paths[i][j] += paths[u][v]
        return q("Move right or down one card, matching rank or suit. How many paths run from "
                 "top left to bottom right?", paths[-1][-1], grid, visual=grid)
    if kind == "Card deduction":
        a,b,c,d = r.sample(ranks,4)
        return q(f"Four cards total {a+b+c+d}. Only {a} and {b} remain. The missing values differ "
                 f"by {abs(c-d)}. What is the larger missing value?", max(c,d), [sorted([a,b]),sorted([c,d])])
    if kind == "Last card standing":
        n,step = r.randint(7,12),r.randint(2,4)
        circle = list(range(1,n+1))
        pos = 0
        while len(circle)>1:
            pos = (pos+step-1)%len(circle)
            circle.pop(pos)
        return q(f"Cards 1 to {n} form a circle in order. Count from 1, remove card number {step} "
                 "in the count, then restart counting at the next survivor. Repeat. Which card remains?",
                 circle[0], [n,step])
    if kind == "Card magic trick":
        hand = r.sample(ranks,8)
        pile = hand[1::2][::-1]+hand[::2][::-1]
        pos = r.randint(3,7)
        return q("Deal left to right as shown onto two piles alternately, starting left. Each card "
                 f"goes on top. Put the right pile on the left. Which value is number {pos} from the top?",
                 pile[pos-1], [hand,pos], visual=hand)
    raise ValueError(f"Unknown card pattern: {kind}")
