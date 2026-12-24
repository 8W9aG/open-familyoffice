# Small-cap and emerging-market stocks at equal risk and a volatility target, measured hourly

## In brief

- **Claim:** weighting IWM and EEM by each one's own hourly volatility before the book's volatility target beats the two held, also after 2018.
- **Rule:** Each hour, hold IWM and EEM at 1/σ weights on 35 hourly bars, scaled to 12% volatility, at most 1, within a 25% buffer, else bills.
- **Result:** Sharpe +0.35 against 1/N's +0.30 from 2000 to 2026, with a drawdown of 32% against 60%; candidate.

## The claim

A book of IWM (US small companies) and EEM (emerging-market stocks) earns a higher Sharpe ratio than the same two ETFs bought and held in equal shares, and a smaller drawdown, when each hour it does two things. It weights each ETF by the inverse of its own volatility. Then it scales the book to a constant volatility. The volatility for both steps is measured on the last week of hourly bars. The claim must also hold after 2018, the span after the main source.

## Why this revision

This is a revision of `iwm-eem-vol-target-hourly`, a new trial in its family (`family: iwm-eem-vol-target-hourly`). That unit held IWM and EEM in equal shares and scaled only the whole book. It was a candidate: Sharpe +0.35 against 1/N's +0.30 from 2000 to 2026, with a drawdown of 30% against 60%. But it failed as its thesis was stated:

- After 2018, its Sharpe ratio was +0.33 against the benchmark's +0.38. The gain was only in the years before the source.
- The exposure null found no skill in the timing (p = 0.992). A fixed lower share did as well.
- Its write-up named one gap: "One book, not two. The harness scales the whole book to its target, so IWM and EEM are not scaled one by one. Harvey et al. scale each asset."

This revision addresses that gap, as far as the grammar lets it. With `weights: inverse_volatility`, the interpreter sizes each ETF by 1/σ of its own last 35 hourly changes. Then `target_volatility` scales the book. For two assets, this is close to the two-step scaling that Harvey et al. test on the 60/40 book: each asset to its own target, then the whole book. It is not the same. The sum of the 1/σ weights is fixed at the gross before the book step, so the scale of each asset comes from the book step only. Only one thing changes from the parent: `weights: equal` becomes `weights: inverse_volatility`. The window, target and buffer stay the same.

## The mechanism

Equity volatility rises after losses (the leverage effect), but the expected return does not rise with it. So a position that falls as volatility rises holds less equity when the return per unit of risk is low. The parent's book was equal in shares, so its risk was mostly that of the more volatile ETF at each time. When one market alone has a turbulent week, such as EEM in an emerging-market currency crisis or IWM in a US regional bank selloff, the book step cuts both ETFs. The inverse-volatility step cuts mainly the turbulent one, and keeps the calm one. So the timing acts on each market's own volatility, which is where the leverage effect occurs. That is the part of the timing that the exposure null could see as skill.

Harvey et al. (2018) report, for the 60/40 test, that scaling each asset raised the Sharpe ratio from 0.80 to 0.87, and scaling the portfolio too raised it to 0.90 (`docs/literature/impact-of-volatility-targeting.md`). The portfolio step "essentially adjusts for time variation in the correlation between different assets". The parent did only the portfolio step.

The ones who lose are holders who keep the same exposure to a market through its turbulent spells, and take the deeper losses at too little return for the risk.

## The sources

- **Main source:** Harvey, Hoyle, Korgaonkar, Rattray, Sargaison and Van Hemert (2018), "The impact of volatility targeting", *Journal of Portfolio Management*. Read in `docs/literature/impact-of-volatility-targeting.md`. Its data end in 2017 and it was published in 2018, so the span after 2018 is out of sample for it.
- **Moreira and Muir (2017)**, `docs/literature/volatility-managed-portfolios.md`, and the reply in `docs/literature/volatility-managed-portfolios-reply.md`, for the same mechanism scaled by variance.
- **The parent unit**, `iwm-eem-vol-target-hourly`, and its write-up, which named the gap that this revision addresses.

## What the dependency graph says

`docs/tickers/IWM.md` (section 4, `data_through` 2026-12-09) says that the latest build has no usable edge for IWM. EEM still has no ticker report. The rule uses no edge. It reads only each ETF's own past hourly prices. IWM's absolute daily returns are autocorrelated at 0.255, 0.265 and 0.184 at lags 1, 5 and 21, so its volatility clusters. The rule needs that condition, and now needs it for each ETF alone.

## The exact rule

- Tickers: IWM and EEM, on Alpha Vantage's hourly bars (`alpha-vantage-intraday`).
- Each hour, weight each ETF by 1/σ of its last 35 one-bar changes (`weights: inverse_volatility`), long only.
- Measure the book's volatility on its last 35 hourly bars (five sessions), as a figure a year. Scale the book down to 12% a year, never above a gross exposure of 1. Hold three-month Treasury bills with the rest.
- Keep a held position while its target is within 25% of it (`buffer: 0.25`).
- Parameters: `window: 35`, `target: 0.12`, `buffer: 0.25`, all from the parent, none fitted here.
- Benchmark: 1/N of IWM and EEM bought and held.
- Costs: the harness's model, with each ETF's quoted spread and UK tax.
- Trials: this is the second trial in the family, so the deflated Sharpe ratio counts two.

