# Bitcoin and ether trend rule that waits a day before it sells into a crash, hourly

Draw `draw-1227143809`: a revise draw of `crypto-hourly-shock-rebound`. This thesis is committed before any test.

## In brief

- **Claim:** A trend rule on bitcoin and ether does better when it waits a day before it sells into an hourly crash, because the wait costs no extra trade.
- **Rule:** Hold each coin in a half sleeve while its recent buyers have a gain, and for at least 24 hours after a crash hour that hits an open position, else bills.
- **Result:** Sharpe +0.94 against buy and hold's +0.98 from 2015 to 2026, with a drawdown of 70% against 91%; rejected.

## The claim

The rebound after an hourly crash is real, but it is too small to pay for a round trip. It can still pay when it needs no round trip of its own. A slow trend rule on bitcoin and ether sells many of its positions in or just after a crash hour. If that sale waits until 24 hours after the crash, the rule sells at a better price and makes no extra trade. So the trend rule with the wait earns a higher Sharpe ratio after costs than the same trend rule without it.

## What failed in the unit that this revises

`crypto-hourly-shock-rebound` bought a coin for the 24 hours after an hourly return below −4 standard deviations. It lost almost everything to costs. Its write-up measured the return after a crash hour before costs: over the next 24 hours, +0.58% for BTC-USD (t 2.2) and +1.45% for ETH-USD (t 3.3). A round trip pays 1.8% in taker fees at Coinbase's Intro tier, and the spread on top.

The family's three later trials kept a round trip for each crash and tried to make the crash pay for it: a deeper crash, a crash in an uptrend, and a longer hold. All were rejected. The last write-up said that another change to the hold or the filter is unlikely to help. This revision changes neither. It removes the round trip.

## The mechanism

- **Who sells in the crash hour.** Leveraged longs that a venue liquidates, and stop-loss orders. They don't choose the price, so it falls too far and recovers part of the fall in the next day.
- **What a trend rule does then.** It sells when the price falls through its line. A crash is a common way to fall through it. So the rule becomes one more forced seller, in the worst hour, and it also pays that hour's spread.
- **What the wait does.** The holder sells the same coins a day later, after the forced sellers are done. If the price comes back above the line in that day, the position may stay open, and the rule saves a round trip.
- **Who loses.** The forced sellers, whose discount the holder no longer gives away too.
- **Why it could fail.** A crash through a trend line can be news, and then the fall goes on. The wait then holds the coin through the worst day. This is the risk that the trend rule is meant to avoid.

## The sources

