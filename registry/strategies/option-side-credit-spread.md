# Buy puts while the corporate bond spread widens, sell calls while it narrows

Draw `draw-1227083233`: an explore draw for a daily strategy in the options market. This thesis is committed before any test.

## In brief

- **Claim:** A put on the S&P 500 is worth its price while corporate bond spreads widen, and a sold call pays while they narrow.
- **Rule:** Each day, hold `CBOE-PPUT` while the 21-day mean of the Baa spread is above its 126-day mean, and `CBOE-BXMD` otherwise.
- **Result:** Sharpe +0.55 against +0.52 for the two in equal shares from 1986 to 2026, with a drawdown of 40% against 46%; candidate.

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

## The test

`uv run python scripts/backtest.py option-side-credit-spread`, on 2026-12-27. It ran on daily values from 1986-07-08 to 2026-12-24 (10,191 periods). It charges each index's roll and spread. It is one trial, in a family of its own. I changed nothing in the rule after the thesis.

## The result

**Verdict: `candidate`, and the thesis is refuted, by one of its four tests.** The bought put did not pay while the spread widened. The label rests on the checks against bills and the factors. The deflated Sharpe ratio is 1.000 against the level 0.95 over one trial, and both indices hold stocks in a long rise. StepM rejects a zero alpha at a family-wise error of 10%. The checks on what the timing adds fail:

- **Excess after costs and tax:** the rule's monthly Sharpe ratio over the bills is 0.036 below that of the two in equal shares (one-sided p 0.93). Before tax the rule is slightly ahead. Each switch sells the whole book and can bring a tax bill, which equal shares put off.
- **Shared pool:** it does not qualify. The rule is at the 81st percentile of random timing with the same exposure (p 0.19).
- **Factors:** its alpha after the Fama–French five factors and momentum is +1.0% a year, with a standard error of 1.1%.

The first and last columns are the harness's record. The middle two hold one index throughout, in the harness's own simulator, with the same costs. All returns are net of costs and before UK tax.

| 1986 to 2026 | The rule | `CBOE-BXMD` alone | `CBOE-PPUT` alone | Equal shares |
| --- | --- | --- | --- | --- |
| Total | +4,782% | +5,500% | +1,984% | +3,742% |
| Return a year | +10.1% | +10.5% | +7.8% | +9.4% |
| Volatility | 14.1% | 15.9% | 13.5% | 14.4% |
| Max drawdown | −39.9% | −47.1% | −42.1% | −45.5% |
| Sharpe ratio over the bills, my computation | +0.53 | +0.51 | +0.39 | +0.48 |

The last row uses one formula for all four columns, the mean over the standard deviation of daily returns over bills, times √252. The record's own figures are +0.55 for the rule and +0.52 for equal shares. They differ because the record also adjusts for autocorrelation.

**Did the thesis hold? In part, and so no.** Three tests passed by small gaps, and one failed:

| Test fixed in the thesis | Result |
| --- | --- |
| Sharpe ratio above that of equal shares | Yes, by +0.05 (95% interval −0.07 to +0.18) |
| Sharpe ratio above that of the better index alone | Yes, by +0.02 to `CBOE-BXMD` (−0.13 to +0.18) |
| `CBOE-PPUT` returned more on the days that the rule held it | **No**, 0.5 bp a day less, over 4,594 days (−2.2 to +1.4) |
| `CBOE-BXMD` returned more on the days that the rule held it | Yes, 1.6 bp a day more, over 5,597 days (+0.7 to +2.6) |

The intervals come from a circular block bootstrap of the paired daily returns, in blocks of 63 days, with 4,000 draws. They are not adjusted for the number of comparisons. Only the last one leaves out 0. That one needs no skill in the signal: over the whole sample `CBOE-BXMD` returned more than `CBOE-PPUT`, so a sold call beats a bought put on most sets of days.

**The signal told risk, and not the return.** `CBOE-BXMD` had a volatility of 19.0% on the days of a widening spread and 12.8% on the others. It still earned 7.3% a year over bills on the first and 8.7% on the second. So the put cut the loss of the falls, and its price took that gain back in the other widenings.

**Two crashes carry the gain.** I chose the spans in this table after I saw the result.

| Sharpe ratio with days left out | The rule | `CBOE-BXMD` | `CBOE-PPUT` | Equal shares |
| --- | --- | --- | --- | --- |
| 2 September to 20 November 2008 | +0.57 | +0.61 | +0.43 | +0.57 |
| 20 February to 23 March 2020 | +0.56 | +0.58 | +0.42 | +0.55 |
| Both | +0.60 | +0.69 | +0.45 | +0.64 |

