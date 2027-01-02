# Buy VIX calls on stocks only while the options on them are cheap

Draw `draw-0102042104`: an explore draw for a monthly strategy in the options market. I commit this thesis before any test.

## The claim

Always hold the S&P 500, and add VIX calls only while they are cheap for their recent past. At the start of each month, read Cboe's VVIX, the volatility of the VIX that the prices of VIX options imply. While it is at or below its own one-year median, hold `CBOE-VXTH`: the S&P 500 with 0% to 1% of its value spent each month on VIX calls. Otherwise hold `SPY`, with no calls. This earns a higher net Sharpe ratio than `SPY`, and than `CBOE-VXTH` held all the time.

## The mechanism

- **The VVIX is the price of a VIX call.** It is computed from VIX options as the VIX is from S&P 500 options. When it is high, the same call costs more.
- **A high price comes before a low return.** Park finds that a rise in the VVIX raises the price of VIX calls and S&P 500 puts now, and lowers their returns over the next three to four weeks. A month is therefore about the horizon of the effect.
- **Hedgers pay up after a shock.** Demand for the calls is strongest when volatility has just become uncertain. The VVIX then falls back, with a half-life of about two and a half weeks in Park's sample, and the calls lose value with it.
- **Who loses.** In a month with a high VVIX, the hedger who buys late does, and the rule declines to be that buyer. In a month with a low VVIX, the seller who asks too little does.

**The case against the rule.**

- The calls may be cheap for a good reason: a low VVIX may mean that no shock is near.
- Park's returns are those of delta-hedged options. `CBOE-VXTH` buys calls with no hedge, so the direction of the VIX adds noise that the paper removes.
- A crisis with several waves has a high VVIX before its worst month. The rule then holds no calls in that month.
- `CBOE-VXTH` spends nothing on calls when the VIX future is at or below 15 or above 50. Some months with a low VVIX are such months, and there the two holdings are almost the same.
- The index buys its calls at the VIX expiry in the middle of the month. The rule switches at the start of a month, so it buys into calls about two weeks old.

## The sources

- **Park, Y.-H. (2013).** Volatility of Volatility and Tail Risk Premiums. Federal Reserve Board, Finance and Economics Discussion Series 2013-54, dated 1 August 2013. Later published as "Volatility-of-volatility and tail risk hedging returns", *Journal of Financial Markets* 26 (2015), pp. 38–63. I read the working paper's sample, its dates and its main claim, not every table. Its sample starts on 1 May 2006 and ends on 31 January 2012. It builds its own VVIX from option prices. The step from delta-hedged returns to this index, to a one-year median and to this rule is my own.
- **Huang, D., Schlag, C., Shaliastovich, I. and Thimme, J. (2019).** Volatility-of-Volatility Risk. Reviewed in `docs/literature/review-4763.md`. It reports that a higher VVIX predicts lower payoffs on delta-hedged index and VIX options. The review asks for the comparison that this draw makes: the implied signal against the realized one.

**Related units.** `vix-calls-when-vix-is-steady` switches each day between the same two holdings, by how much the VIX itself moved over a quarter. It was refuted, and named the missing price of the calls as what it had to do without. The VVIX is a measure of that price. `vix-calls-when-curve-flat` and `vix-calls-tight-financial-conditions` switch by the VIX curve and by credit conditions. This unit has another signal, source and horizon, so it starts its own family. But it is the fourth timing rule tried on the same pair, and the ledger's count for this family does not show that.

**Hindsight.** No span is clean.

- I know that VIX calls paid in October 2008 and in March 2020, and that March 2020 alone carried `vix-calls-when-curve-flat`.
- To check the VVIX file for false rows, I listed its daily jumps above 30% and its extremes. So I know that it peaked at 207.59 on 16 March 2020.
- I know that volatility jumped in the last week of February 2020. I therefore expect that the rule will sell the calls at the start of March 2020, and miss their best month. I keep the rule as Park's finding gives it, and don't add a lag or a holding rule to save that month.
- I have not computed the signal on any decision date, nor any return of this switch, before this commit.

## What the dependency graph says

`SPY` and `CBOE-VXTH` have no report in `docs/tickers/`. The graph has no series of the VVIX or of `CBOE-VXTH`, and the draw suggested no edge. The thesis uses none.

## The exact rule

- **Tickers:** `CBOE-VXTH` and `SPY`. Benchmark: `SPY` bought and held.
- **Rebalance:** monthly, on daily bars. The harness reads the values known by the day it acts, and fills at that day's close.
- **Signal:** the newest daily close of the VVIX (`cboe-indices`, symbol `VVIX`) that is public at the decision.
- **Rule:** when it is at or below the median of its last 252 values, hold 100% `CBOE-VXTH`. Otherwise hold 100% `SPY`.
- **Parameters:** `year: 252`, the window that the three related units use. The median needs no level to tune. This draw will try no other value.
- **Data:** Cboe's file has only 150 rows for 2006, and some can't be true, such as 15.71 on 15 March 2006. So the series starts on 2007-01-03, its first full year. The first decision then comes about a year later, at the start of 2008, and the test holds both October 2008 and March 2020.
- **Costs:** the registry's spread and roll cost of the index, and the spread of `SPY`.

## The result expected, and what refutes it

Expected: `CBOE-VXTH` in 45% to 60% of months, three to six switches a year, and a Sharpe ratio from 0.08 below that of `SPY` to 0.10 above it. The harness's check of the excess over `SPY` will probably not pass.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of `SPY`.
- The net Sharpe ratio is at or below that of `CBOE-VXTH` held all the time over the same days.
- The mean daily return of `CBOE-VXTH` less that of `SPY` is no higher on the days that the rule holds the calls than on the other days.

I will also report the last gap without March 2020 and without autumn 2008. Park's claim could hold in ordinary months while one crash hides it. That would be a finding, but it would not rescue the thesis.
