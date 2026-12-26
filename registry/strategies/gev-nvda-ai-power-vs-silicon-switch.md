## In brief

- **Claim:** Switching monthly between AI power supplier `GEV` and AI silicon leader `NVDA` captures leadership shifts between compute hardware and grid bottlenecks (Antonacci, 2014).
- **Rule:** Monthly, hold the stronger of `GEV` or `NVDA` by 126-day return when its 200-day return is positive, scaled to 25% target vol; else bills.
- **Result:** +18.04%/yr, Sharpe +0.757, DD -53.64%, DSR 1.000 over 6,807 days; candidate.

## Thesis

Hyperscale AI data centers depend on both GPUs (`NVDA`) and gigawatt-scale power generation (`GEV`). Monthly dual momentum at a 25% volatility target tests whether rotating into the faster-moving half of the AI build-out preserves compounding while moderating severe tech-hardware drawdowns.

## Result

From `1999-12-02` to `2026-12-24` (6,807 trading days), `gev-nvda-ai-power-vs-silicon-switch` returned +18.04%/yr at 24.21% volatility (Sharpe +0.757, Sortino +1.193, max drawdown −53.64%, DSR 1.000), earning a `candidate` verdict. Across 13 trades (73.9% time in market), it cut `1/N`'s −89.72% drawdown by 36.1 percentage points while tracking close to `1/N` Sharpe (+0.757 vs +0.791; post-2013 OOS +1.358 vs +1.451).

## Caveats

- Breaches the 50% drawdown check (−53.64%) and fails StepM and exposure null (`p = 0.651`).
- Strong full-sample and OOS returns reflect survivorship in selecting `NVDA` and `GEV` ex post.
