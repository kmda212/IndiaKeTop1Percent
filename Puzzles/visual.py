from everyday import NAMES, WORDS


COLOURS = "red blue green purple orange black brown pink".split()
ICONS = "★●▲◆♥■☀☂☘♫"


def sudoku(r, d, q):
    digits = r.sample("1234", 4)
    board = [digits[(i + offset) % 4] for offset in [0, 2, 1, 3] for i in range(4)]
    # Each removed digit is forced by a unit when the removals are reversed.
    cells = list(range(16))
    r.shuffle(cells)
    removed = {}
    for i in cells:
        row, col = divmod(i, 4)
        box = row//2*8 + col//2*2
        units = [range(row*4, row*4+4), range(col,16,4), [box,box+1,box+4,box+5]]
        if any(removed.keys().isdisjoint(unit) for unit in units):
            removed[i] = board[i]
            board[i] = "."
            if len(removed) == 3+3*d:
                break
    grid = ["".join(board[i:i+4]) for i in range(0,16,4)]
    return q("Complete this mini Sudoku. Each row, column and 2 by 2 box needs 1–4 once. "
             "Give the missing digits in reading order.", "".join(removed[i] for i in sorted(removed)),
             sorted(removed), visual=grid)


def cube(r, d, q, folding):
    top, front, right, bottom, back, left = r.sample(ICONS, 6)
    net = [f"  {top}", f"{left} {front} {right} {back}", f"  {bottom}"]
    faces = [top, front, right, bottom, back, left]
    rolls = r.choices(["right", "left", "away", "towards"], k=d+1)
    for direction in rolls:
        t, f, x, b, a, y = faces
        faces = {"right": [y,f,t,x,a,b], "left": [x,f,b,y,a,t],
                 "away": [f,b,x,a,t,y], "towards": [a,t,x,f,b,y]}[direction]
    if not folding:
        return q("A die starts with these faces: top, front, right, bottom, back, left. "
                 f"Roll one quarter turn each: {', '.join(rolls)} (front faces you). What ends on top?",
                 faces[0], [net, rolls], visual=[top,front,right,bottom,back,left])
    t, f, x, b, a, y = faces
    answer = t+f+x
    options = [answer, t+b+x, t+f+y, (t+f+a if d==0 else b+f+x)]
    r.shuffle(options)
    return q("Fold this net with prints outside. Which triple can you see together in order "
             "(top, front, right) after rotating the cube? Ignore print orientation.",
             answer, net, visual=net, options=options)


def memory(key, d, r, q):
    n = 4+2*d
    items = r.sample("bat book mug brush key pencil watch lamp pen cap bag spoon".split(), n)
    i, j = r.sample(range(n), 2)
    if key == "visual-memory":
        codes = r.sample(range(100,1000), n)
        return q("Which ticket number did you see?", codes[i], sorted(codes),
                 preview=codes, options=list(map(str, r.sample([codes[i]] + r.sample(
                     sorted(set(range(100,1000))-set(codes)), 3), 4))))
    if key == "missing-object":
        return q("What disappeared from the shelf?", items[i], [sorted(items),items[i]],
                 preview=items, visual=items[:i]+items[i+1:])
    if key == "position-memory":
        return q(f"Which locker held the {items[i]}? Count from 1 on the left.",
                 i+1, items, preview=items)
    if key == "colour-memory":
        colours = r.sample(COLOURS,n)
        scene = dict(zip(items, colours))
        return q(f"What colour was the {items[i]}?", colours[i], scene, preview=scene)
    if key == "sequence-memory":
        names = r.sample(NAMES,n)
        return q(f"Who arrived in position {i+1} at the bakery?", names[i], names, preview=names)
    if key == "object-tracking":
        start = i+1
        swaps = []
        for _ in range(2+2*d):
            x, y = sorted(r.sample(range(1,n+1),2))
            swaps.append([x,y])
            if i+1 in (x,y):
                i = x+y-(i+1)-1
        return q("Swap the cups at each pair of positions shown, in order. Where is the coin now?",
                 i+1, [start,swaps], preview=f"Coin under cup {start} of {n}, numbered from 1.",
                 visual=swaps)
    if key == "selective-attention":
        events = r.choices(["red pass","blue pass","blue shot","red shot"], k=2*n)
        return q("How many red passes did you see?", events.count("red pass"), events, preview=events)
    if key == "change-detection":
        after = items.copy()
        after[i], after[j] = after[j], after[i]
        return q("Which two objects swapped places? Name them in alphabetical order.",
                 ", ".join(sorted([items[i],items[j]])), items, preview=items, visual=after)


