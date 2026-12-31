# Bet on one lagging Kalshi payrolls market a report after a month's move in the S&P 500

Draw `draw-1231233525`: a revise draw for a weekly strategy in the prediction markets market, of `kalshi-payrolls-stock-month`. That unit is the family's first member, so this spec names `family: kalshi-payrolls-stock-month`. This is the family's third trial, after `kalshi-payrolls-stock-month` and `kalshi-payrolls-stock-yield-agree`. This thesis was committed before any code was written or any test was run.

## What failed before

`kalshi-payrolls-stock-month` bought the side favoured by a 3% move of the S&P 500 over 28 days, in every mid-priced market of a report. It was rejected, with a Sharpe ratio of -0.54 and a drawdown of 27.4%. A second trial, `kalshi-payrolls-stock-yield-agree`, bought one market a report when stocks and the 2-year Treasury yield moved the same way. It was also rejected (Sharpe -0.62), with only 10 bets.

Two faults remain untested together:

- **Neither rule checks whether Kalshi's price actually lagged.** Both trials rest on Wolfers and Zitzewitz's (2004) observation that thin prediction markets can lag deeper financial markets. Yet both bought the SPY-favoured side even when Kalshi's contract had already repriced upward in line with stocks. Both write-ups noted that the rule could not tell whether the contract price already held the month's news.
- **Requiring two macro series to agree left too few bets.** Trial 2 solved the multi-threshold loss of Trial 1 by sizing one market a report nearest 50c with a good-until-close order, but filtering by the 2-year yield cut the sample to 10 reports. Filtering instead by Kalshi's own price lag tests the lag mechanism directly on the full set of stock moves.

## The claim

In the last week before a payrolls report, when the S&P 500 has moved 3% or more over the last 28 days and a Kalshi payrolls contract's price for the favoured side has not risen over the last 7 days, one bet on that lagging contract earns more than Treasury bills after Kalshi's fee.

## The mechanism

- **Lag requires an unmoved price.** If a thin prediction market lags a deep equity market's move, the edge lives in contracts whose price has not yet adjusted upward on the favoured side. Contracts that have already risen over the prior week have already absorbed the news, leaving only taker fees and mean-reversion risk.
- **One market a report caps correlated losses.** The thresholds of one payrolls release share one outcome. Buying only the lagging market nearest 50c, with an order that stays in force until close, keeps each report near the 5% stake and avoids the 17.8-point single-day loss seen in Trial 1.
- **Who loses:** traders on Kalshi who leave stale quotes or anchor on the prior week's view when stocks have already moved.
- **Why it may fail:**
  - **Adverse selection rather than lag.** When SPY rises over 28 days but a Kalshi payrolls contract's yes price stays flat or falls over the last 7 days, Kalshi traders may be pricing in newer payroll-specific information (such as jobless claims, ADP, or consensus revisions) that contradicts the equity move.
  - **Stocks mix growth with rates and earnings.** Without a yield filter, rallies driven by hopes of Fed rate cuts still trigger yes bets on the wrong side, and Trial 2 showed that even when stocks and yields agreed, the bets still lost.
  - **Thin liquidity on unmoved contracts.** A contract whose price has not risen over 7 days may be thinly traded, leading to partial or missed fills.
  - **Low power.** One payrolls report is one independent bet, so a sample starting in 2023 has at most about 46 independent observations, and fewer after the lag filter.

  The expected result is therefore a rejection.

## Hindsight

This is not an independent test. The write-ups and results of `kalshi-payrolls-stock-month` and `kalshi-payrolls-stock-yield-agree` were read before writing this thesis. Both noted that the rules could not tell whether Kalshi's price already held the month's news, and Trial 2's single-market-per-report sizing is reused here. The harness counts 3 trials for this family, which does not count the other payrolls families, so the deflated Sharpe ratio still understates the broader search across `KALSHI-PAYROLLS`. No contract price, trade, or payout was inspected for this thesis.

## The sources

- **Main source:** Justin Wolfers and Eric Zitzewitz, "Prediction Markets", NBER Working Paper 10504, May 2004, published in the *Journal of Economic Perspectives* 18(2), 2004 (`docs/literature/prediction-markets-survey.md`). It states no sample end and gives no day of publication, so the spec gives `published: 2004`, which the harness reads as 31 December 2004. The entire Kalshi sample is after that date. The survey also finds that the Economic Derivatives payrolls market was no more accurate than the economists' consensus, which argues against an edge from public equity returns.

No source tests this specific lag filter or its parameters; they are this unit's own choices.

## What the dependency graph says

The dependency graph has no node for `KALSHI-PAYROLLS`, and neither `KALSHI-PAYROLLS` nor `SPY` has a research report in `docs/tickers/`. This thesis therefore uses no edge of the graph, and neither agrees nor disagrees with one.

## The exact rule

At 00:00 UTC each day, for each open `KALSHI-PAYROLLS` market with a trade:

- **Window:** the market closes within `days_to_close: 7` days.
- **Stock signal:** the log change of `SPY`'s close (Yahoo Finance) over `lookback: 28` days, as known at the decision. A rise of `move: 0.03` or more favours yes, and a fall of 0.03 or more favours no. Else nothing.
- **Lag filter:** read the favoured side's last traded price at the decision (`price_now`) and its last traded price at or before `price_lookback: 7` days earlier (`price_then`). Skip the market if it had no trade by `price_lookback` days earlier, or if `price_now > price_then` (meaning Kalshi has already moved in the direction of the stock signal). Keep the market only when `price_now <= price_then`.
- **Price band and one market a report:** of the report's lagging markets in the window whose favoured side last traded from `low: 0.15` to `high: 0.85`, buy the one whose `price_now` is nearest 50c. The first in market id order breaks a tie.
- **Size:** `stake: 0.05` of the bankroll, as a taker who pays Kalshi's fee. The unfilled part stays in force at later trades until the market closes (`until=c.closes`). The contract is held to its payout.
- **Once:** after ordering one market for a report's survey month, order nothing more for that report.
- **Benchmark:** cash, as three-month Treasury bills.

Every parameter is taken from the earlier family members without search: `days_to_close: 7`, `lookback: 28`, `move: 0.03`, `low: 0.15`, `high: 0.85`, and `stake: 0.05` come from `kalshi-payrolls-stock-month`; `price_lookback: 7` matches the 7-day decision window; and single-market-per-report sizing with `until=c.closes` comes from `kalshi-payrolls-stock-yield-agree`.

## The result expected, and what refutes it

Expected, if the claim holds: a mean excess return over Treasury bills above 0 after fees, with gains from many reports and a passing harness verdict (`candidate` or `paper trade`).

Refuted if the mean excess over bills is at or below 0 after fees, or if the harness's verdict is `rejected`.
