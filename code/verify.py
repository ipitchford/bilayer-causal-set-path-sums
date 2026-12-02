#!/usr/bin/env python3
"""Exact finite checks for the bilayer causal-set path sums.

Usage:
    python3 verify.py [--max-n 24] [--brute-n 7] [--positivity-n 40]
                      [--csv ../results/checks.csv]

Standard library only, exact integer and rational arithmetic throughout.
Every check raises CheckFailed on failure, so the script remains a valid
check under ``python -O`` (no ``assert`` statements are used).

Checks performed
1. For n <= brute-n: an independent brute-force enumeration of all upward
   edge subsets on n naturally ordered labels with no three-chain. It
   identifies order-isomorphic relations, records automorphism multiplicities,
   and compares the complete edge-count polynomials of the unit-weight sum
   U_n, the arbitrarily labelled sum L_n and the naturally labelled sum N_n
   and their isolate-free versions with the closed formulas of the paper
   (Lemma 8 and its second difference for U; binomial inversion of the
   labelled formulas for L and N), at every integer point 0..floor(n^2/4)
   and at q = -1.
2. For n <= max-n: the signed sums F_n(-1), U_n(-1), L_n(-1), N_n(-1) from the
   cycle-index formula, and the closed values L_n(-1) = (-1)^(n+1),
   N_n(-1) = 0 (n >= 2), L_n^o(-1) = (-1)^n (2 - 2^n), N_n^o(-1) = (-1)^n (1 - n).
3. For n <= positivity-n: f_n = F_n(-1) and U_n(-1) = f_n - f_{n-1} by a
   pruned evaluation that keeps only permutation pairs with an all-even side
   (all other terms vanish at q = -1); cross-checked against check 2 where
   both run. Reports the range of n with U_n(-1) > 0.
4. The named-colour counts F_{m,b}(-1) for m <= 3, b <= 4, compared with
   Quinn's table of bipartite self-complementary graphs as reproduced in
   Farrugia's survey, Table 7.6. The only difference is (m,b) = (2,2), where
   Quinn's count allows the two colour classes to be interchanged.
"""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, permutations, product
from math import comb, factorial, gcd, prod


class CheckFailed(Exception):
    pass


def check(condition, message):
    if not condition:
        raise CheckFailed(message)


def lcm(a, b):
    return a * b // gcd(a, b)


def partitions(total, maximum=None):
    if maximum is None:
        maximum = total
    if total == 0:
        yield ()
        return
    for first in range(min(total, maximum), 0, -1):
        for rest in partitions(total - first, first):
            yield (first,) + rest


