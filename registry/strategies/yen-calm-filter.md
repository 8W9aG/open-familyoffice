# Long the dollar against the yen only while the VIX is calm

Draw `draw-1201223908`: an explore draw for a daily strategy in the fx market. This thesis was written before any test.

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

## What it did without

- **The carry.** The harness pays no interest on a currency position. A long USDJPY earned the dollar's rate over the yen's in most of the sample, which neither the rule nor the benchmark got. #1081 asks for it.
- **The paper.** Only the abstract and summaries of Ranaldo and Söderlind (2010) were read.
- **Regulated venues.** Yahoo's FX quotes are an interbank composite, not a regulated venue's prices.

## Literature issues opened

- Issue #1082: Ranaldo & Söderlind (2010), *Review of Finance*.
- Issue #1081, not literature: the harness pays no carry on a currency position.
