# Exact two-level causal-set path sums and the leading-entropy suppression estimate

None of four standard weightings follows the predicted rate; the symmetry factor decides between decay and growth.
Author: Anonymous. Text CC0-1.0; code MIT. Unrefereed research candidate, version 0.1.0-candidate.

DOI: [10.5281/zenodo.24751936](https://doi.org/10.5281/zenodo.24751936) (this version; all versions:
[10.5281/zenodo.24751935](https://doi.org/10.5281/zenodo.24751935)).
Code: https://github.com/ipitchford/bilayer-causal-set-path-sums.

## What the problem is

Causal set theory imagines spacetime as a huge but finite collection of events, recording only which event can
influence which. Almost all such collections look nothing like our smooth universe. The hope is that quantum
interference, adding up a phase for every possible history, cancels the bad ones. The simplest bad ones are
"two-level" orders: a past layer and a future layer, with nothing in between.

In 2018 Loomis and Carlip estimated this interference for two-level orders. They replaced exact counts by their
leading "entropy" and predicted strong suppression, like exp(-b n^2) for n events, over a range of couplings. Later
work extended the argument, and a 2024 review presents the suppression factor e^{-bn^2}. The estimate treats the way
histories are counted (with or without labels, with or without a symmetry factor) as harmless, because these choices
change a count by at most n!. Loomis and Carlip themselves flagged labelled/unlabelled subtleties, and Mathur, Singh
and Surya noted that rare two-level orders might matter.

## What is new

The exact sums are computed, with proofs, for four standard ways of weighting histories. None follows the predicted
rate throughout the claimed range.

- **Labelled and symmetry-weighted sums.** With labels, or with the 1/|Aut| symmetry factor, the quadratic rate is
  zero outside a set of couplings of Hausdorff dimension zero. The sum is tiny compared with the number of histories,
  but not exp(-b n^2) small.
- **One count per order (unit weight).** The sum grows: like 2^{n^2/8} at the alternating phase, and along infinitely
  many n on a set of couplings of positive measure throughout the claimed range.
- **The symmetry factor decides.** With it the sector decays; without it, it grows. Relative to the unsigned count,
  every weighting still suppresses the sector.
- **Where the estimate fails.** For one fixed, labelled, balanced pair of layers the estimate's exponential factor is
  exact. Letting the layer sizes vary already destroys the cancellation: the summed count tends to 2.

## Limits

Only the two-level sector, with the link action, at a fixed number of events. The interior unit-weight result is
measure-theoretic (a set of couplings of positive measure, growth along infinitely many n); growth at a named
coupling is a conjecture supported by numerics. The paper does not decide whether two-level orders dominate the full
path sum relative to manifold-like orders, or which weighting is physically right. It has not been peer reviewed; the
assurance is AI-assisted adversarial review plus exact computation. It was developed with AI assistance (see the
AI-use statement at the end of Section 9).

## Files

- `manuscript.pdf`, `manuscript.tex`: the paper (12 pages).
- `code/verify.py`: exact integer checks (standard library only). `code/numerics.py`: 50-digit numerics (mpmath).
  Each exits non-zero if a check fails, including under `python -O`.
- `results/`: archived outputs (`verify.txt`, `checks.csv`, `numerics.txt`, `numerics.json`) and the interpreter of the
  archived run (`interpreter.txt`).
- Records: `AI_INDEX.md` (machine-oriented map of claims and evidence), `REVIEW_SUMMARY.md` (internal review),
  `PRIOR_ART.md` and `RESEARCH_GATES.json` (positioning, searches, sources), `REPLAY_RECEIPT.md` and `ENVIRONMENT.txt`
  (release replay and comparison policy), `refs.bib`, `CITATION.cff`, `.zenodo.json`, `LICENSE.md`, `MANIFEST.sha256`;
  CI in `.github/workflows/replay.yml`; comparator `tools/compare_outputs.py`.

## Reproduce

From this folder, with Python 3.12 and the version in `requirements.txt`:

    W() { uv run --python 3.12 --with mpmath==1.3.0 python3 -I -B -O "$@"; }
    W code/verify.py --csv results/checks.csv          # exact checks, about 20 s; prints ALL CHECKS PASSED
    W code/numerics.py --output results/numerics.json  # 50-digit numerics, 3-9 minutes; prints ALL CHECKS PASSED

Redirect standard output to compare with `results/verify.txt` and `results/numerics.txt`.

Comparison policy (also in CI, `ENVIRONMENT.txt` and `REPLAY_RECEIPT.md`): `tools/compare_outputs.py` compares each
regenerated output with `results/` byte for byte. `verify.txt` and `checks.csv` hold exact integers and must match
exactly. `numerics.txt` and `numerics.json` are rounded from 50-digit arithmetic; if a platform rounds a value
differently, a printed number may differ by one unit in its last printed place (rates at 4 d.p.) and every other
token must match. The internal cross-check in `numerics.py` uses the tolerance 1e-20. No output prints interpreter or
timing fields. The macOS release replay matched every output byte for byte.
