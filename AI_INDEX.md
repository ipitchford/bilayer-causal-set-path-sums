# AI index: Exact two-level causal-set path sums and the leading-entropy suppression estimate (v0.1.0-candidate)

Machine-oriented map of claims, evidence and limits. Human readers should start with [README.md](README.md) ("What
the problem is") and the paper [manuscript.pdf](manuscript.pdf) (source [manuscript.tex](manuscript.tex); Section 1
states the problem, why it matters, what was known, the question, what is new and a roadmap; Section 2 fixes notation
and the Loomis-Carlip range; Section 3 states every result; Section 4 locates the failing step and reports numerics;
Sections 5-8 hold the proofs; Section 9 lists the exact checks, the scope, open problems and the AI-use statement).
DOI 10.5281/zenodo.24751936 (concept 10.5281/zenodo.24751935).
Status: unrefereed candidate; internal AI-assisted review (Claude review and re-review; Codex gpt-6-astra adversarial
review, proof audit and re-check), exact and numerical checks and clean replays only.

## Notation

Two-level order: a partial order on n elements with no chain of three distinct elements; every relation is a link,
e(C) counts links. B_n: isomorphism classes of two-level orders on n elements (antichain included). Reduced amplitude:
an order with e links contributes zeta^e, zeta = e^{i mu lambda_0} = e^{-i phi}, 0 <= phi <= pi, y = cos(phi);
phi = 2 beta in Loomis-Carlip notation, |1+zeta| = 2|cos beta|. Weightings: U_n (unit weight per order), G_n
(weight 1/|Aut C|), L_n = n! G_n (arbitrary labels), N_n (natural labels). M_n = floor(n^2/4). Loomis-Carlip range:
|1+zeta| < rho_* = (4/(3 sqrt 3)) e^{1/4} = 0.98844, equivalently y < y_* = (8/27) sqrt(e) - 1 = -0.51149, from
tan(beta) > 1.759. Leading-entropy rate: (1/4) log|1+zeta| < 0. F_n, f_n = F_n(-1): named-colour (bicoloured) sums;
U_n = F_n - F_{n-1}.

## Claims and where they are proved

