# SPDX-License-Identifier: MIT
"""Compare a regenerated output file with the shipped copy in results/.

Policy (also stated in README.md, ENVIRONMENT.txt, REPLAY_RECEIPT.md and the CI workflow):
1. Byte-for-byte equality passes outright. This is what the macOS release replay gave for every file.
2. verify.txt and checks.csv hold exact integers and verdicts only: they must match byte for byte.
3. numerics.txt and numerics.json are rounded from 50-digit mpmath arithmetic. If they are not byte-identical,
   both files are split into tokens (separators: white space and = , : ( ) [ ] { } "). The token sequences must
   have the same length, and every token that is not a decimal number must be identical (labels, integers,
   verdict lines, the mpmath version). A decimal number may differ only by one unit in its last printed place,
   that is a rounding flip of the same 50-digit value; printed rates (4 decimals) are therefore compared at
   4 d.p. The internal cross-check in numerics.py (contour integral against real-axis quadrature) uses the
   tolerance 1e-20 and exits 1 if it fails.
No output prints interpreter, environment or timing fields (results/interpreter.txt records the interpreter of
the archived run and is not compared). Usage: compare_outputs.py SHIPPED NEW. Exit 0 when the files agree,
1 otherwise. No assert (same behaviour under python -O).
"""
import os
import re
import sys

NUM = re.compile(r'^[+-]?(\d+\.\d*|\.\d+)([eE][+-]?\d+)?$')
EXACT = {'verify.txt', 'checks.csv'}


def tokens(text):
    return [t for t in re.split(r'[\s=,:()\[\]{}"]+', text) if t]


def last_place(tok):
    m = NUM.match(tok)
    decimals = len(m.group(1).split('.')[1])
    exp = int(m.group(2)[1:]) if m.group(2) else 0
    return 10.0 ** (exp - decimals)


def close(x, y):
    if not (NUM.match(x) and NUM.match(y)):
        return False
    return abs(float(x) - float(y)) <= 1.000001 * max(last_place(x), last_place(y))


def main(argv):
    old_b, new_b = open(argv[1], 'rb').read(), open(argv[2], 'rb').read()
    if old_b == new_b:
        print(f'outputs match byte for byte: {argv[2]} equals {argv[1]}')
        return 0
    if os.path.basename(argv[1]) in EXACT:
        print(f'COMPARISON FAILED: {argv[1]} holds exact values and must match byte for byte')
        return 1
    a, b = tokens(old_b.decode('utf-8')), tokens(new_b.decode('utf-8'))
    if len(a) != len(b):
        print(f'COMPARISON FAILED: token counts differ ({len(a)} vs {len(b)})')
        return 1
    flips = 0
    for i, (x, y) in enumerate(zip(a, b)):
        if x == y:
            continue
        if close(x, y):
            flips += 1
            print(f'  number token {i}: {x} vs {y} (one unit in the last printed place)')
            continue
        print(f'COMPARISON FAILED at token {i}: {x!r} vs {y!r}')
        return 1
    print(f'outputs match within the declared tolerance: {flips} rounding flips; all other tokens identical')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
