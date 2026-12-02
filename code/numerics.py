#!/usr/bin/env python3
"""Numerical illustrations for the bilayer causal-set path sums (not proofs).

Usage:
    python3 numerics.py [--max-n 26] [--output ../results/numerics.json]

Requires mpmath (tested with 1.3.0). All evaluations use 50 significant
digits; reported quantities are rounded to 4 decimals (rates) or 6
significant digits, so any platform with mpmath should reproduce the printed
values exactly. Comparisons below use an explicit tolerance and exit with
status 1 on failure; no assert statements are used.

Part A. Pointwise sums at fixed couplings q = exp(-i phi) inside the range
        |1+q| < (4/(3 sqrt 3)) e^{1/4} of Loomis-Carlip's sufficient condition:
        log|U_n(q)|/n^2 (unit weight, via Lemma 4 and the cycle-index formula),
        log|L_n(q)| (arbitrary labels), log|G_n(q)|/n^2 = log|L_n/n!|/n^2,
        and the two-colour labelled sum S_n(q) = sum_m C(n,m)(1+q)^{m(n-m)},
        against the leading-entropy rate (1/4) log|1+q|.
Part B. Loomis-Carlip's continuum integral (their eq. 4.7, without the
        common phase): I(N) = int_0^1 exp(N[-2 i beta x + h(x)]) dx with
        N = n^2/4, evaluated by Cauchy's theorem on the rectangle
        0 -> -iT -> 1-iT -> 1 (T = tan(beta)/2), cross-checked against direct
        real-axis quadrature at n = 10, and compared with the modulus of the
        saddle-point term (their eq. 4.13) and with 1/N.
Part C. Constants quoted in the paper.
"""
import argparse
import json
import math
import sys
from collections import Counter
from functools import lru_cache

import mpmath as mp

mp.mp.dps = 50


class CheckFailed(Exception):
    pass


def check(condition, message):
    if not condition:
        raise CheckFailed(message)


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
def cycle_classes(n):
    out = []
    for cycles in partitions(n):
        c = Counter(cycles)
        z = math.prod(j**a * math.factorial(a) for j, a in c.items())
        out.append((tuple(c.items()), z))
    return tuple(out)


def named_total(n, factors):
    """F_n(q) = sum_m F_{m,n-m}(q) from the cycle-index formula."""
    total = mp.mpc(0)
    for m in range(n + 1):
        for left, zl in cycle_classes(m):
            for right, zr in cycle_classes(n - m):
                term = mp.mpc(1)
                for r, a in left:
                    for s, b in right:
                        term *= factors[(r, s)]**(a * b)
                total += term / (zl * zr)
    return total


