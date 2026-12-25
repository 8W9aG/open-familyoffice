## In brief

- **Claim:** Rotating monthly across the five-layer AI-to-electrons stack (`PWR`, `GEV`, `CAT`, `NVDA`, `NEE`) captures electrification profit shifts (Aschauer, 1989).
- **Rule:** Monthly, hold the top 2 of `{PWR, GEV, CAT, NVDA, NEE}` by 126-day return when 200-day return is positive at 25% target vol; else bills.
- **Result:** +11.03%/yr, Sharpe +0.380, DD −54.32%, DSR 0.999 over 16,141 days; candidate.

## Thesis

Electrification and AI data-center build-outs span five distinct layers: grid construction (`PWR`), power turbines (`GEV`), backup generation (`CAT`), AI silicon (`NVDA`), and regulated generation (`NEE`). Monthly relative-strength rotation tests whether following price leadership cuts drawdown versus static equal weight.

## Result

From `1962-11-02` to `2026-12-23` (16,141 trading days), `pwr-ai-power-stack-rotation` returned +11.02%/yr at 20.93% volatility (Sharpe +0.380, Sortino +0.551, max drawdown −54.32%, DSR 0.999), earning a `candidate` verdict. Across 28 trades (85.9% in market), it shaved 26.4 percentage points off `1/N`'s −80.71% drawdown while trailing `1/N` Sharpe (+0.380 vs +0.560). Post-1985 OOS Sharpe reached +0.689 versus +0.822 for `1/N`.

## Caveats

- Constituents enter asynchronously (`NEE` 1973, `PWR` 1998, `NVDA` 1999, `GEV` 2024), concentrating early decades in `CAT` and `NEE`.
- Exposure-null (`p = 1.000`) shows full-sample returns reflect long-run equity compounding rather than timing alpha.
