## In brief

- **Claim:** Silver and crude oil earn their return while US stocks are calm, and gold holds its value while they are turbulent.
- **Rule:** Each hour, hold GLD while SPY's volatility over a week is well above its volatility over a year, else SLV and USO in equal parts.
- **Result:** Sharpe +0.33 against buy and hold's +0.30 from 2005 to 2026, with a drawdown of 72% against 59%; rejected.

## The claim

Silver and crude oil earn their return while US stocks are calm, and gold holds its value while they are turbulent. So a book that holds SLV and USO in calm hours and GLD in turbulent hours earns a higher Sharpe ratio than GLD, SLV and USO bought and held. Hourly bars of SPY show the change from calm to turbulent within a week.

## Why this test

The draw (`draw-1223235857`) is an explore draw for commodities at the hourly horizon. Its suggested tickers include USO and SLV. The hourly commodity units so far trade a move, an hour of the day, an event or the book's own volatility. None of them rotates between commodities on the stock market's volatility.

Three daily units tested parts of this idea, and all three are rejected:

- `cyclical-commodities-vix-calm` holds agriculture, base metals and energy in calm markets, else bills. Its Sharpe ratio was +0.12 against +0.08.
- `gold-vix-safe-haven` holds gold after a rise in the VIX, else bills. Its Sharpe ratio was −0.03 against GLD's +0.49.
- `gold-vix-safe-haven-spy-rotation` rotates between SPY and gold. Its Sharpe ratio was +0.48 against SPY's +0.51.

I knew these results before I wrote this thesis. They make success unlikely. This unit differs in three ways. It is always in a commodity, so it doesn't give up gold's long rise for bills. It reads realised volatility from hourly bars, not the VIX. And it uses silver and crude oil. It revises none of those units, so it names no `family`.

## The mechanism

Demand for silver and crude oil depends on industry. Financial traders also hold them beside stocks. When stocks turn volatile, these traders reach their risk limits and sell every risky holding. A turbulent week tends to be followed by another, because volatility clusters. So the selling can last longer than the week that starts it.

Gold has little industrial demand, and some stock holders buy it in stress. In the switch, the book sells silver and oil to the traders who still hold them, and buys gold before the later buyers. The ones who lose are the traders who cut their risk late, at worse prices.

## The sources

No source states this rule, so the spec sets no `source`. These pages in `docs/literature/` bear on it:

- **Harvey et al. (2018)**, `impact-of-volatility-targeting.md`: scaling an asset by its own volatility raises the Sharpe ratio of stocks and credit, but not of commodities. This rule reads the stock market's volatility instead.
- **Gorton and Rouwenhorst (2006)**, `commodity-futures-facts.md`: a broad commodity index had a correlation of only 0.05 with stocks a month, and rose in the worst 5% of months for stocks. This is evidence against the thesis. Their data end in 2004, before the funds that this unit holds were listed.

## What the dependency graph says

`docs/tickers/GLD.md` (section 4, `data_through` 2026-12-10) says that the latest build has no usable edge into GLD, and that GLD's correlation with SPY is 0.075. SLV and USO have no report. The draw suggests edges from QQQ to SLV and from euro-area inflation to USO, in the build as of 2020-01-01. This rule uses neither. It uses no edge, and no idea from the GLD report.

## The exact rule

- **Tickers:** GLD, SLV and USO, on hourly bars from `alpha-vantage-intraday`. The rule reads SPY and never holds it.
- **The signal:** the standard deviation of SPY's last 35 hourly returns (five sessions of 7 bars), over that of its last 1,764 (252 sessions), less 1.
- **Turbulent:** the state starts when the signal is above 0.25. It ends when the signal is at or below 0, or when the last bar above 0.25 is 147 bars (21 sessions) old.
- **The book:** GLD at 100% while the state is turbulent. Otherwise SLV and USO at 50% each.
- **Parameters:** `short: 35`, `long: 1764`, `open: 0.25`, `close: 0`, `hold: 147`. The first is the week of `spy-vol-target-hourly`, and the others are a year, a month and round numbers. None is fitted, and no other value was tried.
- **Benchmark:** GLD, SLV and USO bought and held.

