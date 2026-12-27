# Cyclical commodities while the VIX is calm

Draw `draw-1223151545`: an explore draw for a daily strategy in the commodities market. This thesis was written before any test.

## In brief

- **Claim:** agriculture, base metals and energy earn more for their risk while the VIX is calm than while it is high.
- **Rule:** each day, hold DBA, DBB and DBE in thirds while the 20-day mean VIX is below its 252-day median, else bills.
- **Result:** Sharpe +0.09 against the three funds' +0.08 from 2007 to 2026, with a drawdown of 41% against 72%; rejected.

## The claim

Agriculture, base metals and energy earn more for their risk while the VIX is calm than while it is high. So hold the three funds only while the VIX, smoothed over a month, is below its median of the past year. This earns a higher Sharpe ratio than the three funds held all the time.

## The mechanism

Since the middle of the 2000s, financial traders have held a large part of the long side of commodity futures. When the VIX rises, their own risk limits bind, and they sell. Hedgers must then take back risk that they wanted to pass on, so prices fall. The selling is spread over weeks, because a risk limit follows a trailing volatility and a fund's withdrawals come with a delay. A month's mean of the VIX marks those weeks. The holder who sells late in the stress loses to the rule.

The counter-argument is strong. The fall may come on the same days as the rise in the VIX. A smoothed VIX then steps out after the loss, and it stays out for the recovery. A higher risk should also pay a higher premium, so the days after a high VIX may be the best ones.

Gold and silver are left out. Gold is bought in stress, so the mechanism points the other way there, and `gold-vix-safe-haven` tests that.

## The sources

- **Cheng, Kirilenko and Xiong, "Convective Risk Flows in Commodity Futures Markets", *Review of Finance*.** This run was unattended, so the paper was not read. The mechanism above is the author's memory of its argument. The thesis gives no sample dates and the spec sets no `source`, because the dates could not be checked. #3960 asks for the review.
- **`yen-calm-filter-smoothed`**, for the signal. The rule takes its two windows unchanged. That unit is rejected, but its smoothed VIX cut the turnover of the raw one by four-fifths.

The whole span carries hindsight: the author knew in 2026 that commodities fell in the high-VIX months of 2008 and 2020.

## What the dependency graph says

None of the three funds has a ticker report. The build as of 2020-01-01 (`registry/graphs/suggested-edges.json`) lists no edge from `fred/VIXCLS` to `DBA`, `DBB` or `DBE`. That file holds only the edges that a draw may suggest, so it does not show that the graph found none. The edges that it does list into `DBB` (South African stocks, the Danish interbank rate) and into `DBE` (euro-area inflation) already have units. The thesis uses no edge.

## The exact rule

- **Universe:** `DBA`, `DBB` and `DBE` (Invesco DB Agriculture, Base Metals and Energy).
- **Signal:** `mean(series(fred.VIXCLS), smooth) < median(series(fred.VIXCLS), window)`, with `smooth: 20` and `window: 252` daily values. Each value is read as it was public then.
- **Position:** when the signal holds, a third of the book in each fund. Else three-month bills.
- **Rebalance:** daily.
- **Benchmark:** the three funds held in equal parts.
- No parameter was tuned, and no other window was tried.

## The result expected, and what refutes it

Expected: a Sharpe ratio above that of the three funds, with a smaller largest loss, and less than 3% of the book traded a day.

Refuted if the net Sharpe ratio is not above that of the three funds, or if the net mean excess over them is not above zero. The mechanism is also refuted if the funds' return in the calm days is no better than in random spells of the same length.

## The result

`uv run python scripts/backtest.py cyclical-commodities-vix-calm` ran one trial, on daily bars from 2007-01-09 to 2026-12-22 (5,021 periods). The record is `backtests/cyclical-commodities-vix-calm.json`.

| | The rule, net | The three funds held |
| --- | --- | --- |
| Return a year | +2.3% | +1.5% |
| Volatility | 10.9% | 17.4% |
| Sharpe ratio | +0.12 | +0.08 |
| Max drawdown | −39.7% | −72.5% |

**Verdict: `rejected`.** Three gating checks failed. The deflated Sharpe ratio is 0.704 against the level of 0.95, over 1 trial. StepM does not reject a zero alpha. After costs and tax, the monthly Sharpe ratio is 0.068 below that of the funds, and the mean excess over them is below zero.

The rule was in the market for 51% of the periods and traded 1.9% of the book a day. It switched 79 times. Costs took 33% of its Sharpe ratio before costs, just over the harness's limit of a third.

These spans are computed from the record's daily returns, before the tax in the gate:

| Span | The rule: Sharpe, return a year | The funds: Sharpe, return a year |
| --- | --- | --- |
| 2007 to 2009 | +0.79, +13.8% | +0.16, +2.6% |
| 2010 to 2019 | −0.25, −2.4% | −0.31, −4.6% |
| 2020 to 2026 | +0.21, +4.7% | +0.50, +10.3% |
| 2010 to 2026 | −0.06, +0.4% | +0.06, +1.3% |

**Did the thesis hold?** No. The Sharpe ratio is above that of the funds over the whole span, the largest loss is smaller and the turnover is under 3%, as expected. But the mean excess over the funds is not above zero after costs and tax, which the thesis named as a refutation. The test of the mechanism failed too: the return in the calm days is no better than in random spells of the same length (null p-value 0.39).

**The gain is one crash.** The rule was out from 2008-09-19 to 2009-04-24, while the funds lost 36.2%. From 2010 it has the lower Sharpe ratio. The later spells show why:

- **2020.** The rule stepped out on 2020-02-12, before the crash. It stayed out until 2020-12-01, and the funds gained 2.0% over that spell, so the exit saved nothing.
- **2021 to 2022.** It was out from 2021-12-06 to 2022-08-16, while the funds gained 17.0%. The VIX was high, but commodities rose.
- **2014.** It was in for two short spells of calm in the autumn, and lost 5.2% and 7.4% in them as oil fell.

The VIX measures stress in stocks. In this sample, a high VIX went with a lasting fall in commodities only in 2008.

## What the unit had to do without

- **The traders' positions.** The mechanism is about financial traders who sell, but the rule reads only the VIX. The registered CFTC reports cover single futures, not these three funds.
- **An earlier sample.** The test starts in 2007, so it has one crash like that of 2008.
- **The paper.** It was not read, so its dates could not split the sample.

No other dataset is recorded as wanted. A longer history would not mend a rule that has lost to its benchmark since 2010.

## Literature

The issue #3960 asks for a review of Cheng, Kirilenko and Xiong.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBA`, `DBB` and `DBE`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`). Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-23, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.05% | +2.20% |
| Sharpe ratio, net | +0.094 | +0.108 |
| Maximum drawdown | -40.5% | -40.5% |
| Costs, of capital | 43.0% | 38.8% |
| Deflated Sharpe ratio | 0.663 | 0.686 |

The verdict does not change.
