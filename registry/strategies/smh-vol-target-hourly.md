# Semiconductor stocks at a volatility target, measured hourly

Draw `draw-1218022444`: an explore draw for an hourly strategy in the equities market. This thesis was written before any test.

## In brief

- **Claim:** SMH scaled each hour to a constant volatility, measured on a week of hourly bars, earns a higher Sharpe ratio than SMH held.
- **Rule:** Each hour, hold SMH at the share that gives 12% volatility on 35 hourly bars, at most 1, kept within a 25% buffer, else bills.
- **Result:** Sharpe +0.45 against SMH's +0.40 from 2000 to 2026, with a drawdown of 30% against 85%; candidate.

## The claim

The VanEck Semiconductor ETF (SMH), scaled each hour to a constant volatility measured on its last week of hourly bars, earns a higher Sharpe ratio than SMH bought and held. It also has a smaller drawdown, and the gain holds after Harvey et al.'s sample end.

## Why this test

`spy-vol-target-hourly` applies this rule to SPY and is a candidate (Sharpe +0.46 against SPY's +0.40, 2000 to 2026). `iwm-eem-vol-target-hourly` applies the same rule to US small companies and emerging markets. It gained over the whole span, but not after 2018. Harvey et al. (2018) find the gain for equities only in US large stocks and S&P 500 futures, and they warn against extending it to other assets. SMH holds US large companies, like SPY, but from one industry with about twice SPY's volatility and deep selloffs (2000 to 2002, 2008, 2022). So it tests whether the gain extends from the US market to a volatile US industry, with no change to the rule. The draw suggests SMH first. SMH has hourly bars back to 2000 (`alpha-vantage-intraday`), and no hourly strategy scales it by volatility yet. It is not a revision of `spy-vol-target-hourly`: it applies the same rule to another ticker, as `iwm-eem-vol-target-hourly` did, so it is a separate unit with no `family`.

## The mechanism

Equity volatility rises after losses (the leverage effect), but the expected return does not rise with it. So a position that falls as volatility rises holds less equity in the spells when the return per unit of risk is low. Harvey et al. say that this works like momentum. Semiconductor stocks are cyclical and their selloffs are long: SMH's predecessor fell by more than 80% from 2000 to 2002. If the leverage effect is general to US large companies, an industry with large swings in volatility shows it at least as strongly as the market. A week of hourly bars sees a selloff within a day or two, earlier than a daily window does.

The ones who lose are holders who keep the same exposure through turbulent spells and take the deeper losses.

## The sources

- **Main source:** Harvey, Hoyle, Korgaonkar, Rattray, Sargaison and Van Hemert (2018), "The impact of volatility targeting", *Journal of Portfolio Management*. Read in `docs/literature/impact-of-volatility-targeting.md`. Its data end in 2017 and it was published in 2018, so the span after 2017 is out of sample for it.
- **Moreira and Muir (2017)**, `docs/literature/volatility-managed-portfolios.md`, and the reply by Cederburg et al. in `docs/literature/volatility-managed-portfolios-reply.md`, which finds that the gain mostly fails in real time.
- **The repo's own results**, `spy-vol-target-hourly` and `iwm-eem-vol-target-hourly`, from which the window, target and buffer are taken unchanged.

## What the dependency graph says

SMH has no ticker report (`docs/tickers/SMH.md` does not exist), so section 4 could not be read. The draw suggests one edge into SMH from the build as of 2020-01-01: Denmark's three-month interbank rate (`fred/IR3TIB01DKM156N`) at a lag of four months, with a negative sign, on monthly data. The rule does not use it. It reads only SMH's own past hourly prices, and a monthly edge says nothing about hourly volatility.

## The exact rule

- Ticker: SMH, on Alpha Vantage's hourly bars (`alpha-vantage-intraday`).
- Each hour, measure SMH's volatility on its last 35 hourly bars (five sessions), as a figure a year.
- Hold SMH at the share that gives a 12% volatility a year, never above 1. Hold three-month Treasury bills with the rest.
- Keep a held position while its target is within 25% of it (`buffer: 0.25`), so the rule trades only when the volatility moves by more than that.
- Parameters: `window: 35`, `target: 0.12`, `buffer: 0.25`, all taken from `spy-vol-target-hourly`, none fitted here. SMH's volatility is near 30% a year, so the mean share will be near 40 to 50%.
- Benchmark: SMH bought and held.
- Costs: the harness's model. SMH has no quoted spread in the registry, so the harness uses its estimate from the hourly bars' range, and UK tax.

## The result expected, and what refutes it

Expected: a Sharpe ratio about 0.05 to 0.1 above SMH's, as for SPY and as Harvey et al. find for equities, with a drawdown well below SMH's. The return a year will be below SMH's, since the mean share is under one half.

Refuted if the net Sharpe ratio is at or below SMH's, or if the drawdown is not smaller. Also refuted if the gain is gone in the span after 2017 (the after-the-source check). A higher Sharpe ratio that the deflated Sharpe ratio, StepM or the exposure null does not support is weak evidence, not a confirmation: a fixed lower share in SMH could give the same drawdown.

## The result

The harness ran the spec with `scripts/backtest.py smh-vol-target-hourly`, on 46,559 hourly bars from 2000-06-12 to 2026-12-17. The figures come from `backtests/smh-vol-target-hourly.json`.

| | This unit, after costs and before UK tax | SMH bought and held |
| --- | ---: | ---: |
| Return a year | +7.3% | +10.1% |
| Volatility a year | 13.5% | 34.1% |
| Sharpe ratio | +0.45 | +0.40 |
| Largest drawdown | 30.0% | 85.2% |

- Mean gross exposure is 52%, and the book is in the market on every bar. Costs total 42.6% of capital over 26 years. SMH has no quoted spread in the registry, so the harness estimates the spread from the hourly bars' range, which is large. The buffer keeps the trading low.
- **Verdict label: candidate.** The deflated Sharpe ratio is 0.989 against the level 0.95, over 1 trial. StepM does not reject a zero alpha. The check "excess after costs and tax" fails: on the harness's per-period scale, the unit's Sharpe ratio over bills is 0.009 a period below the benchmark's. Those two checks fail, so the label is candidate, not paper trade.
- **The timing adds nothing over a fixed share.** Against SMH held at the same mean exposure, its excess is −0.00003 a period. In the exposure null, random exposures with the same mean beat it 74% of the time (p = 0.743). So the gain in the Sharpe ratio comes from holding about half of a volatile ETF and bills with the rest, not from the hours in which it held less.
- **Factors.** Against the Fama–French five factors and momentum, its alpha is +0.032 ± 0.019, under two standard errors. Its market loading is 0.47, with small negative loadings on value (−0.17) and profitability (−0.18).
- **After the source.** The split is at Harvey et al.'s sample end, 2017-12-31. Before it, the Sharpe ratio is +0.34 against SMH's +0.21 (30,800 periods). After it, it is +1.04 against +0.94 (15,759 periods). The gain in the Sharpe ratio holds in both halves, by about 0.1.

**Did the thesis hold?** In part. The Sharpe ratio after costs is 0.05 above SMH's over the whole span and about 0.1 above it in each half, and the drawdown is about a third of SMH's. That is what the thesis expected, and unlike `iwm-eem-vol-target-hourly`, the gain did not end after 2018. But the thesis also said that a gain that the exposure null does not support is weak evidence, and the null does not support it: a fixed share near one half, held with bills, does about as well. Most of the drawdown result comes from the lower mean share, which the 2000 to 2002 fall of SMH makes large. So the result agrees with `spy-vol-target-hourly` in sign and size, but it does not show that the hourly timing has skill.

## What it had to do without

- **SMH's quoted spread.** The registry has none for SMH, so the harness estimates it from the hourly range. That cost is probably too high, at 42.6% of capital over the span. A published spread would lower it and raise the net Sharpe ratio a little. It would not change the exposure null.
- **Alpha Vantage's hourly grid.** The regular session has seven bars a day, and the first one merges the open with the next half-hour. The volatility on 35 bars leaves out the overnight gap's own size inside the bar.
- **No SMH report.** SMH has no `docs/tickers/SMH.md`, so the dependency graph's view of it was not read beyond the draw's suggested edge.

## Literature issues opened

None. Harvey et al. (2018), Moreira and Muir (2017) and the reply to Moreira and Muir already have pages in `docs/literature/`.
