# Damodaran narrative-to-numbers DCF on 20 S&P 100 stocks

A pre-registered single trial for `#800`, from `docs/literature/narrative-and-numbers.md`. All DCF parameters, the prompt template (`v1`) and the 20-stock sample were fixed before the run.

## In brief

- **Claim:** Translating dated 10-Ks into Damodaran's DCF drivers with a language model beats buying and holding the same stocks.
- **Rule:** Each week hold up to 5 of 20 S&P 100 stocks with at least 15% upside to a fixed DCF, revising inputs only on 10-Ks and 8-K earnings dates.
- **Result:** Sharpe +0.31 against buy-and-hold's +0.85 from 2020 to 2026, with a drawdown of 57% against 27%; rejected.

## The rule and pre-registered trial choices

- **Universe:** 20 non-financial S&P 100 stocks across six sectors (`AAPL`, `MSFT`, `AMZN`, `GOOGL`, `META`, `NVDA`, `ORCL`, `CRM`, `JNJ`, `LLY`, `UNH`, `PG`, `KO`, `PEP`, `WMT`, `COST`, `HD`, `CAT`, `CVX`, `NKE`). Banks and insurers are excluded because standard FCFF reinvestment is ill-defined for financial firms.
- **Language model and provenance (`#800`, `arXiv:2606.08285`):** `muse-spark-1.3-contributor` (`provider: muse`, released `2026-09-02`, temperature `0`, strict JSON Schema). Every immutable reading artifact on the Modal Volume records the exact prompt text, prompt SHA-256, requested and returned model id, filing SHA-256, base-year XBRL snapshot and all three stories.
- **Inputs revised only on filings (`#567`, `#568`, `#589`):** Each reading uses Item 1A (Risk Factors) and Item 7 (MD&A) of each 10-K from 2020 onward plus point-in-time `sec-xbrl` base-year numbers. Between 10-Ks, inputs stay fixed and revise only on 8-K Item 2.02 earnings announcements.
- **Fixed two-stage FCFF DCF (`open_familyoffice/dcf.py`):** 10-year explicit horizon (`forecast_years = 10`, 5 high-growth years then linear fade to `terminal_growth = 0.025`), linear margin convergence from base-year operating margin to target `operating_margin`, reinvestment `max(0, ΔRevenue) / sales_to_capital`, mature terminal reinvestment `terminal_growth / cost_of_capital`, equity bridge (`+ cash + short_term_investments − debt − preferred − minority`) scaled by `1 − failure_prob` and divided by diluted shares.
- **Three stories:** Each reading states `bear`, `base` and `bull` narratives with probabilities summing to 1. The intrinsic value per share is the probability-weighted expected DCF value across all three stories.
- **Signal and sizing:** Weekly rebalance holding up to `top_holdings = 5` stocks in equal shares where `value > 0` and `1 - price / value >= 0.15`, parking idle cash in three-month Treasury bills (`DTB3`).
- **Trial choices (`#7`):** Every DCF parameter and `model.prompt_version` is hashed in the strategy fingerprint. Any prompt revision or parameter change is a new recorded trial.

## Backtest result