## The result expected, and what refutes it

Expected: a Sharpe ratio a little above the parent's +0.35, so about 0.05 to 0.1 above 1/N's, with a drawdown well below 1/N's. The test that matters is after 2018: the revision should keep a Sharpe ratio at or above the benchmark's there, which the parent did not.

Refuted if the net Sharpe ratio is at or below 1/N's over the whole span, or if the drawdown is not smaller. Also refuted if the Sharpe ratio after 2018 is at or below the benchmark's (the after-the-source check), or if the exposure null again finds no skill in the timing (p above 0.05). A higher Sharpe ratio that the deflated Sharpe ratio or StepM does not support is weak evidence, not a confirmation.

## The result

The harness ran the spec with `scripts/backtest.py iwm-eem-inverse-vol-target-hourly`, on 46,637 hourly bars from 2000-06-06 to 2026-12-17. The figures come from `backtests/iwm-eem-inverse-vol-target-hourly.json`. The parent's figures come from its own record, run again with this family.

| | This unit, after costs and before UK tax | The parent (equal weights) | 1/N of IWM and EEM | IWM and EEM bought and held |
| --- | ---: | ---: | ---: | ---: |
| Return a year | +5.9% | +5.8% | +6.4% | +7.1% |
| Volatility a year | 13.0% | 12.8% | — | 22.3% |
| Sharpe ratio | +0.35 | +0.35 | +0.30 | +0.33 |
| Largest drawdown | 32.1% | 29.5% | 60.3% | 62.2% |
| Sharpe ratio after 2017 | +0.27 | +0.34 | — | +0.39 |
| Exposure null p | 0.824 | 0.966 | — | — |

- Mean gross exposure is 75%, and the book is in the market on every bar. Costs total 13.2% of capital over 26 years, against the parent's 7.7%. The 1/σ weights move each hour, so the buffer holds back less of the trading. The costs still take only 3% of the Sharpe ratio before costs.
- **Verdict label: candidate.** The deflated Sharpe ratio is 0.966 against the level 0.95, over 2 trials. StepM does not reject a zero alpha. The check "excess after costs and tax" fails: on the harness's per-period scale, the unit's Sharpe ratio over bills is 0.007 a period below the benchmark's, which is worse than the parent's 0.005. So the label is candidate, not paper trade.
- **The timing.** Against buy and hold scaled to the same mean exposure, its excess is −0.000027 a period. In the exposure null, random exposures with the same mean beat it 82% of the time (p = 0.824). That is less bad than the parent's 0.966, but it is far from 0.05. The timing still shows no skill.
- **Factors.** Against the Fama–French five factors and momentum, its alpha is +0.002 ± 0.014, which is zero. Its market loading is 0.53 and its small-company loading 0.37, almost the same as the parent's.
- **After the source.** The split is at Harvey et al.'s sample end, 2017-12-31. Before it, the Sharpe ratio is +0.62 against the benchmark's +0.43 (30,867 periods). After it, it is +0.27 against +0.39 (15,770 periods). The gain before the source is a little larger than the parent's (+0.58), and the loss after it is larger too (the parent had +0.34 in its rerun).

**Did the thesis hold?** No. Over the whole span, the Sharpe ratio after costs is 0.05 above 1/N's and the drawdown is about half of 1/N's, which the thesis expected. But the thesis set the test after 2018 as the one that matters, and the revision fails it by more than the parent did: +0.27 against the benchmark's +0.39. The exposure null again finds no skill in the timing (p = 0.824, above 0.05). So both refutations in the thesis apply.

Scaling each ETF by its own volatility did not bring back the gain after 2018. It moved weight to IWM when EEM was turbulent and to EEM when IWM was, but that added turnover and no return after the source. The parent's gap ("one book, not two") does not explain its failure after 2018. The family's result now says this: on IWM and EEM, volatility targeting on a week of hourly bars gives a smaller drawdown through a lower mean exposure, and no timing gain after Harvey et al. published. That agrees with their warning against extending the effect beyond US large stocks.

## What it had to do without

- **Per-asset scaling, as the grammar allows it.** `weights: inverse_volatility` fixes the sum of the two weights before the book step, so each ETF is not scaled to its own target as in Harvey et al. The book step does all the scaling. A sizing field that scales each ticker to its own target, before the book step, would test their two-step rule exactly.
- **Alpha Vantage's hourly grid.** The regular session has seven bars a day, and the first one merges the open with the next half-hour. The volatility on 35 bars leaves out the overnight gap's own size inside the bar.
- **No EEM report.** EEM still has no `docs/tickers/EEM.md`, so the dependency graph's view of it was not read.

## Literature issues opened

None. Harvey et al. (2018), Moreira and Muir (2017) and the reply to Moreira and Muir already have pages in `docs/literature/`.
