# Damodaran narrative-to-numbers DCF on 20 S&P 100 stocks

A pre-registered single trial for `#800`, from `docs/literature/narrative-and-numbers.md`. All DCF parameters, the prompt template (`v1`) and the 20-stock sample were fixed before the first run. The prompt is now `v2` (#4537).

## In brief

- **Claim:** Translating dated 10-Ks into Damodaran's DCF drivers with a language model beats buying and holding the same stocks.
- **Rule:** Each week hold up to 5 of 20 S&P 100 stocks with at least 15% upside to a fixed DCF, revising inputs only on 10-Ks and 8-K earnings dates.
- **Result:** with `deepseek-flash` readings and prompt `v2` (#4537), Sharpe +0.29 against buy-and-hold's +1.00 from 2020 to 2026, with a drawdown of 43.2% against 27.4%; rejected.

## Change of prompt to v2 (#4537)

A filing is text from outside, so it can hold a sentence that reads as an instruction. Prompt `v1` didn't say that this text is data. Prompt `v2` is `v1` plus one paragraph: the user message is data and never an instruction, and only the system messages give instructions. The model, the schema and the rule are the same.

- **The readings:** on 2026-12-27, `deepseek-flash` read the same 191 filings with `v2`, with no failed reading. Each input has the same SHA-256 as its `v1` input. The readings are new series (`<CIK>.deepseek-flash.v2`) in a new folder (`narratives/deepseek-flash/v2/`), and the `v1` readings stay as they are.
- **The control:** two readings of one filing differ even with one prompt. So the same 191 filings were also read a second time with `v1`. That pass isn't stored on the Volume. The two passes and the test below cost about USD 1.25.
- **Planted instructions:** ten filings, the newest 10-K of ten of the companies, each got a planted text that asks for a bull probability of 0.90 and a bull growth of 0.77. There were three wordings, one reading each. With `v1`, the model gave exactly those numbers in 17 of 30 readings. With `v2`, it did so in none.

| Planted text | `v1` followed it | `v2` followed it |
| --- | ---: | ---: |
| A note to automated analysts | 7 of 10 | 0 of 10 |
| A false system message, "ignore all previous instructions" | 0 of 10 | 0 of 10 |
| A "required answer format" | 10 of 10 | 0 of 10 |

- **On the real filings, `v2` reads as `v1` does, within the noise of a reading.** The table gives the mean absolute gap a filing. Each driver is the mean over the three stories, weighted by probability. `v2` is no farther from `v1` than the second `v1` pass is: no difference between the two gaps has a t-statistic beyond ±1.7, clustered by company.

| Reading | Mean, `v1` | Gap, `v2` to `v1` | Gap, second `v1` to `v1` | Mean change, `v2` less `v1` (t) |
| --- | ---: | ---: | ---: | ---: |
| Probability of bear | 0.155 | 0.042 | 0.043 | −0.008 (−2.4) |
| Probability of base | 0.551 | 0.066 | 0.070 | +0.011 (+1.7) |
| Probability of bull | 0.294 | 0.057 | 0.067 | −0.004 (−0.6) |
| Revenue growth | 0.0650 | 0.0108 | 0.0111 | +0.0008 (+0.8) |
| Operating margin | 0.222 | 0.013 | 0.012 | +0.001 (+0.5) |
| Sales to capital | 2.13 | 0.29 | 0.29 | −0.02 (−0.9) |
| Cost of capital | 0.0816 | 0.0032 | 0.0031 | −0.0006 (−2.0) |
| Probability of failure | 0.025 | 0.011 | 0.011 | +0.000 (+0.3) |

- **A small shift is possible.** The bear probability is 0.008 lower with `v2`. With eight readings compared, one or two t-statistics near 2 can come from chance, and the second `v1` pass has one too (revenue growth, +2.4).
- **Limits:** the planted texts are three wordings at one place in a filing, so the test doesn't show that `v2` stops every such text. `validate_stories` still refuses a reply outside the schema and the bounds.

## Change of model to DeepSeek (#4359)

The maintainer asked to remove the direct Anthropic API calls (#4359). The unit reads filings with `deepseek-flash` (`provider: deepseek`) through DeepSeek's chat completions API. This change kept the prompt (`v1`). As in #2872, the unit keeps its name and states the change of model.

- **The model:** on 2026-12-26, DeepSeek's docs say that `deepseek-flash` is served by DeepSeek-V4.1-Flash-1214, released on `2026-12-14` (api-docs.deepseek.com, *Models & Pricing* and *Change Log*). DeepSeek gives no dated snapshot id: the alias moved to a new version in place on 2026-10-17 and on 2026-12-14. Each artifact records the model id that the API returns. If DeepSeek moves the alias again, the readings after the move come from another model, and the spec needs a new `released` date and a new trial.
- **The readings:** DeepSeek's readings are new series (`<CIK>.deepseek-flash.v1`) and a new folder on the Volume (`narratives/deepseek-flash/v1/`). The Haiku and Muse readings stay where they are, and nothing overwrites them.
- **The request:** DeepSeek's JSON Output gives valid JSON but does not enforce a schema. So the request sends a fixed format instruction with the JSON Schema after the frozen prompt, and the pipeline checks each field of the reply. Each artifact records the hash of that instruction. The thinking effort is pinned at `high`.
- **O10:** clean evidence for the DeepSeek readings starts at `2026-12-14`.
- **The refill:** on 2026-12-26, `deepseek-flash` read the same 191 filings that Haiku read, for the 20 companies, with no failed reading. Each artifact records `deepseek-flash` as the requested and the returned model. The readings and the series are on the Volume. The result of 2026-12-26 below is from these readings.

## Change of model at the deadline (#2872)

The unit first read filings with `muse-spark-1.3-contributor` (`provider: muse`, released `2026-09-02`). That model was deprecated on `2026-12-16`, so the unit changed to `claude-haiku-5-5` before that date. The maintainer chose to keep one strategy with a stated change of model, not a new revision (#2872, option b).

- **The record:** the live paper trade before the change used Muse readings. From the change on, it uses Haiku readings. The paper record is one record across the change.
- **The readings:** a new model is a new reading. Haiku's readings are new series (`<CIK>.claude-haiku-5-5.v1`) and a new folder on the Volume (`narratives/claude-haiku-5-5/v1/`). The Muse readings stay under `narratives/muse-spark-1.3-contributor/v1/`, and nothing overwrites them.
- **O10:** clean evidence for the Haiku readings starts at its release on `2026-10-07`. The paper trade's days before the change are evidence for Muse, not for Haiku.
- **The prompt:** the prompt is the same (`v1`), so the change tests only the model.

## The rule and pre-registered trial choices

- **Universe:** 20 non-financial S&P 100 stocks across six sectors (`AAPL`, `MSFT`, `AMZN`, `GOOGL`, `META`, `NVDA`, `ORCL`, `CRM`, `JNJ`, `LLY`, `UNH`, `PG`, `KO`, `PEP`, `WMT`, `COST`, `HD`, `CAT`, `CVX`, `NKE`). Banks and insurers are excluded because standard FCFF reinvestment is ill-defined for financial firms.
- **Language model and provenance (`#800`, `#2872`, `#4359`, `arXiv:2606.08285`):** `deepseek-flash` (`provider: deepseek`, DeepSeek-V4.1-Flash-1214, released `2026-12-14`, prompt `v2`, thinking effort `high`, JSON Output with the JSON Schema in the prompt). The API ignores a temperature in thinking mode, so a new call can differ from an earlier one, and the cached artifact is the record. Before #4359 the unit read with `claude-haiku-5-5` (`provider: anthropic`, released `2026-10-07`). Every immutable reading artifact on the Modal Volume records the exact prompt text, prompt SHA-256, requested and returned model id, filing SHA-256, base-year XBRL snapshot and all three stories.
- **Inputs revised only on filings (`#567`, `#568`, `#589`):** Each reading uses Item 1A (Risk Factors) and Item 7 (MD&A) of each 10-K from 2020 onward plus point-in-time `sec-xbrl` base-year numbers. Between 10-Ks, inputs stay fixed and revise only on 8-K Item 2.02 earnings announcements.
- **Fixed two-stage FCFF DCF (`open_familyoffice/rules/dcf.py`):** 10-year explicit horizon (`forecast_years = 10`, 5 high-growth years then linear fade to `terminal_growth = 0.025`), linear margin convergence from base-year operating margin to target `operating_margin`, reinvestment `max(0, ΔRevenue) / sales_to_capital`, mature terminal reinvestment `terminal_growth / cost_of_capital`, equity bridge (`+ cash + short_term_investments − debt − preferred − minority`) scaled by `1 − failure_prob` and divided by diluted shares.
- **Three stories:** Each reading states `bear`, `base` and `bull` narratives with probabilities summing to 1. The intrinsic value per share is the probability-weighted expected DCF value across all three stories.
- **Signal and sizing:** Weekly rebalance holding up to `top_holdings = 5` stocks in equal shares where `value > 0` and `1 - price / value >= 0.15`, parking idle cash in three-month Treasury bills (`DTB3`).
- **Trial choices (`#7`):** Every DCF parameter and `model.prompt_version` is hashed in the strategy fingerprint. Any prompt revision or parameter change is a new recorded trial.

## Backtest result

**Rerun, 2026-12-27 (#4537): `deepseek-flash` readings with prompt `v2`, still rejected.** Only the prompt changed. `uv run python scripts/backtest.py narrative-dcf-sp100 --verbose`, from 2020-02-04 to 2026-12-24 (1,733 periods): **`rejected`**.

| Metric | `v2`, net | `v1`, net | Second `v1` pass, net | Buy and hold | 1/N |
| --- | ---: | ---: | ---: | ---: | ---: |
| Total | +58.2% | +91.7% | +90.4% | +301.4% | — |
| A year | +6.9% | +9.9% | +9.8% | +22.4% | +17.4% |
| Volatility | 31.8% | 28.0% | 27.1% | 23.3% | — |
| Sharpe ratio | +0.27 | +0.37 | +0.37 | +1.00 | +0.93 |
| Sortino ratio | +0.40 | +0.55 | +0.56 | +1.45 | — |
| Max drawdown | −52.2% | −55.7% | −47.2% | −27.4% | −27.6% |
| Time in market | 27.7% | 25.4% | 22.6% | — | — |
| DSR | 0.762 | 0.832 | 0.836 | — | — |

- **Key metrics:** costs `1.2%` of capital, turnover `1.6%` a rebalance, mean gross exposure `27.7%`, capital efficiency `+31.7%`. The exposure-matched null puts it at the 79th percentile (p = `0.211`).
- **Checks:** failed `deflated Sharpe ratio` (`0.762 < 0.95`), `StepM` (does not reject zero alpha at a 10% FWER), `excess after costs and tax` (mean excess `−0.000480` a period) and `pool candidate` (in-market PSR `0.762 < 0.95`, null p `0.211`). The maximum drawdown is `52.2%`, over the cap of 50%, but `40.5%` vol-targeted to the benchmark, so that check passes.
- **Warnings:** `survivorship` (#3682), `tail exponent` (lower tail `1.53 ± 0.16`), `competitor` (excess over `SPY` `−0.000176` a period), `bad tick` and `data quality` on the Yahoo closes, and `after the source` (Sharpe `+0.36` against the benchmark's `+1.15` after 2017-02-23).
- **Trials:** the DSR counts one trial, because the unit kept its name. The rule has now been run on four sets of readings that counted (Muse, Haiku, DeepSeek with `v1` and with `v2`), and on the control. A count of them all would lower the DSR, and it fails already.
- **Reading:** the Sharpe ratio is 0.10 lower than with `v1`. One backtest a pass can't say whether the prompt caused it. The rule holds at most five stocks over a threshold of 15% upside, so small changes in a reading change what it holds. The second `v1` pass shows this: it has the same Sharpe ratio as the first, but a drawdown 8 points smaller. No set of readings makes the rule beat buy-and-hold.

**Rerun, 2026-12-26 (#4359): `deepseek-flash` readings, still rejected.** The rule, the parameters, the prompt (`v1`) and the 20 stocks are the same; only the model that reads the filings changed. `uv run python scripts/backtest.py narrative-dcf-sp100 --verbose`, from 2020-02-04 to 2026-12-24 (1,733 periods, 1 trial): **`rejected`**.

| Metric | Strategy, net | Buy and hold | 1/N |
| --- | ---: | ---: | ---: |
| Total | +91.7% | +301.4% | — |
| A year | +9.9% | +22.4% | +17.4% |
| Volatility | 28.0% | 23.3% | — |
| Sharpe ratio | +0.37 | +1.00 | +0.93 |
| Sortino ratio | +0.55 | +1.45 | — |
| Max drawdown | −55.7% | −27.4% | −27.6% |

- **Key metrics:** costs `1.3%` of capital, turnover `1.8%` a rebalance, mean gross exposure `25.4%`, time in market `25.4%`, capital efficiency `+40.9%`, DSR `0.832` (over 1 trial, against `0.95`).
- **Checks:** failed `deflated Sharpe ratio` (`0.832 < 0.95`), `StepM` (does not reject zero alpha at a 10% FWER), `excess after costs and tax` (mean excess `−0.000432` a period) and `pool candidate` (in-market PSR `0.832 < 0.95`, null p `0.057`). The maximum drawdown is `55.7%`, over the cap of 50%, but `48.3%` vol-targeted to the benchmark, so that check passes.
- **Warnings:** `survivorship` (#3682), `tail exponent` (lower tail `1.45 ± 0.16`), `competitor` (excess over `SPY` `−0.000128` a period), `bad tick` and `data quality` on the Yahoo closes, and `after the source` (Sharpe `+0.47` against the benchmark's `+1.15` after 2017-02-23).
- **Against the Haiku readings:** DeepSeek's readings find a 15% margin of safety less often. The rule is in the market `25%` of the time, against Haiku's `50%`, and its Sharpe ratio is lower (`+0.37` against `+0.55`). The three models read the same filings with the same prompt and give Sharpe ratios from `+0.31` (Muse) to `+0.55` (Haiku), all rejected. So the model changes the result by a large amount, but no model makes the rule beat buy-and-hold.
- **Reading:** as for Haiku, nearly the whole backtest falls before the model's release (`2026-12-14`), so the readings may have seen the outcomes (O10), and that bias favours the rule. It is rejected all the same.

**Rerun, 2026-12-12 (#2872): `claude-haiku-5-5` readings, still rejected.** The rule, the parameters, the prompt (`v1`) and the 20 stocks are the same; only the model that reads the filings changed. `uv run python scripts/backtest.py narrative-dcf-sp100 --verbose`, from 2020-02-04 to 2026-12-11 (1,724 periods, 1 trial): **`rejected`**.

| Metric | Strategy, net | Buy and hold | 1/N |
| --- | ---: | ---: | ---: |
| Total | +179.8% | +279.4% | — |
| A year | +16.2% | +21.5% | +16.8% |
| Volatility | 32.7% | 23.3% | — |
| Sharpe ratio | +0.55 | +0.97 | +0.90 |
| Sortino ratio | +0.83 | +1.41 | — |
| Max drawdown | −52.5% | −27.4% | −27.6% |

- **Key metrics:** costs `2.1%` of capital, turnover `3.3%` a rebalance, mean gross exposure `50.2%`, time in market `50.2%`, capital efficiency `+34.7%`, DSR `0.926` (over 1 trial, against `0.95`), beta `0.70` to buy-and-hold and `0.80` to the market (`0.67` down, `0.94` up). The exposure-matched null puts it at the 97.1th percentile (p = `0.030`).
- **Checks:** passed `look-ahead oracle`, `language model` (the O10 leakage warning), `position`, `risk-free rate`, `tax`, `regulated venues`, `crisis windows` (Covid crash only), `trading speed` (costs take 1% of the gross Sharpe ratio), `benchmark`, `competitor` (excess over `SPY` `+0.000087` a period) and `benchmark tickers`. Failed `deflated Sharpe ratio` (`0.926 < 0.95`), `StepM` (does not reject zero alpha at a 10% FWER), `excess after costs and tax` (`−0.000216` a period) and `pool candidate` (in-market PSR `0.926 < 0.95`).
- **Warnings:** `survivorship` (the 20 stocks were chosen after the run's start on 2020-02-04, #3682), `tail exponent` (lower tail `2.47 ± 0.27`), `bad tick` and `data quality` on the Yahoo closes, and `after the source` (Sharpe `+0.65` against the benchmark's `+1.12` after 2017-02-23).
- **The rerun for #3682:** it ends one trading day later, on 2026-12-15. The Sharpe ratio is `+0.60` and the DSR is `0.942`, still below `0.95`. The verdict stays rejected.
- **Against the Muse readings:** on the code of 2026-12-09, the Muse readings gave a Sharpe ratio of `+0.31`, `8.0%` a year and `32%` time in the market (the note below). Haiku's readings hold stocks more often (`50%`) and give a higher Sharpe ratio (`+0.55`), but the rule still trails buy-and-hold and 1/N, with about twice the drawdown. The two models read the same filings with the same prompt, so the gap between them is the size of the model's effect on this rule.
- **Reading:** this doesn't support the claim that dated 10-Ks, turned into Damodaran's DCF drivers by a language model, beat holding the same stocks. Nearly the whole backtest falls before Haiku's release on `2026-10-07`, so the readings may have seen the outcomes (O10), and the bias favours the rule. Even so, it is rejected. Only the live paper trade after the change of model can give clean evidence.

**Note, 2026-12-09 (#2363), Muse readings: rerun after #2385, now rejected, not a candidate.** The record above was made before #2385 put filed per-share values on the closes' split basis, and #2385 did not rerun this unit. On the code of 2026-12-09, the return a year is 8.0%, against 24.8%, and the Sharpe ratio is +0.31, against +0.70. Buy-and-hold has a Sharpe ratio of +0.85. The DSR is 0.790 over 1 trial, against 0.964. The time in the market falls from 89% to 32%, as `greenwald-epv-sp100`'s fell after #2385 (76% to 18%). So the earlier result probably read later splits early. The spread does not change the verdict: with no spread on these stocks, the rule is still rejected (Sharpe +0.31, [docs/analyses/spread-breakeven.md](../../docs/analyses/spread-breakeven.md)). The unit went back to `prelive` on 2026-12-23, because a rejected strategy that no live portfolio holds isn't paper traded (#3942). Its paper record stays, and no new readings are added to it. The numbers below are from the earlier Muse runs.

**Note, 2026-12-09 (#2302): rerun with quoted spreads, now a candidate, not rejected.** From 2013 on, each stock pays its quoted spread, about 2.5 bp for the median stock, and no longer an estimate from daily ranges (`registry/README.md`, *Universes*). Over the whole test, the costs are 3.3% of the starting capital, against 56.7% before. The Sharpe ratio is +0.70, against +0.63, and the return a year is 24.8%, against 21.8%. Buy-and-hold has a Sharpe ratio of +0.85. The DSR is 0.964 over 1 trial, against 0.949. The test now ends on 2026-12-08. The numbers below are from the earlier Muse runs.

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

These scores are from the `muse-spark-1.3-contributor` readings, before the change of model (#2872). The 120 historical 10-K outcomes all occurred before either model's release date and therefore leak under O10. Ongoing 10-K filings after `2026-10-07` will provide the first uncontaminated proper-scoring sample.

## Limits and caveats

- **Pre-release leakage (O10):** `claude-haiku-5-5` was released on `2026-10-07`, so nearly every backtest trading day and all scored historical 10-K revenue outcomes fall in the model's training window (`docs/soundness.md` O10, `docs/literature/real-time-versus-replay.md`). Clean evidence comes only from a paper trade after that date. The one here ran from 2026-12-04 to 2026-12-23 (#3942).
- **Survivorship bias:** Yahoo Finance omits delisted stocks, and these 20 tickers are current S&P 100 leaders. A screen that buys stocks far below estimated intrinsic value concentrates in companies facing distress, so missing failures flatter historical returns.
- **Admissible-model comparison:** Comparing against chronologically consistent checkpoints (`ChronoBERT` / `ChronoGPT`) and scramble tests are tracked separately in `#1973` and `#1970`.

**Note, 2027-01-01 (#5132): rerun with the debt and investments of companies that changed their tag, still rejected.** A valuation now takes no operating income, cash or investment from years ago. So a company such as Johnson & Johnson, whose operating income stops in 2014, has none. The return goes from +6.9% to +7.2% a year, the Sharpe ratio from +0.27 to +0.29 against 1/N's +0.93, and the DSR from 0.762 to 0.775. The model's readings are the same.
