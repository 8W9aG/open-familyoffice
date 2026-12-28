# Sell puts while dealers' shares lag the market, buy puts while they lead

Draw `draw-1228031517`: an explore draw for a daily strategy in the options market. This thesis is committed before any test.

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
- **Chen, H., Joslin, S. and Ni, S. X. (2019).** Demand for Crash Insurance, Intermediary Constraints, and Risk Premia in Financial Markets. I name it from memory and have not read it for this draw.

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
