# Sell puts while dealers' shares lag the market, buy puts while they lead

Draw `draw-1228031517`: an explore draw for a daily strategy in the options market. This thesis is committed before any test.

## In brief

- **Claim:** Index puts are dear while their dealers are weak, so sell them then, and buy them while dealers are strong.
- **Rule:** Each day, hold `CBOE-PUT` while Goldman Sachs and Morgan Stanley lag `SPY` over 63 days, and `CBOE-PPUT` otherwise.
- **Result:** Sharpe +0.35 against +0.55 for the two in equal shares from 2007 to 2026, with a drawdown of 42% against 38%; rejected.

## The claim

Let the shares of two large options dealers, Goldman Sachs and Morgan Stanley, choose the side of an option trade on the S&P 500. While the two have returned less than `SPY` over the last 63 trading days, on average, hold `CBOE-PUT`, which holds bills and sells a one-month at-the-money put each month. Otherwise hold `CBOE-PPUT`, which holds the S&P 500 and buys a one-month 95% put each month. This earns a higher net Sharpe ratio than the two held in equal shares.

## The mechanism

- **Dealers sell the insurance.** Investors as a group buy index puts for protection. Dealers take the other side, and they can't hedge all of the risk. So they charge for the capital that it uses.
- **Their capital changes.** When a dealer loses money, or its owners fear that it will, its equity is worth less. It can then carry less risk. The supply of puts falls and their price rises against the risk that they cover.
- **Shares show this each day.** A dealer's shares that lag the market tell of a loss that is the dealer's own, and not only of a fall in stocks.
- **So the side should follow the dealers.** While dealers are weak, puts are dear, and it pays to sell them beside the dealers. While dealers are strong, they compete to sell puts, and a holder of stocks can buy one near its fair price.
- **Who is on the other side.** In the weak state, it is the investor who must have protection and pays for it at any price. In the strong state, it is the dealer with capital to spare.

Against it:

- **Weak dealers can warn of a crash.** Bank shares lagged before the autumn of 2008. The rule then sells puts into the fall, at the worst time.
- **`option-side-credit-spread` bets nearly the reverse.** It buys puts while credit weakens. Its bought put did not pay in that state, which agrees with this thesis, but that unit sells calls and not puts.
- **Two shares are a poor measure of capital.** Goldman Sachs and Morgan Stanley also earn from mergers, trading and wealth management. Their beta is above 1, so they lag in most falls of the market and lead in most rises. The signal is partly the market's own direction.
- **The stock exposure differs.** A sold at-the-money put starts with an exposure of about one half, and stocks with a 95% put have more. In a rise, `CBOE-PPUT` earns more for that reason alone.
- **Neighbours failed.** Most of the registry's rules that choose an option side did not beat their two indices in equal shares.

## The sources

- **Gârleanu, N. and Pedersen, L. H. (2011).** Margin-Based Asset Pricing and Deviations from the Law of One Price. Reviewed in `docs/literature/margin-based-asset-pricing.md`. In its model, an asset that uses margin must earn more when the capital of the investors who use leverage is scarce. It tests bonds against credit default swaps, and no options.
- **Carr, P. and Wu, L. (2009).** Variance Risk Premiums. Reviewed in `docs/literature/variance-risk-premiums.md`. It reports that sellers of S&P 500 variance earn a premium on average. It does not test dealers' capital.
- **Gârleanu, N., Pedersen, L. H. and Poteshman, A. (2009).** Demand-Based Option Pricing. I name it from memory and have not read it for this draw. Issue #4280 asks for its review.
- **He, Z., Kelly, B. and Manela, A. (2017).** Intermediary Asset Pricing: New Evidence from Many Asset Classes. I name it from memory and have not read it for this draw. Issue #3793 asks for its review.
- **Chen, H., Joslin, S. and Ni, S. X. (2019).** Demand for Crash Insurance, Intermediary Constraints, and Risk Premia in Financial Markets. I name it from memory and have not read it for this draw. Issue #4655 asks for its review.

