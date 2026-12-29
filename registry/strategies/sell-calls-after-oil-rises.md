# Sell calls on stocks after oil rises, keep the upside after it falls

Draw `draw-1229154926`: an explore draw for a monthly strategy in the options market. This thesis is committed before any test.

## In brief

- **Claim:** Stocks return less in the month after oil rises, so that is the time to sell a call on them.
- **Rule:** Each month, hold `CBOE-BXMD` if WTI crude rose over its last 21 observations, else `SPY`.
- **Result:** Sharpe +0.53 against +0.55 for the two in equal shares from 1993 to 2026, with a drawdown of 51% against 51%; candidate.

## The claim

Always hold the S&P 500, and let last month's move in crude oil decide whether to sell a call on it. After oil rose, hold `CBOE-BXMD`, which sells a one-month 30-delta call each month. After it fell, hold `SPY`, with no call sold. This earns a higher net Sharpe ratio than the two held in equal shares.

## The mechanism

- **Oil forecasts stocks, with a minus sign.** Driesprong, Jacobsen and Maat (2008) report that a rise in the oil price goes with lower stock returns in the next month, in developed and emerging markets. They read it as slow investors: an oil move changes the costs and the demand of most firms, and stock prices take weeks to show it.
- **A sold call is the cheap way to act on it.** A call is worth little to its holder when the stock's expected return is low. So the seller gives up the least upside after oil rises, and still collects the premium. After oil falls, the expected return is higher, and the seller would sell a rally too cheaply.
- **Stocks are held in both states.** A rule that goes to bills on a weak signal gives up the equity premium for months. This one gives up only the part above the strike, and is paid for it.
- **Who is on the other side.** After a rise in oil, it is the buyer of the call, who pays the usual price for an upside that comes less often. The price of the call depends on volatility, and not on a forecast of the return.

Against it:

- **The cause of the oil move matters.** Kilian and Park (2009) find that oil and stocks rise together when world demand grows. A rise in oil is then good news, and the price alone can't tell the two apart.
- **The pattern was public in 2008.** Traders may have removed it since.
- **The same signal failed on another asset.** `nasdaq-futures-after-oil-falls` held Nasdaq-100 futures in the weeks after oil fell, and bills otherwise. It is rejected, with an edge before 2008 and none after.
- **Fear is dear after a fall in oil.** If oil and stocks fell together, option prices are high, and this rule then sells no call. It gives up the best premiums.
- **The gap between the two holdings is small.** A 30-delta call changes the return by a few points a year, so even a true signal may not show.

## The sources

- **Driesprong, G., Jacobsen, B. and Maat, B. (2008).** Striking Oil: Another Puzzle? *Journal of Financial Economics* 89(2), pp. 307–327. Reviewed in `docs/literature/striking-oil-equity-predictability.md`, from the abstract and summaries only. It was published in August 2008. The review gives no sample end, so the spec gives none.
- **Kilian, L. and Park, C. (2009).** The Impact of Oil Price Shocks on the U.S. Stock Market. Reviewed in `docs/literature/oil-shocks-stock-market.md`. It is the main case against the rule.
- **Israelov, R. and Nielsen, L. N. (2015).** Covered Calls Uncovered. Reviewed in `docs/literature/covered-calls-uncovered.md`. It splits a covered call into stocks, short volatility and a timing part that earns nothing.

No source tests this rule on options. That step is this draw's own.

**Hindsight.** I have read the results of the registry's units on Cboe indices, and the full write-up of `nasdaq-futures-after-oil-falls`. I know that oil fell with stocks in 2008 and 2020, and that both rebounded, which should help the rule in 2009 and in the spring of 2020. I know that oil rose in early 2022 before stocks fell. I have computed no value of this signal on these tickers.

## What the dependency graph says

`docs/tickers/DCOILWTICO.md` reports that the latest build finds no usable edge into or out of the series. `CBOE-BXMD` and `SPY` have no report. The build has no `CBOE-` ticker, and the draw suggests no edge. The thesis uses none, and it disagrees with the graph: it needs a link from oil to stocks that the graph did not find.

## The exact rule

