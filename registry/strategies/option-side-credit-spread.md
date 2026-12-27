# Buy puts while the corporate bond spread widens, sell calls while it narrows

Draw `draw-1227083233`: an explore draw for a daily strategy in the options market. This thesis is committed before any test.

## The claim

Always hold the S&P 500 with one option trade beside it, and let the corporate bond market choose the side of that trade. While the spread of Baa corporate bonds over the 10-year Treasury is above its normal level of the last half-year, hold `CBOE-PPUT`, which buys a one-month 95% put each month. Otherwise hold `CBOE-BXMD`, which sells a one-month 30-delta call each month. This earns a higher net Sharpe ratio than the two held in equal shares.

## The mechanism

- **A corporate bond holds a sold put.** In Merton's model, a lender owns a safe bond and has sold a put on the firm's assets to its shareholders. So the credit spread is the price of that put. It rises with the firms' debt and with the risk of their assets.
- **Credit cycles are slow.** Lenders withdraw over months, and firms with debt to refinance cut spending. A spread that widens for weeks can tell of a weaker stock market before the fall is complete.
- **So the put should be worth more than its price** while the spread widens, if the stock option market is slow to use the news from bonds. While the spread narrows, large falls are rarer, and the seller of a call keeps the usual premium for variance.
- **Who is on the other side.** In a widening, it is the seller of index puts who looks at the VIX only. In a narrowing, it is the investor who still pays for upside options.

Against it:

- **The put is dear at that time.** The VIX and the credit spread rise together, because both price the same risk. Then `CBOE-PPUT` pays a full price for its put.
- **The turn costs money.** Spreads are widest near the bottom of a fall. The rule can hold puts through the rebound, and their cost takes a part of it.
- **The rate can move the spread.** The spread is a yield less a Treasury yield. A fall in Treasury yields alone widens it, with no change in credit.
- **The stock exposure differs a little.** A bought put and a sold call both lower the book's exposure to stocks, by amounts that change each day.
- **Neighbours failed.** The registry has other rules that choose the side of this option trade, by the variance premium, by jobless claims and by policy news. None beat its two indices held in equal shares.

## The sources

- **Merton, R. (1974).** On the Pricing of Corporate Debt: The Risk Structure of Interest Rates. *Journal of Finance*. I name it from memory and have not read it for this draw. It gives the mechanism and no trading rule.
- **Carr, P. and Wu, L. (2009).** Variance Risk Premiums. Reviewed in `docs/literature/variance-risk-premiums.md`. It reports that sellers of S&P 500 variance earn a premium on average. That is why the rule sells options in its normal state. It does not test credit spreads.
- **Welch, I. and Goyal, A. (2008).** A Comprehensive Look at the Empirical Performance of Equity Premium Prediction. Reviewed in `docs/literature/welch-goyal-equity-premium.md`. It is evidence against the idea: it finds that no popular predictor of stock returns, the default spread among them, would have helped an investor.

No source states this rule. So the spec has no `source`, and the backtest has no split at a source's date.

**Hindsight.** I know that credit spreads widened in 1998, from 2000 to 2002, in 2007 and 2008, in 2011, in 2015 and in March 2020, and that stocks fell in each. I have read the summaries of all the registry's units on Cboe indices, and the full write-up of `option-side-policy-uncertainty`. I have computed no return on this rule and no value of its signal.

## What the dependency graph says

`CBOE-BXMD` and `CBOE-PPUT` have no report in `docs/tickers/`. The suggested edges of the build as of 2020-01-01 are empty. The thesis uses no edge.

## The exact rule

- Tickers: `CBOE-BXMD` and `CBOE-PPUT`. Benchmark: the two bought and held in equal shares, the harness's default.
- Rebalance: daily, on daily bars.
- Signal: FRED's `BAA10Y`, Moody's Baa corporate bond yield less the 10-year Treasury yield, each day.
- Condition: the mean of its last 21 values above the mean of its last 126 values. When it is true, all in `CBOE-PPUT`. Otherwise, all in `CBOE-BXMD`.
- Parameters: `month: 21`, because each option lives for about one month. `half: 126`, because credit moves over quarters and the level of the spread drifts over years. `one: 1` only tells the two tickers apart in the grammar. This draw will try no other value.
- Timing: each value is read only from the time that FRED posts it. The harness estimates that time for the years before FRED's archive.
- Costs: the registry's roll cost and spread of each index.
- Sample: from about the second half of 1986, when the two indices start.

## The result expected, and what refutes it

Expected: `CBOE-PPUT` on 40% to 50% of days, and about 4 to 6 switches a year. I expect a Sharpe ratio within 0.10 of that of equal shares, a smaller drawdown, and no check on the excess over the benchmark to pass. The label may still be `candidate`, because both indices hold stocks and stocks rose.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of the two in equal shares.
- The net Sharpe ratio is at or below that of the better of `CBOE-BXMD` alone and `CBOE-PPUT` alone.
- On the days when the rule holds `CBOE-PPUT`, that index returned no more than `CBOE-BXMD` on average.
- On the days when the rule holds `CBOE-BXMD`, that index returned no more than `CBOE-PPUT` on average.
