import os


def minimum_cover(universe_size, subset_masks):
    goal = (1 << universe_size) - 1
    pool = [mask for mask in set(subset_masks) if mask]
    if not pool:
        return 0 if universe_size == 0 else -1
    covered = 0
    for mask in pool:
        covered |= mask
    if covered != goal:
        return -1
    if goal in pool:
        return 1
    pool.sort(key=lambda mask: -mask.bit_count())
    maximal = []
    for mask in pool:
        for kept in maximal:
            if mask & ~kept == 0:
                break
        else:
            maximal.append(mask)
    pool = maximal
    owners_first = [[] for _ in range(universe_size)]
    hood_first = [0] * universe_size
    for mask in pool:
        bits = mask
        while bits:
            low = bits & -bits
            element = low.bit_length() - 1
            owners_first[element].append(mask)
            hood_first[element] |= mask
            bits ^= low
    # Renumber elements so the packing order (smallest neighbourhood
    # first) becomes plain low-to-high bit order; the packing bound
    # then only iterates once per packed element.
    order = sorted(range(universe_size), key=lambda e: hood_first[e].bit_count())
    position = [0] * universe_size
    for index, element in enumerate(order):
        position[element] = index

    def renumber(mask):
        out = 0
        bits = mask
        while bits:
            low = bits & -bits
            out |= 1 << position[low.bit_length() - 1]
            bits ^= low
        return out

    pool = [renumber(mask) for mask in pool]
    owners = [[] for _ in range(universe_size)]
    hood = [0] * universe_size
    for mask in pool:
        bits = mask
        while bits:
            low = bits & -bits
            element = low.bit_length() - 1
            owners[element].append(mask)
            hood[element] |= mask
            bits ^= low
    owner_count = [len(group) for group in owners]
    hood_by_bit = {1 << e: hood[e] for e in range(universe_size)}
    widest = max(mask.bit_count() for mask in pool)

    def greedy_total(first_pick):
        remaining = goal
        chosen = 0
        if first_pick:
            remaining &= ~first_pick
            chosen = 1
        while remaining:
            best_gain = -1
            best_mask = 0
            for mask in pool:
                gain = (mask & remaining).bit_count()
                if gain > best_gain:
                    best_gain = gain
                    best_mask = mask
            remaining &= ~best_mask
            chosen += 1
        return chosen

    upper = greedy_total(0)
    for seed_mask in pool[:12]:
        trial = greedy_total(seed_mask)
        if trial < upper:
            upper = trial

    def packing_bound(remaining, limit):
        tally = 0
        rest = remaining
        while rest:
            low = rest & -rest
            tally += 1
            if tally > limit:
                return tally
            rest &= ~hood_by_bit[low]
        return tally

    lower = max(
        packing_bound(goal, upper),
        (universe_size + widest - 1) // widest,
    )
    dead_ends = {}

    def feasible(remaining, budget, count):
        if not remaining:
            return True
        if budget == 0:
            return False
        failed = dead_ends.get(remaining)
        if failed is not None and budget <= failed:
            return False
        if (count + widest - 1) // widest > budget:
            dead_ends[remaining] = budget
            return False
        tally = 0
        rest = remaining
        while rest:
            low = rest & -rest
            tally += 1
            if tally > budget:
                dead_ends[remaining] = budget
                return False
            rest &= ~hood_by_bit[low]
        scarcest = None
        scarcest_n = 999
        scan = remaining
        while scan:
            low = scan & -scan
            element = low.bit_length() - 1
            options_n = owner_count[element]
            if options_n < scarcest_n:
                scarcest_n = options_n
                scarcest = owners[element]
                if options_n <= 1:
                    break
            scan ^= low
        if scarcest_n == 1:
            piece = scarcest[0] & remaining
            if feasible(remaining & ~piece, budget - 1, count - piece.bit_count()):
                return True
            dead_ends[remaining] = budget
            return False
        pieces = sorted(
            (mask & remaining for mask in scarcest),
            key=int.bit_count,
            reverse=True,
        )
        reduced = []
        for piece in pieces:
            for other in reduced:
                if piece & ~other == 0:
                    break
            else:
                reduced.append(piece)
        for piece in reduced:
            if feasible(remaining & ~piece, budget - 1, count - piece.bit_count()):
                return True
        dead_ends[remaining] = budget
        return False

    for budget in range(lower, upper):
        if feasible(goal, budget, universe_size):
            return budget
    return upper


def entrypoint():
    filename = os.listdir('/input')[0]
    numbers = list(map(int, open('/input/' + filename, 'rb').read().split()))
    cursor = iter(numbers)
    case_total = next(cursor, 0)
    answers = []
    for _ in range(case_total):
        universe_size = next(cursor)
        subset_total = next(cursor)
        subset_masks = []
        for _ in range(subset_total):
            member_total = next(cursor)
            mask = 0
            for _ in range(member_total):
                mask |= 1 << next(cursor)
            subset_masks.append(mask)
        answers.append(str(minimum_cover(universe_size, subset_masks)).strip())
    os.makedirs('/output', exist_ok=True)
    with open('/output/' + filename[:-2] + 'out', 'w') as handle:
        handle.write('\n'.join(answers) + ('\n' if answers else ''))


entrypoint()
