# Buy VIX calls on stocks only while the options on them are cheap

Draw `draw-0102042104`: an explore draw for a monthly strategy in the options market. I commit this thesis before any test.

## In brief

- **Claim:** VIX calls on stocks are worth their price only while the VVIX, which measures that price, is low.
- **Rule:** Each month, hold `CBOE-VXTH` while the VVIX is at or below its one-year median, else `SPY`.
- **Result:** Sharpe +0.49 against SPY's +0.60 from 2008 to 2026, with a drawdown of 49% against 52%; candidate.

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

## The test

`uv run python scripts/backtest.py vix-calls-when-vvix-is-low`, on 2027-01-02 UTC. It ran on daily values from 2008-02-04 to 2026-12-31 (4,758 periods), with trading costs and the monthly option rolls. It is one trial, in a family of its own. I changed nothing in the rule after the thesis.

A run before this one was void. The spec didn't name the field `Close` of the VVIX, so the rule saw no signal and never held a position. That run said nothing about the thesis. I named the field and ran it again.

## The result

**Verdict: `candidate`, and the thesis is refuted.** The label rests on the deflated Sharpe ratio, 0.983 against the level 0.95 over one trial. That check compares the rule with bills, and the rule always holds stocks. The checks on what the rule adds fail:

- **Excess after costs and tax:** the rule's monthly Sharpe ratio over the bills is 0.098 below that of `SPY` (one-sided p above 0.99).
- **StepM** does not reject zero alpha at a family-wise error rate of 10%.
- **Shared pool:** it does not qualify. The null test gives p 0.80.
- **Maximum drawdown** passes by little: 49.4%, under the cap of 50%.

The table below is my own computation, over the 4,755 days on which both holdings have a close. The first and third columns use the record's net returns. The second charges the registry's roll cost, and the last resets equal shares each month with no cost of the reset. All are before UK tax.

| February 2008 to 2026 | The rule | `CBOE-VXTH` alone | `SPY` | Equal shares |
| --- | --- | --- | --- | --- |
| Total | +345% | +475% | +586% | +584% |
| Return a year | +8.2% | +9.7% | +10.7% | +10.7% |
| Volatility | 18.9% | 16.7% | 19.7% | 17.1% |
| Max drawdown | −49.4% | −35.4% | −51.6% | −43.4% |
| Sharpe ratio over the bills | +0.44 | +0.55 | +0.54 | +0.60 |

The rule earned less than either of its two holdings. The record's own figures, +0.49 and +0.60, come from another formula.

**The three tests fixed in the thesis:**

| Test | Result |
| --- | --- |
| Sharpe ratio above that of `SPY` | **No**, by my formula a gap of −0.11 (95% interval −0.20 to −0.01) |
| Sharpe ratio above that of `CBOE-VXTH` alone | **No**, a gap of −0.12 (−0.54 to +0.25) |
| `CBOE-VXTH` less `SPY` is higher on the days that the rule held the calls | **No**, it is lower by 2.5 bp a day (−9.7 to +2.9) |

The intervals come from a circular block bootstrap of the paired daily returns, in blocks of 63 days, with 4,000 draws. They are not adjusted for the number of comparisons. Only the first excludes 0.

**Random timing does better about five times in six.** I moved the rule's own sequence of monthly choices to each of the 226 other starting months, before the cost of the switches. The rule's Sharpe ratio is at percentile 17 of these.

**The splits that the thesis promised.** This table gives the mean daily return of `CBOE-VXTH` less that of `SPY`, in basis points. I rebuilt the days from the monthly signal. They match the record's returns to within 5 bp on 99.3% of days.

| Days | Calls held | Other days | Gap (95% interval) |
| --- | --- | --- | --- |
| All | −1.8 | +0.6 | −2.5 (−9.7 to +2.9) |
| Without March 2020 | −1.8 | −1.9 | 0.0 (−3.4 to +3.4) |
| Without September to November 2008 | −2.2 | −0.4 | −1.8 (−9.2 to +3.3) |
| Without both | −2.2 | −3.0 | +0.8 (−2.1 to +3.7) |
| To the source's sample end, 2012-01-31 | −1.0 | +4.8 | −5.8 (−16.3 to +2.6) |
| After it | −2.1 | −0.7 | −1.4 (−10.5 to +4.8) |
| After it, without March 2020 | −2.1 | −4.0 | +2.0 (−0.9 to +5.1) |

- **March 2020 decides the sign,** as I expected. Without that month, the calls cost the same whether the VVIX was low or high.
- **Without both crashes the gap has the sign that Park's finding gives,** but it is small and its interval holds 0. The calls still cost money in both states. So the rule trails `SPY` there too, with a Sharpe ratio of +0.63 against +0.76.
- **Inside Park's own sample the gap has the wrong sign.** The likely reason is that `CBOE-VXTH` holds calls with no delta hedge. Its return is then mostly the direction of the VIX, which the paper removes. This draw can't test that reason.

**The rule had no calls when they paid.** I chose the spans below after the test, from the known falls of the sample.

| Span | The rule | `CBOE-VXTH` | `SPY` | Days with calls |
| --- | --- | --- | --- | --- |
| 10 October 2007 to 9 March 2009, from the test's start | −49.4% | −35.4% | −50.2% | 61% |
| 2 September to 20 November 2008 | −36.5% | −18.8% | −41.1% | 38% |
| 25 July to 3 October 2011 | −17.6% | −10.1% | −17.9% | 12% |
| 20 February to 23 March 2020 | −33.8% | +27.6% | −33.8% | 0% |
| 4 January to 12 October 2022 | −24.6% | −29.3% | −24.6% | 68% |
| 20 February to 8 April 2025 | −18.8% | −9.5% | −18.8% | 0% |

- **A high VVIX came before the crashes.** The rule held no calls on any day from 20 February 2020, so it had sold them before the fall began, and not only after the first jump. The same is true of 2025. Dear insurance was dear for a reason.
- **The implied signal does no better than the realized one.** `vix-calls-when-vix-is-steady` trailed `SPY` by 0.09 in its record from 2006, and this rule by 0.11 from 2008. The spans and the horizons differ, so this is no exact comparison. But the price of the calls was not the missing piece.

**After the source.** The harness splits at 2012-01-31. Before it, the Sharpe ratio was +0.13 against `SPY`'s +0.17. After it, the figures are +0.82 and +0.96, with a mean excess of −1.1 bp a day. So the `after the source` check fails. These split figures do not subtract the bill rate.

**What I expected and what came.** The rule held the calls in 122 of 227 months (54%) and switched 79 times, about four times a year. Both are inside what I expected. The Sharpe ratio came in below my range, which ended at 0.08 below `SPY`.

**What this means for the pair.** Four timing rules have now been tried on `CBOE-VXTH` and `SPY`, and none beat `SPY`'s Sharpe ratio by a margin that passes the excess check. Equal shares of the two, with no signal, did better here than this rule. A fifth signal on the same pair is unlikely to be worth a draw.

## What it did without

- **Option prices.** The repo holds no VIX option chain, so the test can't hedge the calls as Park does (`vix-option-quotes` under `wanted`).
- **Measured costs of the VIX calls.** The roll cost and the spread of `CBOE-VXTH` are estimates.
- **Live history before 2011.** Cboe launched the index in 2011, and back-tested its earlier values. That includes 2008.
- **A usable VVIX for 2006.** The test starts in February 2008, so it misses the start of the fall in late 2007.

## Literature issues opened

#5247, a review of Park (2013, 2015). Huang, Schlag, Shaliastovich and Thimme (2019) has its review in `docs/literature/`.
