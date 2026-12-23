# Technological Links and Predictable Returns

**Citation.** Charles M. C. Lee (Stanford University), Stephen Teng Sun (City University of Hong Kong), Rongfei Wang (Renmin University of China), and Ran Zhang (Renmin University of China). "Technological links and predictable returns". *Journal of Financial Economics* 132(3), June 2019, pp. 76–96. [doi.org/10.1016/j.jfineco.2018.09.012](https://doi.org/10.1016/j.jfineco.2018.09.012).

**Status.** **Used.** Backs `amd-intc-challenger-spread` and `amd-semi-tech-leaders-rotation` in the `AMD` deep dive.

**Read.** Read on 2026-12-23 from the published abstract and secondary empirical summaries. The publisher gates the final journal PDF, so detailed robustness tables were not inspected verbatim.

## Summary

**Claim.** Stock returns of technology-linked peers predict a focal firm's future returns because investors are slow to price shared technological shocks.

**Method.**

- **Sample.** U.S. patenting firms from CRSP, Compustat, and USPTO patent records over 1980 to 2014.
- **Signal.** Cosine similarity of firm patent vectors across technology classes, used to form a technology-peer weighted return for each focal firm.
- **Evaluation.** Monthly decile portfolios sorted on lagged technology-peer returns, tested against Fama-French and industry-momentum controls.

**Findings, as the source reports them.**

| Setting | Reported figure | Notes |
| --- | --- | --- |
| Technology-momentum long-short alpha | ~117 bps per month | Unverified from gated PDF. Distinct from standard industry momentum |
| Attention and arbitrage limits | Stronger in specialized firms | Sluggish price adjustment drives the predictability |

## Where the claims go beyond the evidence

- **Patent-data lag:** Patent classifications lag live product roadmaps by years and are not in our local point-in-time store.
- **Large-cap crowding:** Semiconductor megacaps (`AMD`, `NVDA`, `INTC`, `AVGO`) attract heavy analyst coverage, reducing investor inattention.
- **Transaction costs:** Monthly rebalancing across smaller patenting stocks faces higher spreads than liquid semiconductor ETFs or large caps.

## Use in this repo

- **Technology-peer proxy:** `AMD`, `NVDA`, `INTC`, `AVGO`, `MU`, `QCOM`, and `LRCX` share tight silicon, packaging, and AI-compute technology links.
- **Two causal tests:** `amd-intc-challenger-spread` tests x86 rival relative strength, and `amd-semi-tech-leaders-rotation` rotates into top-ranked semiconductor leaders.