def visual(key, d, r, q):
    n = 4+d
    if key == "mini-sudoku":
        return sudoku(r,d,q)
    if key == "word-search":
        words = r.sample([w for w in WORDS if len(w)==n], 2+d)
        grid = ["".join(r.choices("QXZ",k=n)) for _ in range(n+2)]
        for row, word in zip(r.sample(range(n+2),len(words)),words):
            grid[row] = word[::-1] if d and r.randrange(2) else word
        choices = words + r.sample([w for w in WORDS if len(w)==n and w not in words and w[::-1] not in words],3)
        r.shuffle(choices)
        return q(f"Find {len(words)} words from {choices}. Read whole rows in either direction. "
                 "List them alphabetically.", ", ".join(sorted(words)), sorted(words), visual=grid)
    if key == "dice":
        rolls = r.choices(range(1,7), k=d+2 if d or r.random()<0.85 else 3)
        rule = ["Add the top faces.", "Add the bottom faces. Opposite faces add to 7.",
                "Add the top faces, then subtract the smallest face shown once."][d]
        result = [sum(rolls), 7*len(rolls)-sum(rolls), sum(rolls)-min(rolls)][d]
        return q(f"How many spaces does Kabir move? {rule}", result, sorted(rolls),
                 visual=" ".join(chr(0x267f+x) for x in rolls))
    if key in ("six-sided-picture-dice", "cube-folding-and-unfolding"):
        return cube(r,d,q,key.startswith("cube"))
    if key == "spot-the-difference":
        prices = r.sample(range(15,90), n+2)
        after = prices.copy()
        changes = sorted(r.sample(range(len(prices)), d+1))
        for i in changes:
            after[i] += r.randint(1,5)
        return q("Compare the two price lists. Which positions changed? Count from 1 in order.",
                 [i+1 for i in changes], [prices,after], visual=[prices,after])
    if key == "odd-one-out":
        socks = r.sample(ICONS, n)
        pile = socks + socks[1:]
        r.shuffle(pile)
        return q("Each sock has one print. Which print has no partner?", socks[0], sorted(pile),
                 visual=" ".join(pile))
    if key == "colour-and-word-matching":
        labels = r.sample(COLOURS, n)
        ink = labels[:1]+labels[2:]+labels[1:2]
        poster = list(zip(labels, ink))
        r.shuffle(poster)
        return q("Which word is printed in its own colour? Each pair shows word then ink.",
                 labels[0], sorted(poster), visual=poster)
    if key == "mirror-images":
        symbols = "".join(r.choices("AHIMOTUVWXY", k=n+1))
        return q("A shop sign uses symmetric block letters. What will a mirror show from left to right?",
                 symbols[::-1], symbols, visual=symbols)
    if key == "shadow-matching":
        heights = r.choices(range(1,n+1), k=n)
        silhouettes = {"".join(map(str, heights))}
        while len(silhouettes)<4:
            other = heights.copy()
            other[r.randrange(n)] = r.randint(1,n)
            silhouettes.add("".join(map(str,other)))
        scene = ["".join("█" if h>=i else "." for h in heights) for i in range(n,0,-1)]
        return q("Light shines straight through this block tower onto a screen behind it. "
                 "Which digits give the shadow heights from left to right?",
                 "".join(map(str,heights)), heights, visual=scene, options=sorted(silhouettes))
    if key == "hidden-objects":
        size = n+1+2*d
        cells = r.choices("◉◎◌○", k=size**2)
        i = r.randrange(len(cells))
        cells[i] = "⊙"
        board = [" ".join(cells[j:j+size]) for j in range(0,len(cells),size)]
        return q("Find ⊙ on the fabric. Give row, column from 1 at the top left.",
                 f"{i//size+1}, {i%size+1}", [size,i], visual=board)
    if key == "missing-piece":
        edge = "".join(r.choices("▲▼",k=n+1))
        return q("A broken tile edge is shown left to right. Match each tip with its opposite "
                 "(▲ with ▼ and vice versa). Give the missing edge left to right.",
                 edge.translate(str.maketrans("▲▼","▼▲")), edge, visual=edge)
    if key == "rotated-objects":
        grid = ["".join(r.choices("●·",k=n)) for _ in range(n)]
        result = grid
        for _ in range(d+1):
            result = ["".join(row) for row in zip(*result[::-1])]
        return q(f"Turn the badge {90*(d+1)} degrees clockwise. Give its new top row.",
                 result[0], grid, visual=grid)
    if key == "overlapping-objects":
        cards = r.sample(COLOURS,n+1)
        clues = [f"{x} covers part of {y}" for x,y in zip(cards,cards[1:])]
        r.shuffle(clues)
        return q("These cards lie flat. " + ". ".join(clues) + ". Which card is on top?",
                 cards[0], cards)
    if key == "impossible-pictures":
        heights = r.sample(range(1,12),n)
        shadows = [h*2 for h in heights]
        i = r.randrange(n)
        shadows[i] += 3-d
        scene = list(zip(heights, shadows))
        return q("On level ground in the same sunlight, all vertical poles should have the same "
                 "shadow-to-height ratio. Which pole height has an impossible shadow? Pairs: height, shadow.",
                 heights[i], sorted(scene), visual=scene)
    if key == "pattern-completion":
        motif = r.sample(ICONS, n-1)
        steps = r.randint(1,n-2)
        return q(f"The bracelet repeats every {n-1} beads. Which bead comes next?",
                 motif[steps], motif, visual=" ".join(motif*2+motif[:steps]))
    return memory(key,d,r,q)
