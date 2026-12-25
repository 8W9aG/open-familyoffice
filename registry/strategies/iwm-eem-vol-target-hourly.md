# Small-cap and emerging-market stocks at a volatility target, measured hourly

## In brief

- **Claim:** IWM and EEM scaled each hour to a constant volatility, measured on a week of hourly bars, earn a higher Sharpe ratio than the two held.
- **Rule:** Each hour, hold IWM and EEM equally at the share that gives 12% volatility on 35 hourly bars, at most 1, kept within a 25% buffer, else bills.
- **Result:** Sharpe +0.35 against 1/N's +0.30 from 2000 to 2026, with a drawdown of 30% against 60%; candidate.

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

## The result

The harness ran the spec with `scripts/backtest.py iwm-eem-vol-target-hourly`, on 46,616 hourly bars from 2000-06-06 to 2026-12-14. The figures come from `backtests/iwm-eem-vol-target-hourly.json`.

| | This unit, after costs and before UK tax | 1/N of IWM and EEM | IWM and EEM bought and held |
| --- | ---: | ---: | ---: |
| Return a year | +5.8% | +6.3% | +7.0% |
| Volatility a year | 12.8% | — | 22.3% |
| Sharpe ratio | +0.35 | +0.30 | +0.33 |
| Largest drawdown | 29.5% | 60.3% | 62.2% |

- Mean gross exposure is 72%, and the book is in the market on almost every bar. Costs total 7.7% of capital over 26 years, at IWM's 1 bp and EEM's 2 bp spreads. The buffer keeps the trading low.
- **Verdict label: candidate.** The deflated Sharpe ratio is 0.965 against the level 0.95, over 1 trial. StepM does not reject a zero alpha. The check "excess after costs and tax" fails: on the harness's per-period scale, the unit's Sharpe ratio over bills is 0.005 a period below the benchmark's. Those two checks fail, so the label is candidate, not paper trade.
- **The timing adds nothing over a fixed share.** Against buy and hold scaled to the same mean exposure, its excess is −0.00002 a period. In the exposure null, random exposures with the same mean beat it 99% of the time (p = 0.992). So the gain in the Sharpe ratio comes from holding less of a volatile book, not from the hours it chose to hold less.
- **Factors.** Against the Fama–French five factors and momentum, its alpha is +0.002 ± 0.014, which is zero. Its market loading is 0.52 and its small-company loading 0.37.
- **After the source.** The split is at Harvey et al.'s sample end, 2017-12-31. Before it, the Sharpe ratio is +0.58 against the benchmark's +0.43 (30,867 periods). After it, it is +0.33 against +0.38 (15,749 periods). The gain is in the years before the source only. After 2018, the unit's Sharpe ratio is below the benchmark's.

**Did the thesis hold?** No, as stated. Over the whole span, the Sharpe ratio after costs is 0.05 above 1/N's, and the drawdown is half of 1/N's. That is the size of gain that the thesis expected. But the thesis set two more tests, and the unit fails one of them: after 2018 the gain is gone, so the after-the-source check refutes it. The harness's own excess check also fails, and the exposure null shows no skill in the timing. The drawdown result holds in both halves. It is what any book with a lower share in IWM and EEM would show, and the exposure null says that a fixed lower share does as well.

This differs from `spy-vol-target-hourly`, where the gain held after 2018. Harvey et al. warn against extending the effect beyond the assets that they test. On this evidence, their warning applies to US small companies and emerging markets together, at least after 2018. The two ETFs are tested together, so this test does not tell which of them loses the gain.

## What it had to do without

- **One book, not two.** The harness scales the whole book to its target, so IWM and EEM are not scaled one by one. Harvey et al. scale each asset. A test of each ETF alone would tell whether one of them carries the gain before 2018.
- **Alpha Vantage's hourly grid.** The regular session has seven bars a day, and the first one merges the open with the next half-hour. The volatility on 35 bars leaves out the overnight gap's own size inside the bar.
- **No EEM report.** EEM has no `docs/tickers/EEM.md`, so the dependency graph's view of it was not read.

## Literature issues opened

None. Harvey et al. (2018), Moreira and Muir (2017) and the reply to Moreira and Muir already have pages in `docs/literature/`.
