# High-yield bonds while the stock market is up on the year

Draw `draw-1223183629`: an explore draw for a monthly strategy in the bonds market. This thesis is committed before any test.

## In brief

- **Claim:** A year of falling stock prices comes before weak returns on high-yield bonds.
- **Rule:** Each month, hold VWEHX while SPY is above its price a year earlier, else bills.
- **Result:** Sharpe +0.18 against VWEHX's +0.33 from 1994 to 2026, with a drawdown of 20% against 31%; rejected.

## The claim

At the start of each month, hold `VWEHX` (Vanguard High-Yield Corporate Fund) while `SPY`'s price is above its price 252 trading days earlier, and three-month Treasury bills otherwise. From 1994, this earns a higher Sharpe ratio than `VWEHX` bought and held, with a much smaller maximum drawdown.

## The mechanism

A high-yield bond is a claim on the same firms as their shares, and it behaves partly like a share. Both prices fall when the firms' assets lose value. The stock market is more liquid and has more analysts, so its price takes in news about earnings first. Defaults and downgrades come later, over the next quarters, and the bonds' holders reprice them slowly:

- Many holders keep bonds to earn the coupon, and trade seldom.
- Funds that must sell after downgrades and redemptions do so over months, not at once.

So a year in which stocks fell should be followed by weak returns on high yield. The holders who keep the bonds until the downgrades arrive lose to the rule.

This differs from the stale-price units. `vwehx-stale-nav-equity-lead` and `hyg-equity-lead` read `SPY` over 5 days and act daily or weekly, on a lag in the price of the fund itself. This rule reads a year and acts monthly, on slow news about credit. It should also trade far less, and costs were a main fault there.

## The sources

- Gebhardt, W. R., Hvidkjaer, S. and Swaminathan, B. (2005). Stock and bond market interaction: Does momentum spill over? *Journal of Financial Economics* 75(3). It reports that firms with high stock returns over the last year earn high bond returns in the next year. I cite it from memory, because this unattended run reads no web page. The spec's `source` gives its year, 2005. Its sample end was not read, so it isn't stated.

The source ranks single firms against each other, and its bonds are investment grade. This rule applies the idea to the whole market through time, and to high yield. That is my extension, and the source doesn't test it.

**Hindsight.** I chose this rule after I read the summaries of the registry's `VWEHX` and `HYG` units. Their results run to December 2026, and none of them reads a one-year stock return. I also know that the stock market fell for a year in 2001, 2002, 2008 and 2022, so I know roughly when the rule leaves. So no span is fully out of sample.

## What the dependency graph says

`VWEHX` has no report in `docs/tickers/`. In the build as of 2020-01-01, `SPY` predicts `VWEHX` at a lag of 2 days with a positive sign. The thesis agrees with that sign, but its horizon is a year, not two days. So the rule doesn't rest on the edge, and its spec sets no `edges`.

## The exact rule

- Ticker: `VWEHX`, from Yahoo Finance. Benchmark: `VWEHX` bought and held (the default).
- Read without trading: `SPY`, under `reads`.
- Rebalance: monthly, on daily bars.
- Parameter: `year: 252` bars, the source's one-year window. It isn't tuned, and no other window will be tried in this draw.
- Condition (`when`): `return(ticker(SPY), year) > $zero`.
- Sizing: `weights: equal`, `side: long`: all in `VWEHX` when the condition holds, all in bills otherwise.

## The result expected, and what refutes it

Expected: the rule holds `VWEHX` for 75% to 85% of the time. It is in bills for most of 2001 to early 2003, 2008 to autumn 2009 and 2022 to early 2023. Its main cost is a late return: it misses the first months of the rebound of 2009.

Refuted if any of these is true:

- The net Sharpe ratio is at or below `VWEHX`'s.
- The maximum drawdown is more than two thirds of `VWEHX`'s.
- The mean excess return over `VWEHX` after costs is at or below zero.
- The deflated Sharpe ratio is below the harness's 0.95 level.

## The test

`uv run python scripts/backtest.py vwehx-stock-year-momentum`, on 2026-12-23. It ran on daily bars from 1994-02-02 to 2026-12-21 (8,276 periods). Idle cash earns FRED's three-month bill rate (`DTB3`). It is one trial, and the only one of its family.