| ID | Claim | Location | Status / dependence |
|---|---|---|---|
| ALT | G_n(-1) = (-1)^{n+1}/n!, N_n(-1) = 0 (n >= 2); U_n(-1) > 0 for large n with log U_n(-1) = (log 2) n^2/8 + O(n log n); \|L_n\|, \|N_n\| <= 3^n and \|G_n\| <= 3^n/n! on \|1+zeta\| <= 1 | Theorem 1; Sections 5-6 | written proof; `verify.py` checks 2-3: closed values for n <= 24; U_n(-1) > 0 for every n <= 40 except U_2(-1) = 0; U_40(-1) = 12183143579636856279280978704080732174443168, f_39/f_40 = 4.633571e-03 |
| GEN | On the open arc \|1+zeta\| < 1, outside a set of Hausdorff dimension zero, the quadratic rates of L_n, N_n, G_n are 0; for almost every phi the logarithms are O(n log n) | Theorem 2; Section 5 (Jensen's formula) | written proof |
| INT | For 0 < h <= 2, I = [-1, -1+h], 0 < gamma < (log 2)/8: the set of y in I with \|U_n\| >= e^{gamma n^2} for infinitely many n has measure >= \|I\| tanh^2((log 2 - 8 gamma)/2); with h = y_* + 1 it lies in the Loomis-Carlip range; for h <= 1/2 the mean square has rate (log 2)/4 | Theorem 3; Section 7 (Remez) | written proof; constants tanh^2(log2/4) = 0.029437 (2.94%) and the limit 1/9 in `numerics.txt` Part C |
| COR | No weighting obeys the leading-entropy rate throughout the open arc; symmetry weight: decay (\|G_n\| <= 3^n/n!), unit weight: no decay at zeta = -1 or on the positive-measure set; relative to unsigned counts every weighting is suppressed at rate >= (log 2)/8 (U) or (log 2)/4 (L, N, G), exactly -(log 2)/8 for U at zeta = -1 | Corollary 4 | written proof |
| LAYER | Fixed labelled layers of sizes m, b: sum (1+zeta)^{mb}, modulus (2\|cos beta\|)^{n^2/4} at m = b = n/2 (the exponential of Loomis-Carlip Eq. 4.13); the labelled two-colour sum S_n tends to 2 on \|1+zeta\| < 1 | Proposition 5 | written proof; `numerics.txt` Part A prints \|S_26\| (2.0 at phi/pi = 0.85, 0.95; finite-size values elsewhere are illustrations only) |
| CONT | Loomis-Carlip continuum integral: short end segments bounded only by O(1/N), no lower bound proved; numerically N\|I\| = 0.62, 0.28, 0.23, 0.19 at beta/pi = 0.36, n = 10, 20, 40, 80, far above the saddle term (< 1e-112 at n = 80) | Remark 6 | numerics only: `numerics.py` Part B, cross-checked against real-axis quadrature at n = 10 (tolerance 1e-20) |
| NUM | At phi/pi = 0.68, 0.75, 0.85, 0.95 (LC rates -0.0093, -0.0668, -0.1904, -0.4630) the unit-weight rate n^{-2} log\|U_n\| is positive for n = 10..26 (+0.0259 to +0.0550 at n = 18, 22, 26); log\|L_26\| between 5.41 and 24.26; 26^{-2} log\|G_26\| between -0.0826 and -0.0547 | Table 1 | numerics only: `numerics.py` Part A (50 digits, rounded) |
| CONJ | For every fixed zeta in the open arc, liminf n^{-2} log\|U_n(zeta)\| > 0 | Conjecture 7 | conjecture, supported by Table 1 |
| ISO | The same distinctions hold without isolated events: U°_n = F_n - 2F_{n-1} + F_{n-2}; L°_n(-1) = (-1)^n(2 - 2^n), N°_n(-1) = (-1)^n(1 - n) | Section 8 | written proof; `verify.py` check 1 (all polynomials for n <= 7, by binomial inversion) |
| QUINN | F_{m,b}(-1) equals the counts in Farrugia's Table 7.6 (Quinn) for m <= 3, b <= 4 except (2,2): 3 with named colours, 2 when colours may be swapped | Section 6 | `verify.py` check 4 |
| RANGE | Loomis-Carlip range in closed form: phi_* = 2.10771, rho_* = 0.98844, y_* = -0.51149; tan threshold 1.759; printed e^{-1/4} in their (A.17) corresponds to e^{+1/4} | Section 2 and footnote | `numerics.txt` Part C (identities checked to 1e-40) |

## Evidence

- [code/verify.py](code/verify.py) -> [results/verify.txt](results/verify.txt), [results/checks.csv](results/checks.csv):
  exact integer checks (brute-force enumeration for n <= 7 with exact isomorphism and automorphism counts; cycle-index
  sums for n <= 24; pruned evaluation of f_n and U_n(-1) for n <= 40; Quinn's table). Standard library only.
- [code/numerics.py](code/numerics.py) -> [results/numerics.txt](results/numerics.txt),
  [results/numerics.json](results/numerics.json): Table 1, Remark 6 and the constants (mpmath 1.3.0, 50 digits).
- [results/interpreter.txt](results/interpreter.txt), [requirements.txt](requirements.txt): interpreter and pin.
- [tools/compare_outputs.py](tools/compare_outputs.py): comparison policy; [REPLAY_RECEIPT.md](REPLAY_RECEIPT.md),
  [ENVIRONMENT.txt](ENVIRONMENT.txt): release replay; [REVIEW_SUMMARY.md](REVIEW_SUMMARY.md): internal review;
  [PRIOR_ART.md](PRIOR_ART.md) and [RESEARCH_GATES.json](RESEARCH_GATES.json): positioning, sources and limitation
  records; [refs.bib](refs.bib): bibliography.

## Credit and limits

- Credit: Loomis and Carlip (the leading-entropy estimate; their fixed-layer count reproduces the exponential factor
  exactly; they flagged labelled/unlabelled subtleties); Mathur, Singh and Surya (link action; importance of
  non-dominant two-level orders; KR + dust); Carlip, Carlip and Surya and Carlip's review (extensions and the current
  statement); Henson, Rideout, Sorkin and Surya (the 2^{n^2/4} count); Dowker, Liu and Lloyd-Jones (the optional
  symmetry factor); Harary, and Quinn as recorded by Farrugia (bicoloured and self-complementary bipartite graph
  counting); Brudnyi and Yomdin (Remez-type inequality).
- Scope: the reduced Lorentzian amplitude of the two-level sector, with the link action, at fixed cardinality. Not
  evaluated: other heights, the full action on layered orders, the amplitude summed over all heights. The paper does
  not decide whether the two-level sector dominates the full path sum relative to manifold-like orders, nor which
  weighting the dynamics selects.
- The interior unit-weight result is measure-theoretic (positive-measure set, growth along infinitely many n);
  pointwise growth at a named coupling is Conjecture 7.
- Universal statements rest on the written proofs; programs check definitions, algebra and finite values. No human
  referee, independent reproduction or proof-assistant formalisation. Literature search of limited scope.

## Replay and records

Commands in [README.md](README.md). CI: [.github/workflows/replay.yml](.github/workflows/replay.yml). Hashes:
[MANIFEST.sha256](MANIFEST.sha256). Licences: [LICENSE.md](LICENSE.md); citation: [CITATION.cff](CITATION.cff);
deposit metadata: [.zenodo.json](.zenodo.json).