Without both, the rule is below equal shares and below `CBOE-BXMD` alone. These are the falls themselves:

| Span | The rule | `CBOE-BXMD` | `CBOE-PPUT` | Equal shares |
| --- | --- | --- | --- | --- |
| 13 to 26 October 1987 | −25.6% | −25.6% | −3.8% | −14.7% |
| September 2000 to 9 October 2002 | −28.0% | −39.6% | −35.2% | −38.1% |
| 2 September to 20 November 2008 | −16.5% | −38.1% | −16.5% | −32.6% |
| 20 February to 23 March 2020 | −12.9% | −32.3% | −11.8% | −27.0% |
| 10 March to 31 December 2009, a rebound | +54.2% | +67.1% | +36.8% | +57.9% |

- **1987.** The spread gave no warning, and the rule held the sold call through the crash.
- **2008.** The rule held the put through all of the fall. This is the case that the thesis describes.
- **2020.** The rule changed to the put on 5 March, two weeks into the fall. Most of the worst days came after that.

By span, the Sharpe ratio over the bills by the same formula:

| Span | The rule | `CBOE-BXMD` | `CBOE-PPUT` | Equal shares |
| --- | --- | --- | --- | --- |
| July 1986 to 1994 | +0.35 | +0.50 | +0.20 | +0.41 |
| 1995 to 1999 | +1.24 | +1.39 | +1.10 | +1.31 |
| 2000 to June 2007 | +0.21 | +0.17 | −0.10 | +0.09 |
| July 2007 to 2009 | −0.05 | −0.03 | −0.37 | −0.12 |
| 2010 to 2019 | +0.70 | +0.75 | +0.81 | +0.78 |
| 2020 to 2026 | +0.78 | +0.48 | +0.61 | +0.53 |

The rule is ahead of equal shares in three spans of six. Up to the end of 2019 it is level with them, at +0.48 against +0.47, and below `CBOE-BXMD` alone at +0.52. So most of the gain over the whole sample came in 2020 and later.

**A look at the timing alone.** I also moved the rule's own series of positions in time, by 126 days or more, in steps of 7 days, with no cost for the switches. The true timing beat 94% of the 1,420 moved copies. I made this check after the result, and the copies overlap, so it is a hint and no proof. It agrees with the harness's own null test in sign, and that test does not pass.

**The switches cost little.** The rule switched 106 times. With no cost for them, the return would be 10.2% a year in place of 10.1%.

**What I expected and what came.** I expected `CBOE-PPUT` on 40% to 50% of days, and it was 45%. I expected 4 to 6 switches a year, and there were 2.6. I expected a Sharpe ratio within 0.10 of that of equal shares and a smaller drawdown, and both came. I expected no check on the excess to pass, and none did.

**What this says for the next trial.** The part of the idea that failed is the price of the put. A revision could leave the sold call and buy no put, or buy it only while the VIX is low. It would be fitted to the same two crashes, so I would not expect it to be strong evidence.

## What it did without

- **The prices of the options.** The rule needs to know whether the put is dear against the fall that follows. It reads only the bond market.
- **The option costs before 2008.** The harness charges one mean roll cost from 2008 to 2026. That is too low in a crisis, and probably too low for the 1980s and 1990s (`spx-option-quotes-before-2008` under `wanted`).
- **A spread with no rate in it.** `BAA10Y` compares bonds of about 20 years or more with a 10-year Treasury. So a change in the slope of the curve moves it too.
- **Live history.** Cboe back-tested the early years of both indices. `CBOE-BXMD` also shows −9.4% on 16 October 1986 and +10.9% the next day, which looks like a false value. The rule held `CBOE-PPUT` on both days, and without them each ratio above changes by less than 0.01.
- **The spread as it was posted before FRED's archive.** The harness estimates the release times of those years.

## Literature issues opened

None. Merton (1974) already has the open issue #3898. The other two sources have reviews in `docs/literature/`. No new source was read: this was an unattended run.

## Family updates

- **2026-12-29 (2 trials):** Rerun alongside Trial 2 (`option-side-credit-spread-calm-vix`) through 2026-12-28 (10,192 periods). Verdict stays `candidate` (DSR 1.000 over 2 trials, StepM passes, Sharpe +0.55, max drawdown −39.9%, excess after costs and tax fails at p = 0.8240, pool candidate fails at p = 0.200).