No source that I have read states this rule. So the spec has no `source`, and the backtest has no split at a source's date.

**Hindsight.** I know that both shares fell far more than the market in 2008, that they led it after the election of 2016 and in 2021, and that `CBOE-PUT` fell 37% in 2008. I have read the summary lines of all the registry's units on Cboe indices, and the first half of the write-up of `option-side-credit-spread`. I chose two dealers that survived. Lehman Brothers, Bear Stearns and Merrill Lynch did not, and a person in 2007 could not know which would. I have computed no return on this rule and no value of its signal.

## What the dependency graph says

`CBOE-PUT` and `CBOE-PPUT` have no report in `docs/tickers/`. The current graph (`registry/graphs/all.json`) and the suggested edges of the build as of 2020-01-01 name no `CBOE-` ticker. The thesis uses no edge.

## The exact rule

- Tickers: `CBOE-PUT` and `CBOE-PPUT`. Benchmark: the two bought and held in equal shares, the harness's default.
- Rebalance: daily, on daily bars.
- Signal: the change in the close of `GS`, of `MS` and of `SPY` over 63 trading days, without dividends. The three are read and never held.
- Condition: `SPY`'s change less that of `GS` is above `MS`'s change less that of `SPY`. This says that the mean of the two dealers is below `SPY`. When it is true, all in `CBOE-PUT`. Otherwise, all in `CBOE-PPUT`.
- Parameters: `quarter: 63`, because dealers report their capital each quarter. `one: 1` only tells the two tickers apart in the grammar. This draw will try no other value.
- Costs: the registry's roll cost and spread of each index.
- Sample: from January 2007, when `CBOE-PUT` starts.

## The result expected, and what refutes it

Expected: `CBOE-PUT` on 40% to 60% of days, and about 10 to 20 switches a year, because the condition has no smoothing. I expect a Sharpe ratio within 0.10 of that of equal shares, and no check on the excess over the benchmark to pass. The label may still be `candidate`, because both indices earn from stocks and stocks rose.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of the two in equal shares.
- The net Sharpe ratio is at or below that of the better of `CBOE-PUT` alone and `CBOE-PPUT` alone.
- On the days when the rule holds `CBOE-PUT`, that index returned no more than `CBOE-PPUT` on average.
- On the days when the rule holds `CBOE-PPUT`, that index returned no more than `CBOE-PUT` on average.

## The test

`uv run python scripts/backtest.py option-side-dealer-shares`, on 2026-12-28 (UTC). It ran on daily values from 2007-01-05 to 2026-12-24 (5,025 periods). It charges each index's roll and spread. It is one trial, in a family of its own. I changed nothing in the rule after the thesis.

## The result

**Verdict: `rejected`, and the thesis is refuted, by all four of its tests.** These checks fail:

- **Deflated Sharpe ratio:** 0.943 against the level 0.95, over one trial.
- **StepM** does not reject a zero alpha at a family-wise error of 10%.
- **Excess after costs and tax:** the rule's monthly Sharpe ratio over the bills is 0.092 below that of the two in equal shares (one-sided p 0.998).
- **Shared pool:** it does not qualify. The rule is at the 1.4th percentile of random timing with the same exposure.

The first and last columns are the harness's record. The middle two hold one index throughout, in the harness's own simulator, with the same costs. All returns are net of costs and before UK tax.

| 2007 to 2026 | The rule | `CBOE-PUT` alone | `CBOE-PPUT` alone | Equal shares |
| --- | --- | --- | --- | --- |
| Total | +176.5% | +278.8% | +348.2% | +313.2% |
| Return a year | +5.2% | +6.9% | +7.8% | +7.4% |
| Volatility | 14.9% | 13.8% | 13.8% | 12.4% |
| Max drawdown | −42.2% | −37.2% | −42.1% | −38.3% |
| Sharpe ratio over the bills, my computation | +0.31 | +0.44 | +0.50 | +0.50 |

