# Small-cap and emerging-market stocks at a volatility target, measured hourly

## The claim

A book of IWM (US small companies) and EEM (emerging-market stocks), scaled each hour to a constant volatility measured on its last week of hourly bars, earns a higher Sharpe ratio than the same two ETFs bought and held in equal shares. It also has a smaller drawdown.

## Why this test

`spy-vol-target-hourly` applies this rule to SPY and is a candidate (Sharpe +0.46 against SPY's +0.40, 2000 to 2026). Harvey et al. (2018) find the gain for equities only in US large stocks and S&P 500 futures. They warn that "it is a mistake to extrapolate this effect to other assets". This unit tests whether the gain holds for two other equity markets, with no change to the rule. It is not a revision of `spy-vol-target-hourly`: it does not change that unit's rule to fix something that failed. It applies the same rule to other tickers, so it is a separate unit with no `family`. The draw (`draw-1216004206`) is an explore draw for equities at the hourly horizon. IWM and EEM are the two equity ETFs, other than SPY and SPYD, that have hourly bars and a quoted spread in the registry. No hourly strategy sizes them by volatility yet.

## The mechanism

Equity volatility rises after losses (the leverage effect), but the expected return does not rise with it. So a position that falls as volatility rises holds less equity in the spells when the return per unit of risk is low. Harvey et al. say that this works like momentum. Small companies and emerging markets have higher volatility than SPY: IWM's is 23.8% a year (`docs/tickers/IWM.md`, section 4). Their selloffs are deep: IWM lost 58.6% from 2007 to 2009. If the leverage effect is general to equities, these two markets show it at least as strongly as SPY. A week of hourly bars sees a selloff within a day or two, earlier than a daily window does.

The ones who lose are holders who keep the same exposure through turbulent spells and take the deeper losses. If that exposure is mispriced, they also accept too little return for the risk.

## The sources

- **Main source:** Harvey, Hoyle, Korgaonkar, Rattray, Sargaison and Van Hemert (2018), "The impact of volatility targeting", *Journal of Portfolio Management*. Read in `docs/literature/impact-of-volatility-targeting.md`. Its data end in 2017 and it was published in 2018, so the span after 2018 is out of sample for it.
- **Moreira and Muir (2017)**, `docs/literature/volatility-managed-portfolios.md`, and the reply in `docs/literature/volatility-managed-portfolios-reply.md`, for the same mechanism scaled by variance.
- **The repo's own SPY result**, `spy-vol-target-hourly`, from which the window, target and buffer are taken unchanged.

## What the dependency graph says

`docs/tickers/IWM.md` (section 4, `data_through` 2026-12-09) says that the latest build has no usable edge for IWM. EEM has no ticker report. The rule uses no edge. It reads only each ETF's own past hourly prices. IWM's absolute daily returns are autocorrelated at 0.255, 0.265 and 0.184 at lags 1, 5 and 21 (section 4), so its volatility clusters. That is the condition that the rule needs.

## The exact rule

- Tickers: IWM and EEM, on Alpha Vantage's hourly bars (`alpha-vantage-intraday`).
- Each hour, weight the two ETFs equally. Measure the book's volatility on its last 35 hourly bars (five sessions), as a figure a year.
- Scale the book to a 12% volatility a year, never above a gross exposure of 1. Hold three-month Treasury bills with the rest.
- Keep a held position while its target is within 25% of it (`buffer: 0.25`), so the rule trades only when the volatility moves by more than that.
- Parameters: `window: 35`, `target: 0.12`, `buffer: 0.25`, all taken from `spy-vol-target-hourly`, none fitted here.
- Benchmark: 1/N of IWM and EEM bought and held.
- Costs: the harness's model, with each ETF's quoted spread (IWM 1 bp, EEM 2 bp) and UK tax.

## The result expected, and what refutes it

Expected: a Sharpe ratio about 0.05 to 0.1 above 1/N's, as for SPY and as Harvey et al. find, with a drawdown well below 1/N's. The book's volatility is above 12% most of the time, so its average exposure is below 1 and its return a year is below 1/N's.

Refuted if the net Sharpe ratio is at or below 1/N's, or if the drawdown is not smaller. Also refuted if the gain is gone in the span after 2018 (the after-the-source check). A higher Sharpe ratio that the deflated Sharpe ratio or StepM does not support is weak evidence, not a confirmation.