- Miralles-Quirós, J. L. and Miralles-Quirós, M. M. (2022), Intraday Bitcoin price shocks: when bad news is good news. *Journal of Applied Economics* 25(1), 1294–1313. The main source, as for the family. The first unit's thesis records its abstract: "clear evidence of overreaction after negative shocks", largest "between 6 and 24 hours after the event". Its full text wasn't read (#1790). It gives no sample end, so the spec uses the year of publication, 2022.
- Gârleanu, N. and Pedersen, L. H. (2013), `docs/literature/dynamic-trading-transaction-costs.md`. A trader who pays costs shouldn't trade each signal in full. A signal that is too weak to trade alone can still change when another trade is made.
- `crypto-holders-gain-hourly`, whose trend rule this unit takes unchanged.

**What is already known here.** I read the results of both parents before I wrote this. The trend rule has a net Sharpe ratio of +0.89 and is a `candidate`. So this unit's own Sharpe ratio and its deflated Sharpe ratio will mostly measure that trend rule, which was seen first. Only the gap between the two rules tests this thesis. The unit's `family` is the crash family, so its trial count leaves out the trend rule's own trial. That makes the deflated Sharpe ratio kinder than it should be.

## What the dependency graph says

`docs/tickers/` has no report on BTC-USD or ETH-USD. The thesis uses no edge from the graph.

## The exact rule

- **Tickers:** `BTC-USD` and `ETH-USD`, Coinbase Exchange's hourly bars. Horizon: hourly.
- **The trend rule, unchanged from `crypto-holders-gain-hourly`:** the signal is the close over the volume-weighted average price of the last `window: 2160` hours, less 1. A coin opens above `open: 0.05` and closes at or below `close: 0`, with `hold: 2160`.
- **A crash hour, unchanged from `crypto-hourly-shock-rebound`:** `ratio(return(price, 1), volatility(price, 720)) < −4`. The floor of 5% in the later members was there to pay the fees. No fee is at stake here, so it is left out.
- **The wait:** a coin is also held while any of its last `wait: 24` hours was a crash hour that began with the trend rule's position open. This is `mean(crash and lag(band, 1) > 0, 24) > 0`.
- The wait never opens a position in a coin that the trend rule didn't hold just before the crash. A second crash after the trend rule has closed doesn't make the wait longer.
- **Sizing:** half the book for each coin held, long only. The rest earns three-month bills.
- **Benchmark:** the default, the two coins held long.
- **Parameters:** each is a parent's value. None is tuned, and no other value is tried.

## The result expected, and what refutes it

**Expected:** no more trades than the trend rule, a slightly longer time in the market, and a net Sharpe ratio a few hundredths above the trend rule's. The change touches only the sales near a crash hour, so it can't be large.

**Refuted if any of these is true:**

- The net Sharpe ratio is not above that of `crypto-holders-gain-hourly` over the same hours.
- In the hours that only this rule holds a coin, the coin's mean return over bills is at or below zero.
- The rule makes more round trips than the trend rule.

**A check fixed now.** The write-up compares the two rules' hourly net returns over the same hours, and gives a 90% interval for the gap in Sharpe ratio from a paired bootstrap in blocks of 30 days. If the interval holds zero, the gap is not shown, whatever its sign. It also gives the gap from September 2015 on, because BTC-USD's hourly candles before 20 July 2015 are faulty (#4300).

## The result

The test: `scripts/backtest.py crypto-holders-gain-crash-wait-hourly`, on Coinbase Exchange's hourly bars from 2015-04-02 to 2026-12-27 (102,902 hours). Idle cash earns three-month bills. The returns, Sharpe ratios and drawdowns are net of costs and before UK tax. Only the verdict's excess and Sharpe gap over the benchmark are after UK tax.

A first run was stopped at a time limit of two hours, before it gave any result. The rule read its trend band 25 times at each bar, and each read summed the same bars again. #4551 fixed that in the harness and changed no value. The rule and its parameters are those of the thesis.

**Verdict label: rejected.**

| Check | Result |
| --- | --- |
| Deflated Sharpe ratio | fails: 0.319 against the level 0.95, over the family's 5 trials |
| StepM | fails: it doesn't reject a zero alpha at a family-wise error of 10% |
| Excess after costs and tax | fails: the monthly Sharpe ratio is 0.04 below the benchmark's (one-sided p 0.85) |
| Maximum drawdown | fails: 70.4%, over the cap of 50% |
| Trading speed | passes: costs take 32% of the Sharpe ratio before costs |

| Metric | This rule, net | Trend rule alone, net | Buy and hold |
| --- | --- | --- | --- |
| A year | +41.9% | +38.8% | +57.9% |
| Volatility | 50.1% | 49.8% | 77.7% |
| Sharpe ratio | +0.94 | +0.89 | +0.98 |
| Max drawdown | −70.4% | −73.4% | −90.7% |

The trend rule is `crypto-holders-gain-hourly`. Its record ends on 2026-12-23, four days earlier.

### Does the wait add anything?

This is the check that the thesis fixed. It compares the two records over the 102,802 hours that they share. Its Sharpe ratios are over the bills, so they are a little below those in the table.

| Span | With the wait | Without | Gap | 90% interval |
| --- | --- | --- | --- | --- |
| All | 0.907 | 0.864 | +0.042 | −0.017 to +0.108 |
| From September 2015 | 0.927 | 0.884 | +0.043 | −0.017 to +0.109 |
| From 2023 | 0.577 | 0.562 | +0.015 | −0.087 to +0.118 |

**The gap has the sign that the thesis expected, but it isn't shown.** Every interval holds zero. The two rules' hourly returns have a correlation of 0.994.

### The waits, before costs

This reads the same cached bars outside the harness. The copy of the trend rule makes 54 and 70 round trips, as in that rule's own write-up.

| Coin | Crash hours | With the position open | Waits | Mean return of a wait | Position kept open | Round trips |
| --- | --- | --- | --- | --- | --- | --- |
| BTC-USD | 498 | 250 | 19 | +0.27% (t 0.4) | 2 | 54 → 52 |
| ETH-USD | 409 | 190 | 19 | +1.55% (t 1.0) | 7 | 70 → 63 |

- **There are only 38 waits in eleven years.** Together they earned +0.91% each over bills (t 1.0), and 58% of them gained.
- **Two of them make most of that.** Without the best two, both in ether (19 May 2021 and 20 July 2017), the mean is +0.23%.
- **It has faded in ether.** From 2023 on, bitcoin's six waits earned +1.06% each and ether's six lost 0.74% each.
- **The wait also saves fees.** Nine round trips fewer, each on half the book at 1.8% in taker fees, are worth about 0.08 of the 0.27 in log return that the wait added. The 38 waits' own returns are worth about 0.17.

**After the source.** The record splits at the paper's year of publication, 2022. After it, over 34,960 hours, the Sharpe ratio was +0.72 against the benchmark's +0.55, but the mean excess was −0.001% an hour. This mostly measures the trend rule.

## Did the thesis hold?

**It wasn't refuted, and it wasn't shown.** None of the three refutations applies:

- The net Sharpe ratio is above the trend rule's.
- In the 665 hours that only this rule held a coin, the coin's mean return was +0.061% an hour over bills. It was above zero for each coin.
- The rule makes fewer round trips.

But the interval for the gap holds zero, so the thesis's own check says that the gap is not shown. With 38 waits, an effect of this size can't be told from luck. The unit is rejected, and it doesn't beat holding the coins.

**The deflated Sharpe ratio was not kinder, as I had expected.** I wrote that this family's count leaves out the trend rule's trial, so the test would be too easy. It was harder. The ratio also depends on how far apart the family's Sharpe ratios are, and the crash-buying members range down to −1.56. So nearly the same rule gets 0.319 here and 0.999 in a family of its own. Neither number is a fair test of the wait. The paired gap is.

**The family.** This is the family's fifth trial. The four earlier members' records were run again to count 5 trials, and their verdicts stay rejected. The rebound after a crash is best used as a reason not to trade, not as a reason to trade. Even so, it was worth only about 0.04 of a Sharpe ratio here, and that could be luck.

## What it did without

- **Enough crashes.** Two coins give 38 waits. The same wait on a trend rule over many markets would give a real test.
- **A measure of forced selling.** Funding rates, open interest and liquidations would separate a forced crash from news. `crypto-hourly-uptrend-crash-rebound` lists that dataset under `wanted`.
- **Quoted spreads.** The spread is estimated from each bar's range (#1175). The estimate is monthly and lagged, so it can't show the higher cost of a sale in the crash hour itself. That saving is part of the thesis, and this test doesn't see it.
- **Clean hourly prices in early 2015** (#4300). The gap from September 2015 on is the same.
- **The paper's full text** (#1790).

## Literature

Miralles-Quirós and Miralles-Quirós (2022) is #1790, already open. Gârleanu and Pedersen (2013) is reviewed in `docs/literature/`. This unit cites no new source, so it opens no literature issue.
