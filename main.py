import os


def solve_case(width, given):
    full = (1 << width) - 1
    masks = [m for m in set(given) if m]
    if not masks:
        return 0 if width == 0 else -1
    union_all = 0
    for m in masks:
        union_all |= m
    if union_all != full:
        return -1
    if full in masks:
        return 1
    masks.sort(key=lambda m: -m.bit_count())
    keepers = []
    for m in masks:
        dominated = False
        for k in keepers:
            if m & ~k == 0:
                dominated = True
                break
        if not dominated:
            keepers.append(m)
    masks = keepers
    # Neighbourhood of each element: everything sharing a set with it.
    reach = [0] * width
    for m in masks:
        rest = m
        while rest:
            bit = rest & -rest
            reach[bit.bit_length() - 1] |= m
            rest ^= bit
    # Renumber so tightest neighbourhoods sit on the lowest bits;
    # the packing bound then walks packed elements only.
    ranking = sorted(range(width), key=lambda e: reach[e].bit_count())
    slot = [0] * width
    for idx, elem in enumerate(ranking):
        slot[elem] = idx

    def remap(m):
        out = 0
        rest = m
        while rest:
            bit = rest & -rest
            out |= 1 << slot[bit.bit_length() - 1]
            rest ^= bit
        return out

    masks = [remap(m) for m in masks]
    owners = [[] for _ in range(width)]
    reach = [0] * width
    for m in masks:
        rest = m
        while rest:
            bit = rest & -rest
            elem = bit.bit_length() - 1
            owners[elem].append(m)
            reach[elem] |= m
            rest ^= bit
    owner_total = [len(group) for group in owners]
    reach_by_bit = {1 << e: reach[e] for e in range(width)}
    widest = max(m.bit_count() for m in masks)

    def greedy(seed):
        left = full
        used = 0
        if seed:
            left &= ~seed
            used = 1
        while left:
            top_gain = -1
            top_mask = 0
            for m in masks:
                gain = (m & left).bit_count()
                if gain > top_gain:
                    top_gain = gain
                    top_mask = m
            left &= ~top_mask
            used += 1
        return used

    ceiling = greedy(0)
    for seed in masks[:12]:
        attempt = greedy(seed)
        if attempt < ceiling:
            ceiling = attempt

    def packing(left, cap):
        tally = 0
        while left:
            bit = left & -left
            tally += 1
            if tally > cap:
                return tally
            left &= ~reach_by_bit[bit]
        return tally

    floor = max(packing(full, ceiling), (width + widest - 1) // widest)
    failed_at = {}

    def search(left, budget, left_total):
        if not left:
            return True
        if budget == 0:
            return False
        known = failed_at.get(left)
        if known is not None and budget <= known:
            return False
        if (left_total + widest - 1) // widest > budget:
            failed_at[left] = budget
            return False
        if packing(left, budget) > budget:
            failed_at[left] = budget
            return False
        branch_group = None
        branch_total = 999
        scan = left
        while scan:
            bit = scan & -scan
            elem = bit.bit_length() - 1
            total = owner_total[elem]
            if total < branch_total:
                branch_total = total
                branch_group = owners[elem]
                if total <= 1:
                    break
            scan ^= bit
        # Distinct remainders only, widest first; subset remainders
        # are cheap to revisit, so no extra filtering pass.
        options = list({m & left for m in branch_group})
        options.sort(key=int.bit_count, reverse=True)
        for piece in options:
            if search(left & ~piece, budget - 1, left_total - piece.bit_count()):
                return True
        failed_at[left] = budget
        return False

    for budget in range(floor, ceiling):
        if search(full, budget, width):
            return budget
    return ceiling


def main():
    name = os.listdir('/input')[0]
    values = iter(list(map(int, open('/input/' + name, 'rb').read().split())))
    case_count = next(values, 0)
    lines = []
    for _ in range(case_count):
        width = next(values)
        set_count = next(values)
        masks = []
        for _ in range(set_count):
            member_count = next(values)
            mask = 0
            for _ in range(member_count):
                mask |= 1 << next(values)
            masks.append(mask)
        lines.append(str(solve_case(width, masks)).strip())
    os.makedirs('/output', exist_ok=True)
    with open('/output/' + name[:-2] + 'out', 'w') as handle:
        handle.write('\n'.join(lines) + ('\n' if lines else ''))


main()