**Note, 2026-12-09 (#2363): rerun after #2385, now rejected, not a candidate.** The record above was made before #2385 put filed per-share values on the closes' split basis, and #2385 did not rerun this unit. On the code of 2026-12-09, the return a year is 8.0%, against 24.8%, and the Sharpe ratio is +0.31, against +0.70. Buy-and-hold has a Sharpe ratio of +0.85. The DSR is 0.790 over 1 trial, against 0.964. The time in the market falls from 89% to 32%, as `greenwald-epv-sp100`'s fell after #2385 (76% to 18%). So the earlier result probably read later splits early. The spread does not change the verdict: with no spread on these stocks, the rule is still rejected (Sharpe +0.31, [docs/analyses/spread-breakeven.md](../../docs/analyses/spread-breakeven.md)). The unit's status stays `live` until the maintainer decides. The numbers below are from the earlier runs.

**Note, 2026-12-09 (#2302): rerun with quoted spreads, now a candidate, not rejected.** From 2013 on, each stock pays its quoted spread, about 2.5 bp for the median stock, and no longer an estimate from daily ranges (`registry/README.md`, *Universes*). Over the whole test, the costs are 3.3% of the starting capital, against 56.7% before. The Sharpe ratio is +0.70, against +0.63, and the return a year is 24.8%, against 21.8%. Buy-and-hold has a Sharpe ratio of +0.85. The DSR is 0.964 over 1 trial, against 0.949. The test now ends on 2026-12-08. The numbers below are from the earlier runs.

`uv run python scripts/backtest.py narrative-dcf-sp100 --verbose`, from 2020-02-04 to 2026-12-07 (1,720 trading days, 1 trial): **`rejected`**.

| Metric | Strategy, net | Buy and hold | 1/N |
| --- | ---: | ---: | ---: |
| Total | +274.9% | +290.5% | — |
| A year | +21.3% | +22.0% | +16.1% |
| Volatility | 38.0% | 23.2% | — |
| Sharpe ratio | +0.62 | +0.85 | +0.72 |
| Sortino ratio | +0.88 | +1.23 | — |
| Max drawdown | −51.5% | −27.4% | −27.7% |

- **Key metrics:** costs `53.1%` of capital (`9%` of gross Sharpe), turnover `2.1%` a rebalance, mean gross exposure `89.2%`, time in market `89.2%`, capital efficiency `+26.5%`, DSR `0.946` (over 1 trial against `0.95`), beta `1.10` to buy-and-hold and `1.09` to the market (`1.09` down, `1.09` up), excess over `SPY` `+0.000331` a period, mean excess over exposure-matched buy-and-hold `+0.010%` a period.
- **Checks:** passed `look-ahead oracle`, `excess after costs and tax` (`+0.000009` a period), `language model` (reports the O10 leakage warning), `position`, `risk-free rate`, `tax`, `regulated venues`, `crisis windows` (Covid crash only), `trading speed`, `competitor`, `benchmark tickers`, and `after the source` (all 1,720 periods follow Damodaran 2017). Failed `deflated Sharpe ratio` (`0.946 < 0.95`) and `StepM` (does not reject zero alpha at `10%` FWER).
- **Warnings:** `tail exponent` fired (lower tail exponent `2.31 ± 0.25`).
- **Post-release slice (`> 2026-09-02`, O10):** Across the 66 trading days from 2026-09-03 to 2026-12-07, the strategy returned `−19.67%` against buy-and-hold's `−16.50%`. That span is far too short to judge; the live paper trade is the primary test.
- **Reading:** Even with substantial pre-release training leakage favouring the backtest, this concentrated top-5 value screen trailed both buy-and-hold (`+0.85` Sharpe) and 1/N (`+0.72` Sharpe) with nearly twice the drawdown (`−51.5%` vs `−27.4%`). Holding a concentrated subset of perceived deep-value names amplified idiosyncratic and beta risk (`1.09`) without delivering risk-adjusted alpha. A longer clean post-release paper trade and a delisted-inclusive universe are needed to judge out-of-sample skill.

## Multi-story proper scoring (`scoring.py`, `#109`)

Each 10-K reading assigns probabilities `(p_bear, p_base, p_bull)` to next fiscal year's realised YoY revenue growth bucket (`< 0%`, `[0%, 10%]`, `> 10%`). Scoring all 120 historical 10-K forecasts with realised subsequent `sec-xbrl` annual revenue against a uniform `(1/3, 1/3, 1/3)` baseline:

| Proper score (lower is better) | Model (`muse-spark-1.3-contributor`) | Uniform baseline | Difference |
| --- | ---: | ---: | ---: |
| Brier score (`n = 120`) | 0.4841 | 0.6667 | −0.1826 (`t = −6.01`) |
| Log score (`n = 120`) | 0.8055 | 1.0986 | −0.2931 |

These 120 historical 10-K outcomes all occurred before the model's `2026-09-02` release date and therefore leak under O10. Ongoing 10-K filings after `2026-09-02` will provide the first uncontaminated proper-scoring sample.

## Limits and caveats

- **Pre-release leakage (O10):** `muse-spark-1.3-contributor` was released on `2026-09-02`, so 1,654 of 1,720 backtest trading days and all 120 scored historical 10-K revenue outcomes fall in the model's training window (`docs/soundness.md` O10, `docs/literature/real-time-versus-replay.md`). Clean evidence comes only from the live paper trade (`status: live`) going forward.
- **Survivorship bias:** Yahoo Finance omits delisted stocks, and these 20 tickers are current S&P 100 leaders. A screen that buys stocks far below estimated intrinsic value concentrates in companies facing distress, so missing failures flatter historical returns.
- **Admissible-model comparison:** Comparing against chronologically consistent checkpoints (`ChronoBERT` / `ChronoGPT`) and scramble tests are tracked separately in `#1973` and `#1970`.