- **Tickers:** `CBOE-BXMD` and `SPY`, always one of them at 100%.
- **Benchmark:** the two bought and held in equal shares, the harness's default.
- **Rebalance:** at the start of each month, on daily bars.
- **Signal:** the spot price of WTI crude (FRED `DCOILWTICO`, as known then) against its own value 21 observations earlier.
- **Rule:** when it is higher, `CBOE-BXMD`. Otherwise, `SPY`.
- **The delay:** the paper says that the link is stronger with a lag of several trading days. FRED publishes the spot price some days late, so the rule has a lag already, and I add no other.
- **Parameters:** `month: 21`, from the paper's monthly changes. `one`, `two`, `zero` and `holdings` only build the choice of ticker in the grammar. The rule compares two prices and takes no ratio, so the negative price of April 2020 does no harm. This draw will try no other value.
- **Costs:** the roll cost and the spread of `CBOE-BXMD`, and `SPY`'s spread.
- **Sample:** from 1993, when `SPY` starts.

## The result expected, and what refutes it

Expected: `CBOE-BXMD` in 50% to 60% of months, and about 6 switches a year. I expect a Sharpe ratio within 0.10 of that of equal shares. The label may still be `candidate`, because both holdings are stocks and stocks rose.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of the two in equal shares.
- In the months that the rule holds `CBOE-BXMD`, that index returned no more than `SPY` on average.
- In the months that the rule holds `SPY`, it returned no more than `CBOE-BXMD` on average.
- From 2009, after the paper, the net Sharpe ratio is at or below that of the two in equal shares.

## The test

`uv run python scripts/backtest.py sell-calls-after-oil-rises`, on 2026-12-29 UTC. It ran on daily values from 1993-02-02 to 2026-12-28 (8,534 periods, 407 months), with a monthly rebalance. It charges the roll and the spread of `CBOE-BXMD`, and `SPY`'s spread. It is one trial, in a family of its own. I changed nothing in the rule after the thesis. I added the `wanted` entries after the result, and ran the spec again so that the record matches the file. The thesis text named a parameter `half` that the rule never had. I corrected that before the first run that completed.

## The result

**Verdict: `candidate`, and the thesis is refuted by three of its four tests.** The label is not a sign of an edge. It rests on the deflated Sharpe ratio, 0.999 against the level 0.95 over one trial. That tests the return against bills, and both holdings are stocks in a long rise. The checks on what the oil signal adds all fail:

- **Excess after costs and tax:** the rule's monthly Sharpe ratio over the bills is 0.070 below that of the two in equal shares (one-sided p 0.9997).
- **StepM** does not reject a zero alpha at a family-wise error of 10%.
- **Shared pool:** it does not qualify. The rule is at the 30th percentile of random timing with the same exposure (p 0.70).
- **Factors:** its alpha after the Fama–French five factors and momentum is −0.7% a year, with a standard error of 0.6%.
- **Drawdown:** 51.0% is over the cap of 50%. Scaled to the benchmark's volatility, it is 50.2%, still over.

The first and last columns come from the harness's record. The middle two are my computation: Cboe's index less the registry's roll cost of 1.1 bp a month, and `SPY` with its dividends net of 15% withheld tax. All returns are net of costs and before UK tax.

| 1993 to 2026 | The rule | `CBOE-BXMD` alone | `SPY` alone | Equal shares |
| --- | --- | --- | --- | --- |
| Total | +2,273% | +2,201% | +2,689% | +2,450% |
| Return a year | +9.8% | +9.7% | +10.3% | +10.0% |
| Volatility | 17.3% | 15.7% | 18.6% | 16.9% |
| Max drawdown | −51.0% | −47.1% | −55.4% | −51.4% |
| Sharpe ratio over the bills, my computation | +0.48 | +0.51 | +0.49 | +0.50 |

The last row uses one formula for all four columns, the mean over the standard deviation of daily returns over bills, times √252. The record's own figures are +0.53 for the rule and +0.55 for equal shares.

