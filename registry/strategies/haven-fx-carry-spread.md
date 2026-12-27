# Carry between the two haven currencies, the franc and the yen

Draw `draw-1227155407`: an explore draw for a monthly strategy in the fx market. This thesis was written before any test.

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
