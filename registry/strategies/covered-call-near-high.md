# Sell the call near the high, and hold the stocks alone after a fall

Draw `draw-1225140020`: an explore draw for a daily strategy in the options market. I commit this thesis before any test.

## The claim

Always hold the S&P 500. Sell a one-month at-the-money call on it only while the index is within 10% of its one-year high. After a deeper fall, hold the stocks with no call sold. This earns a higher net Sharpe ratio than the covered call and the stocks held in equal shares.

## The mechanism

- **A covered call sells the rebound.** `CBOE-BXM` sells a new call at the money each month. After a fall, the new strike is near the low. The book then takes nearly all of a further fall, and the call caps the rise that follows.
- **Large rises come after large falls.** Volatility comes in clusters, so months with a rise larger than the call's price are more common after a fall. Near a high, volatility is low and most monthly rises are small. The call's price then covers more of what the seller gives up.
- **Who is on the other side.** Near the high, it is the investor who buys index calls for a further rise and pays more than the volatility that follows. After a fall, the investor who wants income still sells calls, and gives the rebound to their buyer.

Against it:

- **The price of the call rises too.** The VIX is high after a fall, so the seller collects more. If the market prices the rebound correctly, the rule gives up the largest premiums.
- **A fall of 10% isn't always the low.** In a long bear market, the rule holds stocks with no premium while they continue to fall.
- **Calls sold in a calm market are cheap.** Stocks rise most of the time near a high, and the call then costs the book a part of the equity premium.
- **The stock exposure differs.** `SPY` has a beta of 1 and the covered call about 0.62 (Israelov and Nielsen). So the rule also holds more stocks after a fall. A gain can come from that and not from the option.
- **The switch isn't at the roll.** The rule can enter `CBOE-BXM` on any day, and then it holds a call sold up to a month before.

## The sources

- **Israelov, R. and Nielsen, L. N. (2015).** Covered Calls Uncovered. *Financial Analysts Journal* 71(6). Reviewed in `docs/literature/covered-calls-uncovered.md`. Its sample ends on 31 December 2014 (`sample_end: 2014-12-31`), and it was published in November/December 2015 (`published: 2015`). It splits the covered call into passive equity, short volatility and equity timing. The timing part has 26% of the risk and a return with a t-statistic of 0.4. The paper doesn't test a gate on the drawdown. That step is mine.

**Hindsight.** I read the write-up of `covered-call-speculators-short` before this thesis. It shows that the sold call capped the rebound of 2020, and that `CBOE-BXM` trailed `SPY` by about four points a year from 2002 to 2026. I also read the summaries of the registry's other option strategies. I know when the large falls of the sample were. So the idea isn't independent of the sample. I have computed no return on this rule and no value of its signal.

`sell-calls-uptrend-buy-puts-downtrend` is the nearest unit. It reads the 12-month change each quarter, and buys puts after a fall. This rule reads the distance from the high each day, and buys no option after a fall.

## What the dependency graph says

`CBOE-BXM` and `SPY` have no report in `docs/tickers/`. The suggested edges of the build as of 2020-01-01 are empty. The thesis uses no edge.

## The exact rule

- Tickers: `CBOE-BXM` and `SPY`. Benchmark: the two bought and held in equal shares, the harness's default.
- Rebalance: daily, on daily bars.
- Signal: `SPY`'s last close over its highest close of the last 252 trading days, with dividends excluded.
- Condition: when the signal is 0.90 or more, all in `CBOE-BXM`. Otherwise, all in `SPY`.
- Parameters: `year: 252`, one year of trading days. `floor: 0.9`, because a fall of 10% is the usual name for a correction. `one: 1` only tells the two tickers apart in the grammar. This draw will try no other value.
- Timing: the rule acts on day d, reads the closes up to d − 1, and fills at the close of d.
- Costs: the registry's spread of each ticker and the roll cost of `CBOE-BXM`.
- Sample: from 2002, when `CBOE-BXM` starts.

## The result expected, and what refutes it

Expected: the call sold on 75% to 85% of days, and two to five switches a year. I expect a Sharpe ratio within 0.05 of that of the equal shares. The label may be `candidate` even if the thesis fails, because both tickers hold stocks and stocks rose.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of the two in equal shares.
- `CBOE-BXM` less 0.62 times `SPY`, each over bills, returned no more on average on the days near the high than on the days after a fall. This removes the stock exposure from the comparison.
- The rule's mean return is at or below the median of its own choices moved to random dates.