| Test fixed in the thesis | Result |
| --- | --- |
| Sharpe ratio above that of equal shares | **No**, by −0.02 (95% interval −0.07 to +0.03) |
| `CBOE-BXMD` returned more than `SPY` while the rule held it | **No**, 0.2 bp a day less, over 4,470 days (−1.0 to +0.6) |
| `SPY` returned more than `CBOE-BXMD` while the rule held it | **Yes**, 0.7 bp a day more, over 4,063 days (−0.3 to +1.7) |
| From 2009, Sharpe ratio above that of equal shares | **No**, +0.88 against +0.91 in the record |

The intervals come from a circular block bootstrap of the paired daily returns, in blocks of 63 days, with 4,000 draws. They are not adjusted for the number of comparisons, and all contain 0. The one test that passed is weak: `SPY` returned more than `CBOE-BXMD` in both states, as stocks did over the whole sample.

**The oil signal had the right sign, and was far too small.** `SPY` earned 8.3% a year over bills after oil rose, and 9.7% after it fell. The mean month was +0.86% (standard error 0.28%) against +0.97% (0.32%). A sold call needs a poor month to pay, and a month of +0.86% isn't one.

**The sign held before the paper, and turned after it.** Sharpe ratios are over the bills, by the formula above.

| Span | The rule | Equal shares | `SPY` a year over bills, after oil rose | After oil fell |
| --- | --- | --- | --- | --- |
| 1993 to 2008 | +0.26 | +0.27 | +2.2% | +6.2% |
| 2009 to 2026 | +0.70 | +0.72 | +13.8% | +12.8% |

This agrees with `nasdaq-futures-after-oil-falls`, which also found an edge only before 2008. Neither gap is far from noise, so this doesn't prove that the paper's publication removed it.

**Costs hid what there was in the early years.** The rule switched 194 times, 5.7 a year. The harness charges wide spreads before decimalisation in 2001, so costs took 1.2% to 2.3% a year from 1997 to 2001, and about 0.15% a year since. With no cost for the switches, the Sharpe ratio over the bills would be 0.30 against 0.27 to 2008, and 0.71 against 0.72 from 2009. So costs explain the early shortfall, and not the later one.

**In a crash, oil fell with stocks.** The rule then held `SPY` with no premium. I chose these spans after I saw the result.

| Span | The rule | `CBOE-BXMD` | `SPY` | Months in calls |
| --- | --- | --- | --- | --- |
| September 2008 to February 2009 | −40.0% | −37.6% | −41.9% | 2 of 6 |
| March to December 2009 | +51.2% | +54.8% | +53.7% | 5 of 10 |
| February and March 2020 | −19.6% | −20.0% | −19.5% | 0 of 2 |
| April to August 2020 | +31.1% | +22.4% | +36.0% | 3 of 5 |
| January to September 2022 | −19.7% | −21.7% | −24.1% | 4 of 9 |

- **2020** is what the thesis hoped for: the rule kept most of the rebound that a sold call gives up.
- **2009** is not. Oil recovered with stocks, so the rule was in calls for half of the rebound.

**What I expected and what came.** I expected `CBOE-BXMD` in 50% to 60% of months, and it was 213 of 407, or 52%. I expected about 6 switches a year, and there were 5.7. I expected a Sharpe ratio within 0.10 of that of equal shares, and it was 0.02 below.

**What this says for the next trial.** The two holdings differ by a few points a year, so a signal must split good months from bad ones clearly to show in this pair. A one-month change in oil doesn't. I would not try other windows for the oil move: that would search the same 407 months.

## What it did without

- **The cause of each oil move.** Kilian and Park's point stands: a rise from demand is good news for stocks. The New York Fed's split of oil moves would tell the two apart (`oil-price-dynamics` under `wanted`). I name that source from memory, and this unattended run did not check its present state.
- **The paper's own text.** The review rests on the abstract and summaries. So I don't know its sample end, and the split is at its publication.
- **The option costs before 2008.** The harness charges one mean roll cost from 2008 to 2026, which is probably too low before then.
- **The years before 1993.** `CBOE-BXMD` and WTI start in 1986, but `SPY` starts in 1993. So the sample misses the crash of 1987, and 1990, when oil rose and stocks fell.

## Literature issues opened

None. All three sources have reviews in `docs/literature/`. No new source was read: this was an unattended run.