The last row is the mean over the standard deviation of daily returns over bills, times √252. The record's own figures are +0.35 for the rule and +0.55 for equal shares. They are higher because the record also corrects for the autocorrelation of daily returns.

| Test fixed in the thesis | Result |
| --- | --- |
| Sharpe ratio above that of equal shares | **No**, a gap of −0.20 (95% interval −0.33 to −0.04) |
| Sharpe ratio above that of the better index alone | **No**, a gap of −0.19 to `CBOE-PPUT` (−0.45 to +0.11) |
| `CBOE-PUT` returned more on the days that the rule held it | **No**, 1.5 bp a day less, over 2,550 days (−4.5 to +1.2) |
| `CBOE-PPUT` returned more on the days that the rule held it | **No**, 0.9 bp a day less, over 2,475 days (−2.6 to +0.9) |

The intervals come from a circular block bootstrap of the paired daily returns, in blocks of 63 days, with 4,000 draws. They are not adjusted for the number of comparisons. Only the gap to equal shares is separated from zero.

**Two crashes carry the loss of the sold put.** The rule held `CBOE-PUT` in 107 spells. Over all of them, that index's log return was 41 points below that of `CBOE-PPUT`. Two spells give about all of it:

- **2020-02-25 to 2020-05-29:** 24 points. From 2020-02-20 to 2020-03-23, `CBOE-PUT` fell 28.9% and `CBOE-PPUT` 11.8%.
- **2008-09-16 to 2009-01-12:** 18 points.

Without those two, the sold put and the bought put earned about the same while dealers lagged. So the dearer put that the thesis needs does not show, even outside the crashes. The thesis named the risk: weak dealers can warn of a crash, or fall with it.

**The bought put did not pay either.** While dealers led, `CBOE-PPUT` lagged by 24 points in all, over 107 spells. No single spell explains it: the largest is 8 points. Those were calm days, when `CBOE-PUT` had a volatility of 9.4% a year against 17.0% on the other days. A calm market is when the seller of a put is seldom called on, and the buyer pays for little.

**The switches cost some return, but they don't explain the loss.** The rule switched 213 times, about 11 a year, and 88 of the 214 spells lasted three days or fewer. With the costs of every column added back, the Sharpe ratio by my formula is +0.34 for the rule and +0.52 for equal shares.

By span, the Sharpe ratio over the bills by my formula:

| Span | The rule | `CBOE-PUT` | `CBOE-PPUT` | Equal shares |
| --- | --- | --- | --- | --- |
| 2007 to 2009 | −0.25 | +0.08 | −0.27 | −0.11 |
| 2010 to 2019 | +0.67 | +0.67 | +0.81 | +0.79 |
| 2020 to 2026 | +0.32 | +0.47 | +0.61 | +0.60 |

The rule is below equal shares in each span.

**What I expected and what came.** The rule held `CBOE-PUT` on 51% of days and switched about 11 times a year, both as expected. I expected a Sharpe ratio within 0.10 of that of equal shares. It was about 0.20 below.

**The reverse rule is not a finding.** Buying puts while dealers lag would have done better here. That is known only after this test, and the two crashes give most of the gain. A test of it would be a new trial in this family.

## What it did without

- **The prices of the options.** The two indices differ in their exposure to stocks as well as in the side of the option. Only quotes by strike can show whether puts are dearer while dealers lag.
- **A direct measure of dealers' capital.** Two bank shares stand in for it. They also move with the market, with mergers and with interest rates.
- **The dealers that failed.** Lehman Brothers, Bear Stearns and Merrill Lynch are not in the signal.
- **Years before 2007.** `CBOE-PUT` starts then, so the sample holds two crashes and no more.
- **A roll cost for each month.** `roll_bps` is a mean of 2008 to 2026, so it is too low in a crisis, when this rule sold puts.

## Literature issues opened

Issue #4655 asks for a review of Chen, Joslin and Ni (2019). Issues #4280 and #3793 already ask for Gârleanu, Pedersen and Poteshman (2009) and He, Kelly and Manela (2017). No new source was read: this was an unattended run.