## The result

**Verdict: `rejected`.** Three checks that set the verdict fail:

- The deflated Sharpe ratio is 0.854 over 1 trial, below the level of 0.95.
- StepM does not reject a zero alpha at a family-wise error of 10%.
- The mean excess over `VWEHX`, after costs and tax, is −0.000042 a period. The rule's monthly Sharpe ratio is also 0.05 below the fund's.

| | The rule, net | VWEHX bought and held |
| --- | --- | --- |
| Total | +195.2% | +343.5% |
| Return a year | +3.3% | +4.6% |
| Volatility | 3.4% | 4.6% |
| Sharpe ratio | +0.18 | +0.33 |
| Max drawdown | −19.7% | −31.4% |

- **Exposure:** it held `VWEHX` for 79% of the time, inside the expected 75% to 85%.
- **Timing:** the exposure null puts it at the 2.5th percentile of random timings with the same exposure (p = 0.975). So its choice of months was worse than almost every random choice. It doesn't qualify for the shared pool.
- **Costs:** 4% of its Sharpe ratio before costs. So costs didn't cause the failure.
- **Factors:** the alpha after the Fama–French five factors and momentum is +0.2% a year (standard error 0.8%).
- **After the source:** from 2006, after Gebhardt, Hvidkjaer and Swaminathan (2005), the harness gives a Sharpe ratio of +0.59 against the fund's +0.62. Before it, +1.16 against +1.02. These split figures don't subtract the bill rate. The mean excess is below zero in both spans.

**By span.** These are my own computations from the record's daily returns, over bills. They chose nothing in the rule.

| Span | Sharpe, the rule | Sharpe, VWEHX | Drawdown, the rule | Drawdown, VWEHX |
| --- | --- | --- | --- | --- |
| 1994 to 2005 | +0.07 | +0.24 | −8% | −11% |
| 2006 to 2009 | +0.08 | +0.18 | −7% | −31% |
| 2010 to 2019 | +0.91 | +1.42 | −8% | −9% |
| 2020 to 2026 | −0.19 | 0.00 | −20% | −20% |

**The exits.** The rule left the fund 13 times, and in 12 of them the fund beat bills. Only the exit from May 2022 to May 2023 earned more: 3.9% against the fund's 1.2%.

- The exit from February 2008 to October 2009 avoided a fall of 30.5% inside it. But the fund ended that span 4.1% higher, against 1.3% for the rule, because the rebound came before stocks were up on the year.
- Seven exits, from 2011 to 2020, each came after a fast fall in stocks. The fund then gained 0.8% to 8.8% while the rule held bills.
- In March 2020 the rule held the fund through the whole fall, because `SPY` was still up on the year at the start of the month. That is the 20% drawdown.

**Did the thesis hold?** No. Three of the four refutation clauses are met: the Sharpe ratio is below the fund's, the mean excess is below zero, and the deflated Sharpe ratio is below 0.95. Only the drawdown clause passes, at 63% of the fund's against the limit of two thirds.

- **The mechanism looks wrong for the whole market.** The thesis said that bonds reprice slowly after stocks fall. In this sample the fund had usually fallen already when the year's stock return turned negative, and it then paid a high spread. So the exit sold after the loss and missed the premium.
- **This doesn't contradict the source.** The source ranks single firms against each other, on investment-grade bonds. This test times one high-yield fund.
- **The opposite rule isn't a finding.** The 2.5th percentile suggests that high yield does well after a bad year for stocks. That was seen after the test, and it rests on only 13 exits. A unit that uses it would be a new trial in this family.

## What it had to do without

- **A total-return bond index.** `VWEHX` is priced at a net asset value that is rounded to the cent and partly stale. The harness warns that many of its days show no change, and it flags 28 suspect moves. I did not check each one. `wanted` records the ICE BofA high-yield total-return index.
- **A fund's real costs.** The harness charges `VWEHX` as a US stock. Vanguard also limits a purchase soon after a redemption, which the harness doesn't model.
- **Bonds matched to firms.** The source's own test needs each firm's bond returns, and the registry has none.

## Literature

Issue #3989 asks for a review of Gebhardt, Hvidkjaer and Swaminathan (2005).
