# Treasury futures when yields are higher than five years ago

Draw `draw-1202124044`: an explore draw for a quarterly strategy in the futures market. This thesis was written before any test.

## In brief

- **Claim:** Treasury futures earn more when yields are higher than five years ago, so hold them then.
- **Rule:** Each quarter, hold ZN and ZB in equal shares while the 10-year yield is above its value 1260 days ago, else bills.
- **Result:** Sharpe -0.04 against the benchmark's +0.21 from 2000 to 2026, with a drawdown of 17% against 30%; rejected.

## The claim

Bonds are cheap when their yield has risen a long way, and cheap assets earn more. So at the start of each quarter, hold 10-year and 30-year Treasury note and bond futures (ZN and ZB) in equal shares while the 10-year Treasury yield is higher than it was five years earlier, and bills otherwise. The book earns more per unit of risk than holding the two throughout.

## The mechanism

Yields mean-revert over long horizons: a long rise in yields overshoots as investors extrapolate inflation and rate hikes, then partly reverses, and the bonds bought after the rise gain. Asness, Moskowitz and Pedersen find a value premium in every asset class they study, correlated across them, and read it as pay for a common risk. The ones who lose are the sellers of bonds after a long rise in yields.

## The sources

- Asness, Moskowitz and Pedersen (2013), reviewed in `docs/literature/value-momentum-everywhere.md`. Their bond value measure is the five-year change in the 10-year yield. It is their weakest result: a Sharpe ratio of 0.07 for bond value, against 0.70 with the real yield and 1.10 with a composite, measures the review notes were chosen after the first one failed. This test uses the measure the paper states first.

## The exact rule

- Tickers: ZN and ZB, Yahoo's continuous front-month futures.
- Horizon: quarterly.
- Signal: hold while `difference(series(fred.DGS10), lag(series(fred.DGS10), window)) > $zero`, the 10-year yield's change over its last `window: 1260` daily values (about five years), with `zero: 0`.
- Sizing: equal shares of the two, long only, else bills. This is the time-series form of the signal, so it doesn't go short, unlike the paper's long-short across ten markets.
- Benchmark: the default, 1/N of the two held long.

## The result expected, and what refutes it

Expected: little. The paper's own bond value Sharpe ratio is 0.07, so the rule may match buy-and-hold or trail it.

Refuted if the net Sharpe ratio is at or below 1/N's, or the deflated Sharpe ratio is below the harness's level. Yahoo's continuous futures carry roll jumps (#464).

## The result

The test: `scripts/backtest.py treasury-value-5y`, on Yahoo's continuous ZN and ZB futures from 2000-09-22 to 2026-12-01 (6,586 periods), with the 10-year yield from FRED's vintages, idle cash at the three-month bill rate and UK tax. The five-year window needs data from before the first futures prices, so the first trade is 2007-07-03.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.674 against the level 0.95. StepM doesn't reject a zero alpha. The mean excess over 1/N after costs and tax is +0.000020 a period.

| Metric | Strategy, net | 1/N of the two, held long |
| --- | --- | --- |
| A year | +0.3% | −0.7% |
| Volatility | 4.3% | |
| Sharpe ratio | +0.09 | −0.05 |
| Max drawdown | −25.9% | −40.3% |

The book held the futures 29.2% of the time. Costs came to 9.3% of capital, 48% of the Sharpe ratio before costs.

**The thesis did not hold.** It named a net Sharpe ratio at or below 1/N's, or a DSR under the level, as refutations. The Sharpe ratio, 0.09, is a little above 1/N's −0.05, so that refutation doesn't apply, but the DSR is well under the level. The result matches the paper's own: its bond value measure had a Sharpe ratio of 0.07, and this one 0.09. Its drawdown was smaller than holding the futures, but it earned almost nothing. When it was in or out of the 2022 bond fall wasn't measured.

The record also counts seven years in bills before the first trade, from 2000 to 2007 (#1353), which flatters the volatility and the drawdown.

## What it did without

- **The paper's better measures.** The real yield, or a composite, which the review notes were chosen after this measure failed.
- **Adjusted futures.** The returns include Yahoo's roll jumps (#464).
- **A cross-section.** Two contracts on one country's curve, against the paper's ten government bond markets.

## Literature issues opened

None. Its source is reviewed already.
