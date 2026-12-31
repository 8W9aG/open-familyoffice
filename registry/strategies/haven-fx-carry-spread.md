# Carry between the two haven currencies, the franc and the yen

Draw `draw-1227155407`: an explore draw for a monthly strategy in the fx market. This thesis was written before any test.

## In brief

- **Claim:** Of the Swiss franc and the yen, the one with the higher short rate earns more than the other, without the usual crash risk of carry.
- **Rule:** Each month, hold the higher-carry one of CHFUSD and JPYUSD long and the other short, in equal halves.
- **Result:** Sharpe -0.20, with a return of +0.5% a year against bills' +1.8% from 2003 to 2026, and a drawdown of 37%; rejected.

## The claim

Of the Swiss franc and the Japanese yen, the one with the higher three-month rate earns more than the other, after spreads, commissions and carry. At the start of each month, hold the higher-rate one long and the other short, in equal halves. This earns a higher Sharpe ratio than bills, and its largest loss is smaller than that of the G10 carry book (`g10-fx-carry`).

## The mechanism

A currency with a higher short rate should fall by its rate gap, but on average it does not, so carry pays. The usual carry book is long risk currencies, such as the Australian dollar, and short havens. It loses when currency volatility jumps, and its return is in part pay for that loss. The franc and the yen are both havens and both funding currencies. A trade between them has a haven on each side, so the common flight to safety should mostly cancel. The dollar cancels too, because both pairs are quoted against it.

What is left is the rate gap itself. It pays if the holders of the two currencies do not act on it: reserve managers and hedgers buy a haven for safety, not for its rate, and carry traders choose which of the two to borrow. They should borrow the cheaper one, which pushes it down against the other. The one who loses to the rule is the hedger who holds the haven that pays less.

There is a case against it. If carry is only pay for crash risk, then a carry trade with no crash risk should earn nothing. So this test also asks which of the two explanations holds.

## The sources

- Koijen, Moskowitz, Pedersen and Vrugt (2018), "Carry" ([review](../../docs/literature/carry.md)). In the working paper that the review read, carry predicts currency returns with a coefficient of 1.09 (t 2.69), on data to September 2012. It charges no costs. It sorts about 20 currencies, and it does not test this pair.
- Menkhoff, Sarno, Schmeling and Schrimpf (2012) ([review](../../docs/literature/carry-fx-volatility.md)): low-rate currencies gain when global currency volatility rises, and high-rate ones lose. That is the shared risk that this trade tries to remove.
- `g10-fx-carry`, `fx-carry-calm-dollar` and `g10-fx-carry-high-vix` rank seven dollar pairs by carry, and `eurusd-carry` holds one pair by its sign. This unit has another universe and another claim, so it starts a family of its own. The haven units (`haven-fx-stock-downtrend`, `haven-fx-weekly-continuation`) hold both currencies on the same signal, and none sets one against the other by its rate.

## What the dependency graph says

The report on [USDCHF](../../docs/tickers/USDCHF.md) finds no usable edge into that pair in the latest build. CHFUSD and JPYUSD have no report. The thesis uses no edge, so it neither agrees nor disagrees with the graph.

## The exact rule

- Tickers: CHFUSD and JPYUSD. Each held pair earns its own rate less the US one, and a short pays it. So the book earns half the gap between the two rates, whatever the US rate is.
- Rebalance: monthly, on daily bars.
- Score: `carry`, the base currency's three-month interbank rate less the US one, as known at the bar.
- Sizing: `side: long_short`, `top: 1`, equal weights: half the book long the higher carry, and half short the lower. With one of the two pairs missing, it holds bills.
- Benchmark: `cash`, because the book is long and short in equal parts.
- Source split: the sample ends in September 2012, so the span after it is out of sample.
- The one parameter, `top: 1`, is the only value that two tickers allow. Nothing was tuned.

## The result expected, and what refutes it

Expected: a small positive Sharpe ratio, from 0.1 to 0.3. The rate gap is narrow, mostly under two points a year, against a volatility of the half-and-half book of about 5%. The Swiss National Bank's floor, its start in 2011 and its end in 2015, should give the largest moves.

Refuted if the net Sharpe ratio over bills is not above zero. The haven part of the claim is refuted if the largest loss is not smaller than that of `g10-fx-carry`, 31%.

## The test

`uv run python scripts/backtest.py haven-fx-carry-spread` ran the spec from 2003-10-02, just after the first CHFUSD bar, to 2026-12-23, over 6,043 daily bars. The harness charged each pair's spread and IBKR's FX commission, and the carry of each side. This is the family's only trial.

## The result

