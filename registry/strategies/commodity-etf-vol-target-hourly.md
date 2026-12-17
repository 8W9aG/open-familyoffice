## The claim

A book of GLD (gold), SLV (silver) and USO (front-month WTI crude oil futures), held in equal shares and scaled each hour to a constant volatility measured on its last week of hourly bars, earns a higher Sharpe ratio than the same three ETFs bought and held in equal shares. It also has a smaller drawdown.

## Why this test

The draw (`draw-1217024427`) is an explore draw for commodities at the hourly horizon. Its suggested tickers include USO and SLV. Every hourly commodity unit in the registry so far times the market by a signal: intraday momentum, shock reversal, the night, FOMC days, EIA reports, and lead-lag from another market. All of them are rejected. None of them sizes a commodity book by its own volatility. The same rule on SPY (`spy-vol-target-hourly`) and on IWM and EEM (`iwm-eem-vol-target-hourly`) is a candidate. On HYG (`hyg-vol-target-hourly`) it is rejected. So this unit applies that rule, unchanged, to the three commodity ETFs that have hourly bars back to 2006. It is not a revision of those units. It applies the same rule to other tickers, so it is a separate unit with no `family`.

## The mechanism

Equity volatility rises after losses, the leverage effect, and the expected return does not rise with it. A position that falls as volatility rises holds less in the spells when the return per unit of risk is low. Harvey et al. (2018) find that this raises the Sharpe ratio of equities and credit, but not of commodities. For commodities, they find that scaling cuts only the left tail and the volatility of volatility. So the main source predicts that this unit fails on the Sharpe ratio.

The case that it can still work rests on crude oil. Oil's largest losses came in spells of high volatility: the second half of 2008, late 2014 to early 2016, and March and April 2020, when USO lost most of its value. If oil's volatility rises after losses, as equity volatility does, then the scaled book holds less USO in those spells. A week of hourly bars sees such a spell within a day or two, earlier than the 20-day half-life of a daily estimate that Harvey et al. use. Gold works against the thesis: its volatility often rises when its price rises, so scaling cuts some of its gains.

The ones who lose are holders who keep the same exposure through turbulent spells and take the deeper losses.

## The sources

- **Main source:** Harvey, Hoyle, Korgaonkar, Rattray, Sargaison and Van Hemert (2018), "The impact of volatility targeting", *The Journal of Portfolio Management* 45(1). Read in `docs/literature/impact-of-volatility-targeting.md`. Its data end in 2017 and it was published in 2018, so the span after 2018 is out of sample for it. For commodities, it finds no gain in the Sharpe ratio from scaling.
- **Moreira and Muir (2017)**, `docs/literature/volatility-managed-portfolios.md`, and the reply by Cederburg et al., `docs/literature/volatility-managed-portfolios-reply.md`, for the same mechanism scaled by variance.
- **The repo's own results:** `spy-vol-target-hourly` and `iwm-eem-vol-target-hourly`, from which the window, target and buffer are taken unchanged.

## What the dependency graph says

`docs/tickers/GLD.md` (section 4, `data_through` 2026-12-10) says that the latest build has no usable edge into GLD. Its absolute daily returns are autocorrelated at 0.136, 0.170 and 0.142 at lags 1, 5 and 21, so its volatility clusters, but less than in equity funds. SLV and USO have no ticker report. The draw suggests the edge from EEM to SLV in the build as of 2020-01-01. `slv-follows-eem-hourly` tested it and is rejected. This rule uses no edge. It reads only each ETF's own past hourly prices.

## The exact rule

- Tickers: GLD, SLV and USO, on Alpha Vantage's hourly bars (`alpha-vantage-intraday`).
- Each hour, weight the three ETFs equally. Measure the book's volatility on its last 35 hourly bars (five sessions), as a figure a year.
- Scale the book to a 12% volatility a year, never above a gross exposure of 1. Hold three-month Treasury bills with the rest.
- Keep a held position while its target is within 25% of it (`buffer: 0.25`), so the rule trades only when the volatility moves by more than that.
- Parameters: `window: 35`, `target: 0.12`, `buffer: 0.25`, all taken from `spy-vol-target-hourly`, none fitted here.
- Benchmark: 1/N of GLD, SLV and USO bought and held.
- Costs: the harness's model, with GLD's 1 bp and SLV's 2 bp quoted spreads, and the range estimate for USO, which has no quoted spread in the registry.

## The result expected, and what refutes it

Expected, from Harvey et al.: a Sharpe ratio within about 0.05 of 1/N's, and a drawdown well below 1/N's. The book's volatility is above 12% most of the time, so its mean exposure is below 1. If crude oil has a leverage effect at the hourly scale, the Sharpe ratio is above 1/N's.

The claim is refuted if the net Sharpe ratio is at or below 1/N's, or if the drawdown is not smaller. It is also refuted if the gain is gone in the span after 2018 (the after-the-source check). A higher Sharpe ratio that the deflated Sharpe ratio or StepM does not support is weak evidence, not a confirmation.