## The result expected, and what refutes it

Expected: a Sharpe ratio about equal to the benchmark's. USO lost most of its value over its life, partly from the cost of rolling its futures. A book that is often half in USO carries that loss in calm markets too.

The thesis is refuted if the net Sharpe ratio is at or below the benchmark's, or if the largest drawdown is not smaller.

## The result

I ran the spec with `scripts/backtest.py commodity-gold-rotation-spy-volatility-hourly`, on 37,125 hourly bars from 2005-11-17 to 2026-12-22. The figures come from `backtests/commodity-gold-rotation-spy-volatility-hourly.json`, and the returns are after costs.

| | This unit | The three bought and held | 1/N, reset each hour |
| --- | ---: | ---: | ---: |
| Return a year | +7.2% | +6.2% | +2.3% |
| Volatility a year | 23.5% | 22.2% | — |
| Sharpe ratio | +0.33 | +0.30 | +0.13 |
| Largest drawdown | 71.8% | 59.2% | 78.1% |

- **Verdict label: rejected.** The deflated Sharpe ratio is 0.936 against the level 0.95, over 1 trial. StepM does not reject a zero alpha. The largest drawdown is over the cap of 50%.
- **After costs and tax, it trails the benchmark.** Its monthly Sharpe ratio over bills is 0.10 below buy and hold's.
- **Costs.** They take 24% of the Sharpe ratio before costs. USO pays the range estimate, as the registry has no quoted spread for it. GLD and SLV pay that estimate too before 2024.
- **The timing is weak evidence.** In the exposure null, 13% of random exposures did at least as well (p = 0.130).
- **The drawdown** ran from April 2011 to December 2015. The unit lost 22.0% in 2013, 21.5% in 2014 and 38.9% in 2015, when buy and hold lost 28.6%, 14.3% and 14.5%. Stocks were often calm in those years while silver and oil fell.

**Did the thesis hold?** No. The thesis needed a higher Sharpe ratio and a smaller drawdown. The Sharpe ratio is 0.03 higher after costs, but not after tax. The drawdown is 12.6 points larger, which refutes the thesis.

## Where it failed

I split the bars by the rule's state after I saw the result. The returns are simple means a year of the ETFs' own hourly price changes, before costs, from April 2006. One standard error is in brackets.

| State | Share of bars | GLD | SLV and USO, half each | GLD less the pair |
| --- | ---: | ---: | ---: | ---: |
| Calm | 77% | +7.2% (4.2) | +11.2% (6.3) | −4.0% (5.0) |
| Turbulent | 23% | +17.1% (9.9) | −13.5% (15.7) | +30.6% (13.4) |

- **The turbulent half of the claim has some support.** Gold beat the pair by 2.3 standard errors. Most of that came from USO, which lost 31% a year in those bars.
- **The calm half has none.** The pair's lead over gold is smaller than its standard error. Its Sharpe ratio in calm bars was about 0.45, against gold's 0.43. So the rule took more risk in calm markets for no better return per unit of risk.

This split is hindsight, not a test. A rule built on it, such as one that sells only USO in turbulent weeks, is a new trial in this unit's family.

## What it had to do without

- **SLV and USO before 2006.** Both listed in 2006. Until then, the unit held bills in calm markets, while buy and hold held GLD.
- **Quoted spreads.** The `wanted` entry in the spec asks for USO's.
- **Bars at night.** The ETFs trade in the US session only, so the rule sees a shock from the night at the first bar of the day.

## Literature issues opened

None. Both sources have pages in `docs/literature/`. Issue #1079 already asks for a review of Baur and Lucey (2010), on gold as a safe haven.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 9.13 bp. The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). The new run ends on 2026-12-23, not 2026-12-22: both are as of the same time, but the earlier run's local prices lacked the last days.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +7.06% | +7.17% |
| Sharpe ratio, net | +0.328 | +0.333 |
| Maximum drawdown | -71.8% | -71.8% |
| Costs, of capital | 96.7% | 90.0% |
| Deflated Sharpe ratio | 0.934 | 0.937 |

The verdict does not change.