The verdict is **rejected**. The rule lost 0.2% a year, net of costs and before UK tax, while bills earned 1.8%. Its Sharpe ratio over bills was −0.32, and its largest loss was 36.9%, from July 2008 to January 2015. The deflated Sharpe ratio is 0.06 against the level of 0.95, and StepM does not reject a zero alpha. After the paper's sample end, 2012-09-30, the mean excess over bills was −0.010% a bar, which is worse than before it.

Neither part of the thesis held:

- **Carry did not pay.** The gap between the two rates averaged about 0.8 points, so half of it, about 0.4% a year, was all that the book could earn. The spot moves lost more than that.
- **The crash risk did not cancel.** The largest loss is above the 31% of `g10-fx-carry`, so the haven part of the claim is refuted too. The franc and the yen are both havens, but not the same one. In 2008 and 2009 the yen rose much more than the franc. The daily returns of the two books have a correlation of only 0.07, so this is a different risk, not less of it.

The rule changed sides only three times. Each spell's return includes the interest on the book's cash:

| Long | From | To | Return over the spell |
| --- | --- | --- | --- |
| franc | 2003-10-02 | 2009-02-02 | +13.9% |
| yen | 2009-02-03 | 2024-02-01 | −21.9% |
| franc | 2024-02-04 | 2025-04-01 | +5.6% |
| yen | 2025-04-02 | 2026-12-23 | +2.6% |

So the result rests on about four bets, and one of them lasted 15 years. In that one, the rule was short the franc for a rate gap of a few tenths of a point, while the franc rose against the yen. The worst day was 2015-01-15, when the Swiss National Bank ended its floor for the euro: the book lost 8.6%. Without that day the Sharpe ratio is still negative. A result from four bets says little about carry in general. It says that this pair is not a cheap way to earn it.

## Two faults in the data

**The Swiss rate went stale for 23 months.** FRED's archive has no release of the Swiss three-month rate (IR3TIB01CHM156N) between 2022-02-12 and 2024-01-12. So from June 2022, when Swiss rates began to rise, the rule still read −0.75%. It stayed long the yen until February 2024, although the Swiss rate was above the Japanese one by September 2022. The harness reads the same series for the carry that it pays, so it also paid the short franc the wrong way in that time. This makes the recorded result better than the truth on carry, and may make it worse on spot. It is the fault of #2764, which knew of the euro's rate only. Since 2027-01-01 the store fills this hole, and the last section has the new numbers.

To see if the fault decides the verdict, I ran a rough check outside the harness. It uses the newest revision of each month's rate, one or two months after the month, and leaves out costs and the three false closes below. The Sharpe ratio is −0.21 with rates one month old and −0.15 with rates two months old, with a standard error of 0.21, and the largest loss is 40% and 34%. So the rule fails with the right rates too. The check uses revised values, so it is not a backtest, and it does not count as evidence for any rule.

**Three closes are false.** Yahoo's JPYUSD closes of 2008-10-08 and 2008-12-08 are 9% and 15% below the Federal Reserve's rates (DEXJPUS). Its CHFUSD close of 2009-02-06 is about 8% above the days on each side. Each error reverses on the next bar, and none fell on a day when the rule traded. They move the book by 4% to 8% each way, but nearly cancel. Without those six bars the Sharpe ratio is still −0.32, and the volatility falls from 6.3% to 5.6%. They also cause much of the daily autocorrelation of −0.15 that the record reports. #3156 already lists these bars.

## What it had to do without

- **A current Swiss rate.** The Swiss National Bank's policy rate or SARON would have shown the rises of 2022 on the day. It is recorded under `wanted`.
- **More pairs of like currencies.** One pair gives about four bets in 23 years. The same idea in other groups, such as the Australian and New Zealand dollars, needs a rule that ranks inside a group, which the grammar can't say today.

## Literature issues

None opened. The thesis rests on two papers that `docs/literature/` already covers. This run was unattended, so no new source was searched for.

## Rerun with no hole in the interbank rates (2027-01-01, #2764)

ALFRED kept no vintage of the OECD's interbank rates for months at a time. The store now dates each value in such a hole by the series' usual lag, which is an estimate. The rule now holds the franc and sells the yen from October 2022, where it turned only in February 2024 before. In 2022 and 2023 it returns +7.0%, where it returned −6.1%. So, on balance, the stale rate had made the result worse: what the rule lost by turning late was more than the wrong carry gave it. The result is still far below bills. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | −0.15% | +0.49% |
| Sharpe ratio, net | −0.322 | −0.204 |
| Maximum drawdown | −36.9% | −36.9% |
| Deflated Sharpe ratio | 0.060 | 0.162 |

The verdict does not change.
