# Platform Competition in Two-Sided Markets

## Citation

Jean-Charles Rochet (IDEI and GREMAQ, University of Toulouse) and Jean Tirole (IDEI and GREMAQ, University of Toulouse, and MIT). "Platform Competition in Two-Sided Markets." *Journal of the European Economic Association*, Vol. 1, No. 4, pp. 990-1029, June 2003. DOI: <https://doi.org/10.1162/154247603322493212>. No replication code or empirical dataset accompanies this theoretical paper.

## Status

**used** — Explains how asymmetric two-sided pricing and developer lock-in sustain high hardware margins for platform leaders such as `NVDA` (`docs/tickers/NVDA.md`).

## Read

Read on 2026-12-28 from published bibliographic records and web summaries of the *Journal of the European Economic Association* article. We did not read the full PDF proofs or technical appendices verbatim.

## Summary

- **Claim:** In a two-sided market, transaction volume depends on the price structure split between the two user groups, not only on the total price level.
- **Method:** Theoretical industrial organization model of competing platforms serving two end-user groups (side A and side B) with cross-group network externalities. The model compares private monopoly platforms, competing for-profit platforms, cooperative associations, and a Ramsey social planner. It analyzes usage fees, membership fees, and single-homing versus multi-homing behavior.
- **Findings, as the source reports them:**

| Setting | Result |
| --- | --- |
| Price structure neutrality | Fails when cross-group externalities exist: shifting price between sides changes volume even at fixed total price |
| Multi-homing vs single-homing | Platforms subsidize the single-homing or more price-elastic side and extract surplus from the multi-homing or inelastic side |
| Monopoly vs competing platforms | Platform competition lowers the total price level but can shift the price split in either direction depending on multi-homing |
| Cooperative vs for-profit governance | Joint-venture associations internalize downstream member margins differently than for-profit platforms and can diverge from Ramsey optimality |

## Where the claims go beyond the evidence

- **Purely theoretical model.** The paper derives equilibrium pricing rules from stylized utility and demand assumptions rather than testing them on market data.
- **Static equilibrium.** The baseline model abstracts from dynamic switching costs, legacy software debt, and multi-year hardware upgrade cycles that reinforce platform lock-in.
- **Payment-card focus.** Most institutional examples cover payment card interchange fees rather than compute ecosystems or semiconductor developer platforms.

## Use in this repo

- **Explains NVIDIA's CUDA margin structure.** NVIDIA gives away its CUDA software stack and developer tools to attract single-homing AI engineers, while charging high hardware margins to cloud buyers (`docs/tickers/NVDA.md`).
- **Pairs with superstar-firm concentration.** The model complements [Superstar Firms and the Labor Share](superstar-firms-labor-share.md) by showing how cross-side network effects keep rivals from eroding gross margins through price cuts alone.
- **No direct trading rule.** Platform lock-in is a slow structural property, not a high-frequency signal. Its testable consequence in this repo is whether platform leaders sustain relative momentum against hardware peers (`nvda-*` strategies).
