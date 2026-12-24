# Information Distortion in a Supply Chain: The Bullwhip Effect

**Citation.** Hau L. Lee (Stanford University), V. Padmanabhan (Stanford University), and Seungjin Whang (Stanford University). "Information Distortion in a Supply Chain: The Bullwhip Effect." *Management Science*, Vol. 43, No. 4, pp. 546–558, April 1997. DOI: [10.1287/mnsc.43.4.546](https://doi.org/10.1287/mnsc.43.4.546).

**Status.** **used** — motivates upstream-downstream dispersion and pullback strategies (`asml-soxx-dispersion-switch`, `asml-bullwhip-dip-reversion`) and the cyclicality analysis in `docs/tickers/ASML.md`.

**Read.** Read bibliographic metadata, model structure, and main theoretical findings via web search summaries on 2026-12-24. We did not inspect the full PDF or mathematical proofs verbatim.

## Summary

- **Claim:** Demand order variability amplifies as orders move upstream in a supply chain. This holds even when downstream demand stays stable and managers act rationally.
- **Method:** The authors build analytical inventory and ordering models. They isolate four rational operational causes of upstream variance amplification: demand signal processing, order batching, price fluctuations, and shortage gaming.
- **Findings, as the source reports them:**

| Cause | Mechanism | Upstream effect |
| --- | --- | --- |
| Demand signal processing | Updating safety stock from noisy demand | Order variance exceeds sales variance |
| Order batching | Periodic bulk ordering to cut fixed costs | Lumpy upstream order spikes |
| Price fluctuations | Forward buying during promotions | Inventory swings detach from consumption |
| Rationing and shortage gaming | Inflated orders during capacity shortages | Sudden cancellations once supply clears |

## Where the claims go beyond the evidence

- **Purely analytical model.** The paper proves variance amplification mathematically rather than estimating equity return spreads across public supply chains.
- **Assumes decentralized information.** Modern semiconductor foundries share multi-year roadmaps with ASML, though shortage gaming still surfaces during AI and pandemic booms.
- **No asset-pricing link.** Higher upstream cash-flow volatility does not automatically imply predictable stock returns if equity markets price the bullwhip accurately.

## Use in this repo

- **Explains ASML's 48.19% realized volatility.** ASML sits at the upstream tip of the semiconductor supply chain. Multi-quarter lead times and shortage gaming amplify order swings into massive equity drawdowns.
- **Motivates testable bullwhip strategies.** We test whether upstream-downstream momentum (`asml-soxx-dispersion-switch`) or short-term shock reversion (`asml-bullwhip-dip-reversion`) converts bullwhip volatility into risk-adjusted return.
- **Pairs with semiconductor learning literature.** This review complements [Semiconductor Learning Spillovers](semiconductor-learning-spillovers.md).
