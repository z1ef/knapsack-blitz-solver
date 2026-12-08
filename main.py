#!/usr/bin/env python3
"""0/1 knapsack solver: exact optimum, adaptive algorithm, stdlib only.

Reads a batch of cases from stdin: first line T, then per case a line
"N W" followed by N lines "weight value". Prints one line per case: the
maximum total value achievable within capacity W. Every answer is the
exact optimal integer value.

Speed is the score, correctness is the gate, so each case picks the
cheapest exact method for its shape:

  * zero-weight / non-positive / overweight items are filtered first
    (zero-weight positives are always taken, the rest never help);
  * if everything fits, the answer is the plain sum;
  * small N (<= 34) with a large capacity -> meet-in-the-middle;
  * otherwise dense DP by weight or by value, whichever table is
    smaller, using a single list-comprehension pass per item;
  * when both tables would be huge, a sparse Pareto-frontier DP,
    which stays small on ordinary data and falls back to dense DP
    if the frontier ever explodes.

Single-threaded, no network, no imports beyond the standard library.
Runs on Python 3.12 and 3.13.
"""

import bisect
import gc
import sys

# A dense table is used only while its size stays in this range; above it
# the table would cost too much memory / time and the sparse DP takes over.
_MAX_DENSE = 1_000_000
# Above this many frontier states the sparse DP is abandoned for dense DP.
_MAX_FRONTIER = 100_000


def _pareto(pairs):
    """Pareto-optimal (weight, value) pairs, weight ascending, values
    strictly increasing. For equal weights only the best value survives."""
    pairs = sorted(pairs)
    out = []
    best = -1
    for w, v in pairs:
        if v > best:
            out.append((w, v))
            best = v
    return out


def _subsets(items, cap):
    """All subset (weight, value) pairs of `items` within capacity."""
    subs = [(0, 0)]
    for w, v in items:
        subs += [(sw + w, sv + v) for sw, sv in subs if sw + w <= cap]
    return subs


def _mitm(items, cap):
    """Meet-in-the-middle: exact, cost ~2**(n/2)."""
    half = len(items) // 2
    left = _pareto(_subsets(items[:half], cap))
    right = _pareto(_subsets(items[half:], cap))
    rw = [w for w, _ in right]
    best = 0
    for w, v in left:
        i = bisect.bisect_right(rw, cap - w) - 1
        if i >= 0:
            tot = v + right[i][1]
            if tot > best:
                best = tot
    return best


def _dp_weight(items, cap):
    """Dense DP by weight. dp[c] = best value with capacity exactly c.

    The comprehension reads only the old table: the slice dp[w:] is
    copied when zip() is built, and the assignment happens after the
    comprehension finishes, so dp[i] below is always pre-item.
    """
    dp = [0] * (cap + 1)
    for w, v in items:
        dp[w:] = [x if x >= (nv := y + v) else nv
                  for x, y in zip(dp[w:], dp)]
    return dp[cap]


def _dp_value(items, total_value, cap):
    """Dense DP by value. dp[v] = least weight achieving value v."""
    inf = cap + 1
    dp = [inf] * (total_value + 1)
    dp[0] = 0
    for w, v in items:
        dp[v:] = [x if x <= (nw := y + w) else nw
                  for x, y in zip(dp[v:], dp)]
    for value in range(total_value, -1, -1):
        if dp[value] <= cap:
            return value
    return 0


def _sparse(items, cap):
    """Sparse Pareto-frontier DP. Exact; fast while the frontier stays
    small. Falls back to dense DP if the frontier explodes."""
    states = [(0, 0)]
    checked_switch = False
    for w, v in items:
        new = [(sw + w, sv + v) for sw, sv in states if sw + w <= cap]
        if not new:
            continue
        states = _pareto(states + new)
        if len(states) > _MAX_FRONTIER and not checked_switch:
            # Adversarial shape: a dense table is cheaper than a
            # runaway frontier, when one fits. Otherwise keep going
            # sparse (still exact); only check the switch once.
            checked_switch = True
            total_value = sum(vv for _, vv in items)
            if cap <= _MAX_DENSE and len(items) * cap <= 120_000_000 and cap <= total_value:
                return _dp_weight(items, cap)
            if total_value <= _MAX_DENSE and len(items) * total_value <= 120_000_000:
                return _dp_value(items, total_value, cap)
    return states[-1][1]


def _solve_case(items, cap):
    """items: list of (weight, value); cap: capacity. Exact optimum."""
    base = 0
    kept = []
    total_w = 0
    total_v = 0
    for w, v in items:
        if w <= 0:
            if v > 0:
                base += v
        elif v <= 0 or w > cap:
            continue
        else:
            kept.append((w, v))
            total_w += w
            total_v += v
    if not kept:
        return base
    if total_w <= cap:
        return base + total_v

    # NOTE: no item-level "dominance" pruning here. It is unsound for 0/1
    # knapsack: an item dominated by another can still belong to the
    # optimum together with its dominator (e.g. cap 38, items (15,26)
    # and (19,24): the second is dominated, yet the optimum takes both).
    # Pareto pruning is sound only over *states* (subsets), which the
    # sparse and meet-in-the-middle paths already do.
    n = len(kept)
    if n == 1:
        return base + kept[0][1]
    total_w = 0
    total_v = 0
    for w, v in kept:
        total_w += w
        total_v += v
    if total_w <= cap:
        return base + total_v

    cost_w = n * cap
    cost_v = n * total_v
    # Meet-in-the-middle wins when the tables would be big and the
    # subset count is small; dense DP wins when a table is cheap.
    if n <= 34 and min(cost_w, cost_v) > 200_000:
        return base + _mitm(kept, cap)
    if cost_w <= cost_v:
        if cap <= _MAX_DENSE and cost_w <= 120_000_000:
            return base + _dp_weight(kept, cap)
        return base + _sparse(kept, cap)
    if total_v <= _MAX_DENSE and cost_v <= 120_000_000:
        return base + _dp_value(kept, total_v, cap)
    return base + _sparse(kept, cap)


def solve():
    gc.disable()
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    nums = list(map(int, data))
    total = len(nums)
    t = nums[0]
    idx = 1
    out = []
    for _ in range(t):
        if idx + 1 >= total:
            break
        n = nums[idx]
        cap = nums[idx + 1]
        idx += 2
        items = []
        for _ in range(n):
            if idx + 1 >= total:
                break
            items.append((nums[idx], nums[idx + 1]))
            idx += 2
        out.append(str(_solve_case(items, cap)))
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")


if __name__ == "__main__":
    solve()
