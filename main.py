import os
import sys
sys.setrecursionlimit(10000)


def solve_one(U, masks):
    full = (1 << U) - 1
    masks = [m for m in set(masks) if m]
    if not masks:
        return 0 if U == 0 else -1
    union = 0
    for m in masks:
        union |= m
    if union != full:
        return -1
    if full in masks:
        return 1
    # drop dominated subsets (subset of another)
    masks.sort(key=lambda m: -m.bit_count())
    keep = []
    for m in masks:
        if not any(m & ~k == 0 for k in keep):
            keep.append(m)
    masks = keep
    # subsets covering each element, and union of subsets covering each element
    cover = [[] for _ in range(U)]
    cover_union = [0] * U
    for m in masks:
        mm = m
        while mm:
            lsb = mm & -mm
            e = lsb.bit_length() - 1
            cover[e].append(m)
            cover_union[e] |= m
            mm ^= lsb
    # greedy upper bound
    uncovered = full
    ub = 0
    while uncovered:
        m = max(masks, key=lambda x: (x & uncovered).bit_count())
        uncovered &= ~m
        ub += 1
    # packing lower bound: elements no single subset covers two of
    porder = sorted(range(U), key=lambda e: cover_union[e].bit_count())

    def packing_lb(uncovered):
        cnt = 0
        rest = uncovered
        for e in porder:
            if rest >> e & 1:
                cnt += 1
                rest &= ~cover_union[e]
                if not rest:
                    break
        return cnt

    maxsz = max(m.bit_count() for m in masks)
    lb = max(packing_lb(full), (U + maxsz - 1) // maxsz)
    # iterative deepening: can K subsets cover everything?
    for K in range(lb, ub):
        fail = set()

        def can(uncovered, k):
            if not uncovered:
                return True
            if k == 0:
                return False
            if (uncovered.bit_count() + maxsz - 1) // maxsz > k:
                return False
            if packing_lb(uncovered) > k:
                return False
            key = (uncovered, k)
            if key in fail:
                return False
            # branch on uncovered element with fewest covering subsets
            rest = uncovered
            best_c = None
            while rest:
                lsb = rest & -rest
                e = lsb.bit_length() - 1
                c = cover[e]
                if best_c is None or len(c) < len(best_c):
                    best_c = c
                    if len(c) <= 2:
                        break
                rest ^= lsb
            cands = []
            for m in best_c:
                r = m & uncovered
                if any(r & ~c == 0 for c in cands):
                    continue
                cands = [c for c in cands if c & ~r != 0]
                cands.append(r)
            cands.sort(key=lambda m: -m.bit_count())
            for r in cands:
                if can(uncovered & ~r, k - 1):
                    return True
            fail.add(key)
            return False

        if can(full, K):
            return K
    return ub


def main():
    name = os.listdir('/input')[0]
    data = list(map(int, open('/input/' + name, 'rb').read().split()))
    it = iter(data)
    t = next(it, 0)
    out = []
    for _ in range(t):
        U = next(it)
        M = next(it)
        masks = []
        for _ in range(M):
            k = next(it)
            mask = 0
            for _ in range(k):
                mask |= 1 << next(it)
            masks.append(mask)
        out.append(str(solve_one(U, masks)))
    os.makedirs('/output', exist_ok=True)
    with open('/output/' + name[:-2] + 'out', 'w') as f:
        f.write('\n'.join(out) + ('\n' if out else ''))


main()
