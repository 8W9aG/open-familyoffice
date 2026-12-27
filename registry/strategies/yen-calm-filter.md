# Long the dollar against the yen only while the VIX is calm

Draw `draw-1201223908`: an explore draw for a daily strategy in the fx market. This thesis was written before any test.

## In brief

- **Claim:** The dollar rises against the yen when equity fear is low, so hold USDJPY only then.
- **Rule:** Each day, hold USDJPY while the VIX is below its 252-day median, else bills.
- **Result:** Sharpe +0.04 against USDJPY's +0.28 from 1996 to 2026, with a drawdown of 33% against 34%; rejected.

## The claim

The yen is a safe-haven currency: it rises against the dollar when risk rises. Volatility persists, so a high VIX today marks days on which the yen is more likely to keep rising. Hold USDJPY long each day while the VIX is below its median of the last 252 daily values, and hold bills otherwise. This earns a higher Sharpe ratio than holding USDJPY, with a smaller drawdown.

## The mechanism

Japanese investors hold large foreign assets, and carry traders borrow in yen to buy assets with higher yields. When risk rises, both bring money home and buy yen, and the dollar falls against it. Those flows come in bursts that last days to weeks, and the VIX is high through them. Holding the dollar only in calm markets steps aside from the yen's rallies. The ones who lose to it are carry traders who stay long through a high VIX and unwind late.

## The sources

- Ranaldo, A. and Söderlind, P. (2010). Safe haven currencies. *Review of Finance* 14(3), 385–407. <https://doi.org/10.1093/rof/rfq007>. Only its abstract and indexed summaries were read. On data from 1993 to 2008, the yen and the Swiss franc rise against the dollar when US stocks fall and FX volatility rises, over horizons from hours to days, and more so in crises. That is a relation in the same period, not a forecast.
- Menkhoff, Sarno, Schmeling and Schrimpf (2012), reviewed in `docs/literature/carry-fx-volatility.md`: carry losses come with rises in global FX volatility.

## The exact rule

- Ticker: `USDJPY`, Yahoo Finance's `USDJPY=X`.
- Horizon: daily.
- Signal: `series(fred.VIXCLS) < median(series(fred.VIXCLS), window)`, with `window: 252`. The VIX's own values only, so its window counts VIX days.
- Sizing: the whole book long USDJPY while the signal holds, else bills.
- Benchmark: the default, USDJPY bought and held.

The harness pays no interest on a currency position, so neither the rule nor the benchmark earns the dollar's rate over the yen's, which was positive in most of the sample. Holding USDJPY therefore earns only its spot move. The rule earns the bill rate when out, so the comparison favours the rule a little in years of high US rates.

## The result expected, and what refutes it

Expected: a Sharpe ratio above USDJPY bought and held, a smaller drawdown, and a mean gross exposure near 50%.

Refuted if the Sharpe ratio is at or below the benchmark's, or the mean excess over USDJPY after costs and tax is at or below zero, or the deflated Sharpe ratio is below the harness's level. The paper's relation is in the same period, so a filter that acts on yesterday's VIX may well show nothing.

## The result

The test: `scripts/backtest.py yen-calm-filter`, on Yahoo's `USDJPY=X` from 1996-11-01 to 2026-12-01 (7,801 periods), with the VIX from FRED's vintages, idle cash at the three-month bill rate, and UK tax.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.387 against the level 0.95, over 1 trial. StepM doesn't reject a zero alpha, and the mean excess over USDJPY after costs and tax is −0.000080 a period.

| Metric | Strategy, net | USDJPY bought and held |
| --- | --- | --- |
| Total | −11.0% | +40.8% |
| A year | −0.4% | +1.1% |
| Volatility | 5.0% | 11.6% |
| Sharpe ratio | −0.05 | +0.16 |
| Max drawdown | −35.1% | −48.6% |

Mean gross exposure was 29.6%, and turnover 4.4% a day. Costs over the run came to 77.4% of capital, and took more than all of the Sharpe ratio before costs (111%).

**The thesis did not hold.** Its Sharpe ratio is below the benchmark's, and its excess is negative, both stated refutations. Only the drawdown was smaller, as a book that is in bills two-thirds of the time would be. The VIX crosses its median often, so the rule trades often, and the yen's rallies in high-VIX spells weren't large enough to pay for it. The relation the paper finds is in the same period, and a filter on the last close didn't turn it into a forecast.

The exposure came out at 30%, not the 50% the thesis expected. The VIX was below its 252-day median on fewer of USDJPY's bars than a median implies. The cause wasn't checked. It may be the long spells of rising volatility, or the days where Yahoo's FX bars and FRED's VIX days don't match (957 expected FX days are missing).

### Rerun with the carry (#1081)

The harness now credits a held pair with its base rate less its quote rate, and a pair takes no capital, so the book's cash earns the bill rate on its notional. The rates are the OECD's 3-month interbank rates, read as known at the time. ALFRED's first vintage of them is 2013-06-04, so USDJPY earned no carry in 470 of its 2,308 held periods (#1130). The rerun is on the same data, to 2026-12-02 (7,802 periods).

**Verdict label: still rejected.** The deflated Sharpe ratio is 0.772 against the level 0.95. StepM doesn't reject a zero alpha, and the mean excess over USDJPY after costs and tax is −0.000100 a period.

| Metric | Strategy, net | USDJPY bought and held |
| --- | --- | --- |
| Total | +18.2% | +128.3% |
| A year | +0.6% | +2.8% |
| Volatility | 5.0% | 10.4% |
| Sharpe ratio | +0.14 | +0.32 |
| Max drawdown | −29.7% | −37.9% |

Costs came to 83.0% of capital. Both runs gained, most from the bill rate on the pair's notional. The benchmark holds USDJPY all the time, so it gained more, and the refutations still hold.

## What it did without

- **The carry before 2013.** #1081 added the carry, but no rate is known point in time before ALFRED's first vintage (#1130).
- **The paper.** Only the abstract and summaries of Ranaldo and Söderlind (2010) were read.
- **Regulated venues.** Yahoo's FX quotes are an interbank composite, not a regulated venue's prices.

## Literature issues opened

- Issue #1082: Ranaldo & Söderlind (2010), *Review of Finance*.
- Issue #1081, not literature: the harness pays no carry on a currency position.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.40% | +2.35% |
| Sharpe ratio, net | +0.046 | +0.040 |
| Maximum drawdown | -32.9% | -33.0% |
| Costs, of capital | 41.0% | 42.4% |
| Deflated Sharpe ratio | 0.341 | 0.325 |

The verdict does not change.
