# Replay receipt (release 0.1.0-candidate, 2 December 2026)

Replayed by the Evidence Press publication agent from a fresh copy of the approved candidate (before the DOI line was
added to the title page; code and results are byte-identical to the shipped files), working directory = package root,
on one CPU of a macOS arm64 host. Environment and comparison policy: `ENVIRONMENT.txt`.
Interpreter printed inside the run: CPython 3.12.11 (uv-managed); mpmath 1.3.0.

| Run (`python3 -I -B -O code/...`) | Exit | Comparison with `results/` |
|---|---|---|
| `verify.py --csv <out>/checks.csv` | 0 | `verify.txt` and `checks.csv` byte-identical (ALL CHECKS PASSED; U_n(-1) > 0 for n <= 40 except n = 2; U_40(-1) = 12183143579636856279280978704080732174443168) |
| `numerics.py --output <out>/numerics.json` | 0 | `numerics.txt` and `numerics.json` byte-identical (ALL CHECKS PASSED; contour integral equals real-axis quadrature at n = 10 within 1e-20) |

Both runs wrote nothing to standard error.

Negative controls (copies of `verify.py`, each with one exact change; run under `-O`):

| Change | Result |
|---|---|
| Quinn's table entry (1,4): 1 -> 2 | exit 1, `CHECK FAILED: unexpected comparison with Quinn's table` |
| labelled-sum formula replaced by the constant 123456789 | exit 1, `CHECK FAILED: L_0(-1) mismatch` |
| `tools/compare_outputs.py`: a printed rate in `numerics.txt` changed by two units in the last place (+0.0550 -> +0.0552) | exit 1, `COMPARISON FAILED` |

The comparison policy is byte for byte; only for the two numerics outputs may a printed number differ by one unit in
its last printed place if a platform rounds differently. This is a producer replay, not independent reproduction.