@lru_cache(None)
def cycle_types(n):
    """(cycle lengths, number of permutations of S_n with that cycle type)."""
    entries = []
    for cycles in partitions(n):
        z = prod(j**k * factorial(k) for j, k in Counter(cycles).items())
        entries.append((cycles, factorial(n) // z))
    return tuple(entries)


def named_split(m, b, q):
    """F_{m,b}(q) by the weighted Burnside (cycle-index) formula, exactly."""
    numerator = 0
    for left, mult_left in cycle_types(m):
        for right, mult_right in cycle_types(b):
            score = 1
            for r, s in product(left, right):
                score *= (1 + q**lcm(r, s))**gcd(r, s)
                if score == 0:
                    break
            numerator += mult_left * mult_right * score
    quotient, remainder = divmod(numerator, factorial(m) * factorial(b))
    check(remainder == 0, f"Burnside average not integral at m={m}, b={b}, q={q}")
    return quotient


def named_evaluation(n, q):
    """F_n(q) = sum over m + b = n of F_{m,b}(q); F_{-1} = 0."""
    if n < 0:
        return 0
    return sum(named_split(m, n - m, q) for m in range(n + 1))


@lru_cache(None)
def even_cycle_types(n):
    return tuple((c, w) for c, w in cycle_types(n) if all(r % 2 == 0 for r in c))


def named_minus_one_pruned(n):
    """f_n = F_n(-1), summing only pairs with at least one all-even side."""
    total = 0
    for m in range(n + 1):
        b = n - m
        numerator = 0
        for left, wl in cycle_types(m):
            left_even = all(r % 2 == 0 for r in left)
            for right, wr in (cycle_types(b) if left_even else even_cycle_types(b)):
                orbits = sum(gcd(r, s) for r in left for s in right)
                numerator += wl * wr * 2**orbits
        quotient, remainder = divmod(numerator, factorial(m) * factorial(b))
        check(remainder == 0, f"pruned average not integral at m={m}, b={b}")
        total += quotient
    return total


def brute_polynomials(n):
    """Enumerate upward-edge subsets of [n]; reject three-chains.

    Two relations are order-isomorphic iff some vertex permutation maps one
    onto the other. Such a permutation preserves (out-degree, in-degree), so
    it suffices to search permutations within degree classes; the complete
    encoded relation is then compared, so the test is exact.
    """
    edges = list(combinations(range(n), 2))
    canonical_orders = {}
    core_orders = {}
    core_natural, core_labelled = Counter(), Counter()
    natural, labelled = Counter(), Counter()
    for mask in range(1 << len(edges)):
        selected = [e for k, e in enumerate(edges) if mask & (1 << k)]
        out, inward = [0] * n, [0] * n
        for u, v in selected:
            out[u] += 1
            inward[v] += 1
        if any(i and j for i, j in zip(out, inward)):
            continue  # some vertex is both above and below another: three-chain
        natural[len(selected)] += 1
        core = all(i or j for i, j in zip(out, inward))
        if core:
            core_natural[len(selected)] += 1
        blocks = defaultdict(list)
        for v in range(n):
            blocks[(out[v], inward[v])].append(v)
        signature = tuple(sorted((d, len(vs)) for d, vs in blocks.items()))
        best, automorphisms = None, 0
        for permuted in product(*(permutations(blocks[d]) for d in sorted(blocks))):
            order = sum(permuted, ())
            new_index = {v: i for i, v in enumerate(order)}
            encoded = tuple(sorted((new_index[u], new_index[v]) for u, v in selected))
            if best is None or encoded < best:
                best, automorphisms = encoded, 1
            elif encoded == best:
                automorphisms += 1
        key = (signature, best)
        if key not in canonical_orders:
            canonical_orders[key] = len(selected)
            labelled[len(selected)] += factorial(n) // automorphisms
            if core:
                core_orders[key] = len(selected)
                core_labelled[len(selected)] += factorial(n) // automorphisms
    return (Counter(canonical_orders.values()), labelled, natural,
            Counter(core_orders.values()), core_labelled, core_natural)


def labelled_sum(n, q):
    return sum(comb(n, m) * ((1 + q)**m - 1)**(n - m) for m in range(n + 1))


def natural_sum(n, q):
    """Process labels 1..n in order; state = number of minima so far."""
    values = {0: 1}
    for _ in range(n):
        following = defaultdict(int)
        for minima, weight in values.items():
            following[minima + 1] += weight                      # new minimum
            following[minima] += weight * ((1 + q)**minima - 1)  # nonminimal
        values = following
    return sum(values.values())


def poly_at(counts, q):
    return sum(number * q**e for e, number in counts.items())


# Farrugia, Self-complementary graphs and generalisations (1999), Table 7.6
# (Quinn's counts g_{n1,n2}; rows n1 = 1..3, columns n2 = 1..4).
QUINN_TABLE = {(1, 1): 0, (1, 2): 1, (1, 3): 0, (1, 4): 1,
               (2, 1): 1, (2, 2): 2, (2, 3): 3, (2, 4): 6,
               (3, 1): 0, (3, 2): 3, (3, 3): 0, (3, 4): 7}


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--max-n', type=int, default=24)
    parser.add_argument('--brute-n', type=int, default=7)
    parser.add_argument('--positivity-n', type=int, default=40)
    parser.add_argument('--csv', default='checks.csv')
    args = parser.parse_args()
    check(0 <= args.brute_n <= args.max_n and args.max_n <= args.positivity_n,
          "need 0 <= brute-n <= max-n <= positivity-n")

    # Checks 1 and 2.
    previous = {}
    rows = []
    for n in range(args.max_n + 1):
        brute = n <= args.brute_n
        points = sorted(set(range(n * n // 4 + 1) if brute else ()) | {-1})
        data = brute_polynomials(n) if brute else None
        for q in points:
            named = named_evaluation(n, q)
            prior = previous.get(q)
            if prior is None:
                prior = named_evaluation(n - 1, q)
            previous[q] = named
            uniform = named - prior
            if brute:
                unl, lab, nat, core_u, core_l, core_n = data
                check(poly_at(unl, q) == uniform, f"U_{n}({q}) mismatch")
                check(poly_at(lab, q) == labelled_sum(n, q), f"L_{n}({q}) mismatch")
                check(poly_at(nat, q) == natural_sum(n, q), f"N_{n}({q}) mismatch")
                prior2 = named_evaluation(n - 2, q)
                check(poly_at(core_u, q) == named - 2 * prior + prior2,
                      f"isolate-free U_{n}({q}) mismatch")
                # Binomial inversion for the isolate-free labelled sums.
                inv_l = sum((-1)**(n - k) * comb(n, k) * labelled_sum(k, q) for k in range(n + 1))
                inv_n = sum((-1)**(n - k) * comb(n, k) * natural_sum(k, q) for k in range(n + 1))
                check(poly_at(core_l, q) == inv_l, f"isolate-free L_{n}({q}) mismatch")
                check(poly_at(core_n, q) == inv_n, f"isolate-free N_{n}({q}) mismatch")
                if q == -1:
                    check(poly_at(core_l, -1) == (-1)**n * (2 - 2**n),
                          f"isolate-free L_{n}(-1) mismatch")
                    check(poly_at(core_n, -1) == (-1)**n * (1 - n),
                          f"isolate-free N_{n}(-1) mismatch")
            if q == -1:
                arbitrary = labelled_sum(n, -1)
                birth = natural_sum(n, -1)
                check(arbitrary == ((-1)**(n + 1) if n else 1), f"L_{n}(-1) closed form")
                check(birth == int(n <= 1), f"N_{n}(-1) closed form")
                rows.append([n, named, uniform, arbitrary, birth])
    with open(args.csv, 'w', newline='', encoding='utf8') as handle:
        out = csv.writer(handle)
        out.writerow(['n', 'named_minus_one', 'unlabelled_minus_one',
                      'labelled_minus_one', 'natural_minus_one'])
        out.writerows(rows)
    print(f"Check 1: complete edge-count polynomials of U_n, L_n, N_n and their "
          f"isolate-free versions agree with brute-force enumeration for n <= {args.brute_n}.")
    print(f"Check 2: signed sums at q = -1 computed for n <= {args.max_n}; "
          f"L_n(-1) = (-1)^(n+1) and N_n(-1) = 0 (n >= 2) confirmed.")

    # Check 3.
    f = [named_minus_one_pruned(n) for n in range(args.positivity_n + 1)]
    for n, named, *_ in rows:
        check(f[n] == named, f"pruned f_{n} disagrees with full evaluation")
    u = [f[0]] + [f[n] - f[n - 1] for n in range(1, len(f))]
    zero = [n for n, v in enumerate(u) if v == 0]
    negative = [n for n, v in enumerate(u) if v < 0]
    check(not negative, f"U_n(-1) negative at {negative}")
    check(zero == [2], f"U_n(-1) vanishes at {zero}")
    ratios = [Fraction(f[n - 1], f[n]) for n in range(2, len(f))]
    check(all(r < 1 for r in ratios[1:]), "f_(n-1)/f_n >= 1 for some n >= 3")
    print(f"Check 3: U_n(-1) > 0 for every n <= {args.positivity_n} except n = 2, "
          f"where U_2(-1) = 0.")
    print(f"         f_{args.positivity_n} = {f[-1]}")
    print(f"         U_{args.positivity_n}(-1) = {u[-1]}")
    print(f"         f_{args.positivity_n - 1}/f_{args.positivity_n} = "
          f"{float(ratios[-1]):.6e}")

    # Check 4.
    differences = []
    for (m, b), value in sorted(QUINN_TABLE.items()):
        ours = named_split(m, b, -1)
        if ours != value:
            differences.append(((m, b), ours, value))
    check(differences == [((2, 2), 3, 2)],
          f"unexpected comparison with Quinn's table: {differences}")
    print("Check 4: F_{m,b}(-1) equals Quinn's count (Farrugia Table 7.6) for all "
          "m <= 3, b <= 4 except (2,2): 3 with named colours, 2 when colours may be swapped.")
    print("ALL CHECKS PASSED")


if __name__ == '__main__':
    try:
        main()
    except CheckFailed as error:
        print(f"CHECK FAILED: {error}", file=sys.stderr)
        sys.exit(1)
