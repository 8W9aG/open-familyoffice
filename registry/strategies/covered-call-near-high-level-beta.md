# Sell the call near the high, and keep the stock exposure level after a fall

Draw `draw-1225202241`: a revise draw for a daily strategy in the options market. It revises `covered-call-near-high`. I commit this thesis before any test.

## The claim

Hold the covered call while the S&P 500 is within 10% of its one-year high. After a deeper fall, hold 62% in the index and 38% in Treasury bills, with no call sold. This earns a higher net Sharpe ratio than the covered call held all the time, with a smaller drawdown.

## What failed, and what this changes

`covered-call-near-high` moved from the covered call to `SPY` at 100% after a fall. The covered call has a beta of about 0.62, so the gate also raised the stock exposure. It did so when `SPY`'s volatility was 32.7% a year, against 13.5% near the high. Its Sharpe ratio was 0.39, against 0.48 for the two in equal shares.

This revision holds `SPY` at 62% after a fall. So the gate now changes only the sold call, and the stock exposure is about the same on both sides. The gate, its window and its floor don't change.

## The mechanism

- **The sold call adds stock risk after a fall.** When the index falls, the delta of a call sold before the fall goes to zero. The covered call then moves almost one for one with the index. Israelov and Nielsen call this part equity timing. It had 26% of the covered call's risk and a return with a t-statistic of 0.4. The fixed 62% doesn't have this drift.
- **The next call caps the rebound.** The call sold after a fall has a strike near the low. A holding of 62% in stocks keeps 62% of a further fall and 62% of the rebound. The covered call keeps most of the fall and little of a fast rebound.
- **Who is on the other side.** It is the investor who holds a covered call through a fall for its income, and gives the rebound to the buyer of the call.

Against it:

- **The call is dear after a fall.** The VIX is high then, and the rule gives up the largest premiums.
- **The switch can sell the low.** The covered call has a delta near one after a fall. The move to 62% then cuts the stock exposure before a rebound.
- **Near the high, the call may still earn nothing.** The rule doesn't change that part.
- **Each switch costs a spread,** and the rule trades `SPY` a little each day to hold 62%.

## The sources

- **Israelov, R. and Nielsen, L. N. (2015).** Covered Calls Uncovered. *Financial Analysts Journal* 71(6). Reviewed in `docs/literature/covered-calls-uncovered.md`. Its sample ends on 31 December 2014 (`sample_end: 2014-12-31`), and it was published in November/December 2015 (`published: 2015`). The beta of 0.62 is theirs. They hedge the drift of the delta every day, and don't test a gate on the drawdown.

**Hindsight.** This idea comes from the write-up of `covered-call-near-high`, on the same sample. That write-up shows that `CBOE-BXM` less 0.62 times `SPY` returned −1.2% a year after a fall, with a standard error of 3.6. It also gives the returns in the large falls and rebounds. So I know the sign of the gain that this rule seeks, and that it is small and uncertain. It is not independent evidence. I have computed no return or risk of this rule.

## What the dependency graph says

`CBOE-BXM` and `SPY` have no report in `docs/tickers/`. The thesis uses no edge.

## The exact rule

- Tickers: `CBOE-BXM` and `SPY`. Benchmark: `CBOE-BXM` bought and held, because it has about the same stock exposure and always sells the call.
- Rebalance: daily, on daily bars.
- Signal: `SPY`'s last close over its highest close of the last 252 trading days, with dividends excluded.
- Condition: when the signal is 0.90 or more, 100% in `CBOE-BXM`. Otherwise, 62% in `SPY` and the rest in bills.
- Parameters: `year: 252` and `floor: 0.9`, as in the parent. `beta: 0.62`, from the paper and not tuned. `one: 1` only tells the two tickers apart. This draw will try no other value.
- Timing: the rule acts on day d, reads the closes up to d − 1, and fills at the close of d.
- Costs: the registry's spread of each ticker and the roll cost of `CBOE-BXM`.
- Sample: from 2002, when `CBOE-BXM` starts.

## The result expected, and what refutes it

Expected: a Sharpe ratio from 0 to 0.10 above that of `CBOE-BXM`, and a drawdown a few points smaller. The call is sold on 80% of the days, as in the parent. The label may be `candidate` even if the thesis fails, because the rule holds stocks and stocks rose.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of `CBOE-BXM`.
- The maximum drawdown is as large as that of `CBOE-BXM`, or larger.
- On the days after a fall, 62% in `SPY` returned no more on average than `CBOE-BXM`, each over bills.