def part_a(max_n, fractions):
    rows = []
    for frac in fractions:
        phi = mp.pi * mp.mpf(frac)
        q = mp.expj(-phi)
        factors = {(r, s): (1 + q**(r * s // math.gcd(r, s)))**math.gcd(r, s)
                   for r in range(1, max_n + 1) for s in range(1, max_n + 1)}
        lc_rate = mp.log(abs(1 + q)) / 4
        previous = named_total(0, factors)
        series = []
        for n in range(1, max_n + 1):
            current = named_total(n, factors)
            u = current - previous
            previous = current
            lab = mp.fsum(mp.binomial(n, m) * ((1 + q)**m - 1)**(n - m) for m in range(n + 1))
            colour = mp.fsum(mp.binomial(n, m) * (1 + q)**(m * (n - m)) for m in range(n + 1))
            if n % 2 == 0:
                series.append({
                    'n': n,
                    'log_abs_U_over_n2': round(float(mp.log(abs(u)) / n**2), 4),
                    'log_abs_L': round(float(mp.log(abs(lab))), 3),
                    'log_abs_G_over_n2': round(float((mp.log(abs(lab)) - mp.loggamma(n + 1)) / n**2), 4),
                    'abs_S': float(mp.nstr(abs(colour), 6)),
                })
        rows.append({'phi_over_pi': frac, 'x': round(float(mp.cos(phi)), 4),
                     'abs_one_plus_q': round(float(abs(1 + q)), 4),
                     'lc_rate': round(float(lc_rate), 4), 'series': series})
    return rows


def entropy(x):
    return -x * mp.log(x) - (1 - x) * mp.log(1 - x)


def lc_integral(beta, n):
    big_n = mp.mpf(n)**2 / 4
    t = mp.tan(beta) / 2
    f = lambda x: mp.exp(big_n * (-2j * beta * x + entropy(x)))
    down = mp.quad(lambda w: f(-1j * w) * (-1j), [0, t / 100, t / 10, t])
    across = mp.quad(lambda u: f(u - 1j * t), [0, 0.5, 1])
    up = mp.quad(lambda w: f(1 - 1j * w) * (1j), [0, t / 100, t / 10, t])
    return down + across + up, big_n


def part_b(betas, ns):
    rows = []
    for bfrac in betas:
        beta = mp.pi * mp.mpf(bfrac)
        x0 = (1 - 1j * mp.tan(beta)) / 2
        entries = []
        for n in ns:
            value, big_n = lc_integral(beta, n)
            saddle = mp.sqrt(2 * mp.pi / (big_n * 4 * mp.cos(beta)**2)) * \
                abs(mp.exp(big_n * (-2j * beta * x0 + entropy(x0))))
            entries.append({'n': n, 'abs_I': mp.nstr(abs(value), 6),
                            'N_abs_I': mp.nstr(big_n * abs(value), 6),
                            'abs_saddle': mp.nstr(saddle, 6)})
        rows.append({'beta_over_pi': bfrac, 'two_cos_beta': round(float(2 * mp.cos(beta)), 4),
                     'entries': entries})
    # Cross-check at n = 10 against direct real-axis quadrature.
    beta = mp.pi * mp.mpf(betas[0])
    contour, big_n = lc_integral(beta, 10)
    direct = mp.quad(lambda x: mp.exp(big_n * (-2j * beta * x + entropy(x))),
                     mp.linspace(0, 1, 41))
    check(abs(contour - direct) < mp.mpf('1e-20'), "contour and real-axis values disagree")
    return rows, mp.nstr(abs(direct), 10)


def part_c():
    rho = 4 / (3 * mp.sqrt(3)) * mp.exp(mp.mpf(1) / 4)
    tan_threshold = mp.sqrt(mp.mpf(27) / 4 * mp.exp(-mp.mpf(1) / 2) - 1)
    beta_star = mp.atan(tan_threshold)
    x_star = mp.mpf(8) / 27 * mp.sqrt(mp.e) - 1
    check(abs(mp.cos(2 * beta_star) - x_star) < mp.mpf('1e-40'), "x_* identity")
    check(abs(2 * mp.cos(beta_star) - rho) < mp.mpf('1e-40'), "rho identity")
    return {
        'tan_beta_threshold_LC_4_15': mp.nstr(tan_threshold, 8),
        'beta_star': mp.nstr(beta_star, 8),
        'phi_star_equals_2_beta_star': mp.nstr(2 * beta_star, 8),
        'x_star_equals_8_sqrt_e_over_27_minus_1': mp.nstr(x_star, 8),
        'rho_star_equals_4_e_quarter_over_3_sqrt3': mp.nstr(rho, 8),
        'log2_over_8': mp.nstr(mp.log(2) / 8, 8),
        'log2_over_16': mp.nstr(mp.log(2) / 16, 8),
        'remez_fraction_gamma_log2_over_16': mp.nstr(mp.tanh(mp.log(2) / 4)**2, 8),
        'remez_fraction_gamma_0': mp.nstr(mp.tanh(mp.log(2) / 2)**2, 8),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--max-n', type=int, default=26)
    parser.add_argument('--output', default='numerics.json')
    args = parser.parse_args()
    fractions = ['0.68', '0.75', '0.85', '0.95']
    a = part_a(args.max_n, fractions)
    for row in a:
        lc = row['lc_rate']
        for e in row['series']:
            if e['n'] >= 10:
                check(e['log_abs_U_over_n2'] > 0 > lc,
                      f"unit-weight rate not above LC rate at {row['phi_over_pi']}, n={e['n']}")
    b, direct10 = part_b(['0.36', '0.40', '0.45'], [10, 20, 40, 80])
    c = part_c()
    result = {'pointwise': a, 'lc_integral': b, 'lc_integral_direct_n10_beta0.36': direct10,
              'constants': c, 'mpmath_version': mp.__version__, 'dps': mp.mp.dps}
    with open(args.output, 'w', encoding='utf8') as handle:
        json.dump(result, handle, indent=1)
    print("Part A: log|U_n|/n^2 at fixed couplings (LC leading-entropy rate in brackets)")
    for row in a:
        tail = ', '.join(f"n={e['n']}: {e['log_abs_U_over_n2']:+.4f}" for e in row['series'] if e['n'] >= 14)
        print(f"  phi/pi={row['phi_over_pi']} x={row['x']} [LC {row['lc_rate']:+.4f}]  {tail}")
        last = row['series'][-1]
        print(f"     n={last['n']}: log|L_n| = {last['log_abs_L']:+.3f}, "
              f"log|G_n|/n^2 = {last['log_abs_G_over_n2']:+.4f}, |S_n| = {last['abs_S']}")
    print("Part B: Loomis-Carlip integral (4.7): |I|, N|I|, saddle modulus (4.13)")
    for row in b:
        for e in row['entries']:
            print(f"  beta/pi={row['beta_over_pi']} n={e['n']}: |I|={e['abs_I']}, "
                  f"N|I|={e['N_abs_I']}, saddle={e['abs_saddle']}")
    print(f"  real-axis cross-check at n=10, beta/pi=0.36: |I| = {direct10}")
    print("Part C: constants")
    for key, value in c.items():
        print(f"  {key} = {value}")
    print("ALL CHECKS PASSED")


if __name__ == '__main__':
    try:
        main()
    except CheckFailed as error:
        print(f"CHECK FAILED: {error}", file=sys.stderr)
        sys.exit(1)
