# Review summary (internal, AI-assisted)

This release has had internal AI-assisted review only. It is not peer review, independent reproduction or formal
verification.

## What was done (November-December 2026)

1. A combined five-role Claude review (editor, methodology, domain, perspective, devil's advocate) in one subagent,
   as allowed for a short paper, including a brute-force recomputation of the closed formulas for small n.
2. An AI-assisted adversarial review of the original manuscript by Codex (model gpt-6-astra), asked for the strongest
   counterexample or gap, with no desired verdict.
3. A clean replay of the original checker from a fresh copy.
4. One revision round with extensions: a new framing (no weighting follows the predicted rate), the location of the
   failing step (Proposition 5, Remark 6), the interior result over the whole Loomis-Carlip range (Theorem 3), the
   absolute-versus-relative corollary (Corollary 4), numerics at named couplings (Table 1, Conjecture 7), exact
   positivity of U_n(-1) for n <= 40 except n = 2, a readability restructure, and the replacement of every
   `assert`-based check by explicit checks that also fail under `python -O`.
5. In parallel, a Claude re-review of the changes and a Codex (gpt-6-astra) audit of the new and rewritten proofs,
   then a targeted Codex re-check of the final wording. Every finding was applied before freezing.

No reviewer, model or the lead editor found an error that invalidates a main result. The theorems of the original
draft were confirmed; the corrections concerned framing, quantifiers, a numerical script and the description of
earlier work.

## Main objections and how they were resolved

| Objection | Resolution |
|---|---|
| The headline argued the weaker point ("counting changes the sum"), while the theorems show that no weighting follows the leading-entropy rate | New title and subtitle; the abstract and introduction lead with the measure-independent failure; the measure decides decay versus growth |
| Fairness to Loomis and Carlip and to later work | Section 1 quotes their own flag on labelled/unlabelled subtleties, Mathur-Singh-Surya on non-dominant two-level orders and KR + dust, and cites the n! argument where it appears (CCS24 Sec. 2, MSS n. 3, HRSS) and the current statement in Carlip's 2024 review |
| The failing step was left unidentified | New Proposition 5 (fixed labelled layers give exactly the estimate's exponential factor; summing over layer sizes gives a limit of 2) and Remark 6 on the end segments of the Loomis-Carlip contour (upper bound O(1/N) only; no lower bound claimed) |
| The interior result covered only part of the claimed range | Theorem 3 now holds on every interval [-1, -1+h], h <= 2, which covers the whole Loomis-Carlip sufficient range, with a non-endpoint location of the large-value set |
| Absolute and relative suppression were conflated | Corollary 4: no weighting has the predicted rate; the symmetry weight gives decay and unit weight growth; relative to unsigned counts every weighting is suppressed |
| No statement at named couplings | Table 1 (50-digit numerics at four couplings, n up to 26) and Conjecture 7, labelled as numerics |
| A false sentence that e^{o(n^2)} uncertainties certify a rate (Codex audit, with a counterexample) | Removed; Remark 6 rewritten with an O(1/N) upper bound only |
| A contour sign error in numerics.py made Remark 6's numbers wrong (re-review and Codex audit) | Fixed; the contour integral now agrees with real-axis quadrature at n = 10; numbers regenerated |
| Quantifiers of Corollary 4; the unsigned upper bound for L_n(1); isolate-free sums checked only at one point | Corrected; verify.py now checks the isolate-free polynomials at every integer point by binomial inversion |
| The checker relied on `assert` and passed vacuously under `python -O` (Codex) | Rewritten with explicit checks; negative controls exit 1 under `-O` |
| Relation to the self-complementary bipartite graph literature | Harary and Quinn credited (Quinn via Farrugia's survey, Sec. 7.37, Table 7.6); F_{m,b}(-1) matches that table except at (2,2), where the colour classes may be swapped; no priority claim for the graph enumeration |
| Printed e^{-1/4} in Loomis-Carlip (A.17) | Footnote: their stated value 0.4942 and Eq. (4.15) correspond to e^{+1/4} |

## Remaining limits

Only the two-level sector with the link action at fixed size. The interior unit-weight result is measure-theoretic;
pointwise growth at a named coupling is Conjecture 7, supported by numerics. The paper does not decide whether
two-level orders dominate the full path sum relative to manifold-like orders, nor which weighting the dynamics
selects. The programs check definitions, algebra and finite values; the asymptotic statements rest on the written
proofs.
