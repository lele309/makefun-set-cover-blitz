import os
import sys

sys.setrecursionlimit(10000)


def minimum_cover(universe_size, subset_masks):
    goal = (1 << universe_size) - 1
    pool = [mask for mask in set(subset_masks) if mask]
    if not pool:
        return 0 if universe_size == 0 else -1
    covered_by_all = 0
    for mask in pool:
        covered_by_all |= mask
    if covered_by_all != goal:
        return -1
    if goal in pool:
        return 1
    pool.sort(key=lambda mask: -mask.bit_count())
    maximal = []
    for mask in pool:
        if not any(mask & ~kept == 0 for kept in maximal):
            maximal.append(mask)
    pool = maximal
    owners = [[] for _ in range(universe_size)]
    neighbourhood = [0] * universe_size
    for mask in pool:
        bits = mask
        while bits:
            low = bits & -bits
            element = low.bit_length() - 1
            owners[element].append(mask)
            neighbourhood[element] |= mask
            bits ^= low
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
    packing_order = sorted(
        range(universe_size), key=lambda element: neighbourhood[element].bit_count()
    )

    def packing_bound(remaining, limit):
        tally = 0
        rest = remaining
        for element in packing_order:
            if rest >> element & 1:
                tally += 1
                if tally > limit:
                    return tally
                rest &= ~neighbourhood[element]
                if not rest:
                    break
        return tally

    subset_load = {mask: 0.0 for mask in pool}
    element_weight = [0.0] * universe_size
    for element in packing_order:
        slack = min(1.0 - subset_load[mask] for mask in owners[element])
        if slack > 0:
            element_weight[element] = slack
            for mask in owners[element]:
                subset_load[mask] += slack

    def weight_bound(remaining, limit):
        total = 0.0
        scan = remaining
        while scan:
            low = scan & -scan
            total += element_weight[low.bit_length() - 1]
            if total > limit + 1e-9:
                return total
            scan ^= low
        return total

    lower = max(
        packing_bound(goal, upper),
        (universe_size + widest - 1) // widest,
        int(weight_bound(goal, upper) + 1 - 1e-9),
    )
    dead_ends = set()

    def feasible(remaining, budget):
        if not remaining:
            return True
        if budget == 0:
            return False
        memo_key = (remaining, budget)
        if memo_key in dead_ends:
            return False
        if (remaining.bit_count() + widest - 1) // widest > budget:
            return False
        tally = 0
        rest = remaining
        for element in packing_order:
            if rest >> element & 1:
                tally += 1
                if tally > budget:
                    return False
                rest &= ~neighbourhood[element]
                if not rest:
                    break
        scarcest = None
        scan = remaining
        while scan:
            low = scan & -scan
            element = low.bit_length() - 1
            options = owners[element]
            if scarcest is None or len(options) < len(scarcest):
                scarcest = options
                if len(options) <= 2:
                    break
            scan ^= low
        if len(scarcest) == 1:
            if feasible(remaining & ~scarcest[0], budget - 1):
                return True
            dead_ends.add(memo_key)
            return False
        pieces = sorted(
            (mask & remaining for mask in scarcest),
            key=lambda piece: -piece.bit_count(),
        )
        reduced = []
        for piece in pieces:
            if not any(piece & ~other == 0 for other in reduced):
                reduced.append(piece)
        for piece in reduced:
            if feasible(remaining & ~piece, budget - 1):
                return True
        dead_ends.add(memo_key)
        return False

    for budget in range(lower, upper):
        if feasible(goal, budget):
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
        answers.append(str(minimum_cover(universe_size, subset_masks)))
    os.makedirs('/output', exist_ok=True)
    with open('/output/' + filename[:-2] + 'out', 'w') as handle:
        handle.write('\n'.join(answers) + ('\n' if answers else ''))


entrypoint()
