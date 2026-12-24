# Probabilistic Coherence and Proper Scoring Rules

**Citation.** Joel Predd (RAND Corporation), Robert Seiringer (Physics, Princeton), Elliott H. Lieb (Mathematics and Physics, Princeton), Daniel Osherson (Psychology, Princeton), Vincent Poor and Sanjeev Kulkarni (Electrical Engineering, Princeton). "Probabilistic coherence and proper scoring rules." *IEEE Transactions on Information Theory* 55(10), 2009, p. 4786. [arXiv:0710.3183](https://arxiv.org/abs/0710.3183) (v1, 16 October 2007), [doi.org/10.1109/TIT.2009.2027573](https://doi.org/10.1109/TIT.2009.2027573). The arXiv preprint dates from October 2007 and never had a later upload. The journal published the article in 2009. No code and no data accompany this theoretical paper. NSF grants PHY-0652854 (Lieb) and PHY-0652356 (Seiringer) and an A. P. Sloan Fellowship (Seiringer) funded the work.

**Status.** **Used.** `papers/coherent-strike-ladders` (#3785), `scripts/coherent_ladders_measures.py` and `scripts/coherent_ladders_results.py` rely on Theorem 1 to explain why an equal-weight repair of a strike ladder must lower its Brier score. `open_familyoffice/evaluation/stats/scoring.py` (#109) implements the Brier and logarithmic proper scoring rules that the theorem covers.

**Read.** Read on 2026-12-24 from the arXiv v1 LaTeX source (`EllRobDan45.tex`, 898 lines, and `EllRobDan45.bbl`) and the 15-page arXiv PDF (`arXiv:0710.3183`). A reading subagent fetched and read every section verbatim, including the Abstract, Sections 1 to 7 and Table 1. That covers Definitions 1 to 6, Theorem 1, Corollary 1, Propositions 1 to 4, Lemma 1 and all 14 references. The source has no figures and no appendices. We did not inspect the paywalled 2009 IEEE print PDF, so copyedits between the October 2007 preprint and the journal issue remain unread.

## Summary

**Claim.** For any continuous strictly proper scoring rule, every coherent forecast is admissible, and some coherent forecast strongly dominates every incoherent forecast across all outcomes. The dominating forecast is the Bregman projection of the incoherent forecast onto the coherent set, except on boundary faces where an unbounded score diverges.

**Method.**

- **Events and coherence (Section 3).** Take a nonempty sample space $\Omega$, possibly infinite, and a finite vector of events $\mathcal{E} = (E_1, \dots, E_n)$ with $n \ge 1$. A forecast $\mathbf{f} \in [0, 1]^n$ is coherent if some probability measure $\mu$ on $\Omega$ satisfies $f_i = \mu(E_i)$ for every $i \le n$. Proposition 1 (following de Finetti, 1974) equates coherence to membership in the convex hull $\mathrm{conv}(V)$ of realizable truth-value vectors $V \subseteq \{0, 1\}^n$.
- **Proper scoring rules (Definition 2).** A loss $s : \{0, 1\} \times [0, 1] \to [0, \infty]$ is proper in the authors' sense (strictly proper in standard usage) under two conditions. First, $p s(1, x) + (1 - p) s(0, x)$ attains a unique minimum at $x = p$ for all $p \in [0, 1]$. Second, $s(i, \cdot)$ stays continuous on $[0, 1]$. Continuity allows $s(0, 1) = +\infty$ or $s(1, 0) = +\infty$ for categorically wrong certainties.
- **Additive penalty and dominance (Definitions 3–4).** Total penalty is $\mathsf{P}_s(\omega, \mathbf{f}) = \sum_{i \le n} s(C_{E_i}(\omega), f_i)$. Forecast $\mathbf{g}$ weakly dominates $\mathbf{f}$ if $\mathsf{P}_s(\omega, \mathbf{g}) \le \mathsf{P}_s(\omega, \mathbf{f})$ for all $\omega \in \Omega$. It strongly dominates $\mathbf{f}$ if the inequality holds strictly for all $\omega \in \Omega$.
- **Bregman divergence link (Sections 4–5).** Proposition 2 defines $\varphi(x) = -x s(1, x) - (1 - x) s(0, x)$. This function stays bounded, continuous, strictly convex and differentiable on $(0, 1)$, with $s(i, x) = -\varphi(x) - \varphi'(x)(i - x)$. Setting $\Phi(\mathbf{x}) = \sum_{i=1}^n \varphi(x_i)$ links total penalty to the Bregman divergence $d_\Phi(\mathbf{v}_\omega, \mathbf{f})$ up to an outcome-only constant (Eq. 5). Proposition 3 applies the generalized Pythagorean inequality $d_\Phi(\mathbf{y}, \boldsymbol{\pi}_{\mathbf{x}}) \le d_\Phi(\mathbf{y}, \mathbf{x}) - d_\Phi(\boldsymbol{\pi}_{\mathbf{x}}, \mathbf{x})$ (Eq. 4) to the unique projection $\boldsymbol{\pi}_{\mathbf{f}} \in \mathrm{conv}(V)$.
- **Unbounded boundary case (Section 5).** When $\nabla \Phi(\mathbf{f})$ stays finite, the unique projection still strongly dominates $\mathbf{f}$. When $\mathbf{f}$ lies on a boundary face where the normal derivative diverges, induction on $n$ builds a coherent forecast $\tilde{\mathbf{g}}$ on that face. Mixing $\tilde{\mathbf{g}}$ with a small weight $\epsilon$ of truth-value vectors outside the face yields a finite-penalty coherent forecast $\mathbf{g}_\epsilon$ that strongly dominates $\mathbf{f}$.
- **Generalisations (Section 7).** Section 7.1 allows a distinct proper scoring rule $s_i$ per event and notes certain non-additive convex $\Phi$. Section 7.2.1 relaxes unique minimization to weak propriety. Section 7.2.2 drops both continuity and uniqueness, proving a subgradient representation (Proposition 4). Section 7.3 states the open problem for discontinuous scoring rules.

**Findings, as the source reports them.**

| Result or example | Setting | Statement or value |
| --- | --- | --- |
| Table 1 (Brier example) | Two events $E \subseteq F$, incoherent $(0.95, 0.55)$ vs. coherent $(0.6, 0.9)$ | Penalties across the 3 realities: $(0.305, 1.205, 0.205)$ vs. $(0.17, 0.37, 0.17)$ |
| Theorem 1(a) | Continuous strictly proper $s$, finite $n$, any $\Omega$ | A coherent forecast $\mathbf{f}$ has no weak dominator $\mathbf{g} \neq \mathbf{f}$ |
| Theorem 1(b) | Same hypotheses, including $s(0, 1) = \infty$ or $s(1, 0) = \infty$ | Every incoherent forecast $\mathbf{f}$ has a coherent strong dominator $\mathbf{g}$ |
| Corollary 1 | Same hypotheses | Weak dominance by some $\mathbf{g} \neq \mathbf{f}$ equals strong dominance by a coherent forecast |
| Section 7.1 | Distinct proper scoring rules $s_i$ per event | Theorem 1 still holds with $\Phi(\mathbf{x}) = \sum_i \varphi_i(x_i)$ |
| Section 7.2.1 | Non-strict proper scoring rules | Coherent weak dominance holds, but strong dominance fails (for example, $s \equiv 0$) |
| Section 7.2.2 (Prop. 4) | Discontinuous, possibly non-strict proper rules | Subgradient representation $s(i, x) = -\varphi(x) - \psi(x)(i - x)$ holds on $(0, 1)$ |
| Section 7.3 | Discontinuous proper scoring rules | Whether Theorem 1 holds stays open because Eq. (4) needs differentiability of $\Phi$ |

## Where the claims go beyond the evidence

**No algorithm or complexity analysis.** The paper proves existence and uniqueness geometrically, without giving an algorithm to compute the Bregman projection $\boldsymbol{\pi}_{\mathbf{f}}$ or to enumerate $V$. For $n$ events with arbitrary logical constraints, $|V|$ can grow exponentially in $n$.

**Discontinuous scoring rules stay open.** Section 7.3 notes that the proof of Theorem 1 fails without continuity because the generalized Pythagorean inequality (Eq. 4) needs $\Phi$ to be differentiable. The paper leaves the discontinuous case unsolved.

**Unbounded scores lose a unique dominating projection on boundary faces.** For an unbounded score such as logarithmic loss, a 0 or 1 forecast can sit on a face where $\nabla \Phi$ diverges. Section 5 constructs a strongly dominating interior mixture $\mathbf{g}_\epsilon$ for small $\epsilon > 0$, rather than a unique projection.

**No link to market quotes, spreads or trading profit.** Theorem 1 compares point probability forecasts under an additive score. It says nothing about bid-ask spreads, taker fees or whether a coherent repair of market midpoints beats a tradeable quote.

**Minor typos in the arXiv v1 preprint.** Section 2 writes Good's logarithmic score as $s(i, x) = -\ln |i - x|$, which reverses the sign inside the logarithm from $-\ln |1 - i - x|$. Section 6 also writes $s(1, x)$ for $s(1, z)$ and $\lim_{p \to 1} \varphi'(p)$ for $p \to 0$. These do not affect the proofs, and the 2009 IEEE print version may have removed them.

**Credit.** The authors state the finite-$n$ assumption, show explicitly why weak propriety loses strong dominance, and flag discontinuous scoring rules as an open problem.

## Use in this repo

**Contract-weighted scores keep the guarantee only under matching weights.** Section 7.1 answers the first part of the issue's question. Theorem 1 extends to $\sum_i s_i(C_{E_i}(\omega), f_i)$, so positive contract weights $w_i > 0$ preserve strong dominance under the *weighted* score. In `papers/coherent-strike-ladders`, the spread-weighted repair ($w_i = 1 / s_i^2$) carries Theorem 1's guarantee only for the spread-weighted Brier score. It has no guarantee under the unweighted Brier score of Table 3. Its unweighted Brier gain of 0.0013 (improving 94% of out-of-order boards and beating the equal repair by 0.0007) is therefore empirical evidence. By contrast, the equal repair's gain of 0.0006 (100% of out-of-order boards) had a guaranteed sign.

**Scores infinite at a wrong certainty still obey Theorem 1.** Section 3 and Section 5 ("Unbounded Case") answer the second part: Theorem 1 covers unbounded continuous strictly proper rules such as the logarithmic score in `open_familyoffice/evaluation/stats/scoring.py`. On a strike ladder, pooling adjacent violators minimizes every additive Bregman divergence, including per-contract KL divergence (`scripts/coherent_ladders_measures.py`). Because `papers/coherent-strike-ladders` clips probabilities to `[0.01, 0.99]` for log loss, its log score stays bounded and the projection stays unique. Unclipped boundary forecasts would instead require the small interior mixture from Section 5.

**Quoted contracts alone suffice.** Section 3 answers the second review question. Theorem 1 needs only a finite vector of events $\mathcal{E} = (E_1, \dots, E_n)$, with no full partition or algebra closure. Dropping empty books or already-touched Bitcoin strikes in `papers/coherent-strike-ladders` keeps Theorem 1 intact on the quoted subset.

**Section 7 clarifies partition repairs for #4061.** On a partition, `scripts/coherent_ladders_measures.py` compares four repairs: dividing by the total (`divide`), equal-weight squares (`simplex`), spread-weighted squares and a common log-odds shift (`shifted`). Each repair minimizes a different divergence and carries Predd et al.'s dominance guarantee only under its matching score. Specifically, `simplex` matches unweighted Brier and `shifted` matches additive per-contract log loss. On three-way football boards, all four differed by less than 0.0001 Brier score. Issue `#4061` tests them on boards with many long shots, where the choice of divergence can matter.

**No change to the scoring module or protocol.** `open_familyoffice/evaluation/stats/scoring.py` already enforces coherent simplex probabilities in `_check`, and `papers/coherent-strike-ladders` already uses Theorem 1 accurately to separate guaranteed sign from empirical size.
