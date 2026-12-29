# Sell calls on stocks after oil rises, keep the upside after it falls

Draw `draw-1229154926`: an explore draw for a monthly strategy in the options market. This thesis is committed before any test.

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
- **Parameters:** `month: 21`, from the paper's monthly changes. `half`, `one`, `two` and `zero` only build the choice of ticker in the grammar. The rule compares two prices and takes no ratio, so the negative price of April 2020 does no harm. This draw will try no other value.
- **Costs:** the roll cost and the spread of `CBOE-BXMD`, and `SPY`'s spread.
- **Sample:** from 1993, when `SPY` starts.

## The result expected, and what refutes it

Expected: `CBOE-BXMD` in 50% to 60% of months, and about 6 switches a year. I expect a Sharpe ratio within 0.10 of that of equal shares. The label may still be `candidate`, because both holdings are stocks and stocks rose.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of the two in equal shares.
- In the months that the rule holds `CBOE-BXMD`, that index returned no more than `SPY` on average.
- In the months that the rule holds `SPY`, it returned no more than `CBOE-BXMD` on average.
- From 2009, after the paper, the net Sharpe ratio is at or below that of the two in equal shares.
