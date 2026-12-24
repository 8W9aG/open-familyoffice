# Bid for no in Kalshi's mid-priced Fed, CPI, payrolls and GDP markets as a maker, to sell yes to the takers' YES optimism

Draw `draw-1211114154`: a revise draw for a daily strategy in the prediction markets market, on `kalshi-macro-yes-optimism-fade`. This thesis was written before any test. It is a new trial in the `kalshi-macro-yes-optimism-fade` family. That unit's result stays published.

## In brief

- **Claim:** A maker's bid for no in a mid-priced Kalshi macro market sells yes to optimistic takers, and earns more than a taker's no order.
- **Rule:** In a market's last 30 days, bid for no at the last no price when yes is from 30c to 70c, with 2% of the bankroll, held to payout.
- **Result:** Sharpe +0.14 and +4.4% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 5.8%; rejected.

## What failed in the unit it revises

`kalshi-macro-yes-optimism-fade` bought no as a taker, at a yes price from 30c to 70c, in the last 30 days of each Kalshi Fed, CPI, payrolls and GDP market. It was rejected: a Sharpe ratio of +0.44, a deflated Sharpe ratio of 0.856 against 0.95, and no StepM rejection. It had three problems:

- **It took the wrong side of the source's mechanism.** Bartlett and O'Hara (2026) find that the makers who sell yes to optimistic takers earn the "YES-optimism tax". A taker who buys no is a taker too. It pays the taker fee and the spread, and these used most of the edge: fees were 6.55% of the starting capital.
- **Few orders filled.** The replay fills a taker's no order only at later trades in which a taker bought no. So 431 of 7,037 orders filled, and the mean exposure was 2.27%.
- **The mean position lost.** No won 49.9% of the time at a mean cost of 55.4c with the fee.

This revision changes only the first point, the order type. It keeps the markets, the window, the band and the stake. It doesn't drop the payrolls series, which lost in the first test: to drop it would fit the rule to that result.

## The claim

When a maker rests a bid for no at a mid-priced Kalshi macro market's last no price, the trades that fill it are trades in which a taker bought yes. Those takers are the optimistic flow that Bartlett and O'Hara (2026) describe. So the bid sells yes to them, as a maker, at the maker fee and without crossing the spread. Held to settlement, these fills earn more than the bill rate.

## The mechanism

Bartlett and O'Hara (2026) find that "traders systematically overbet YES in markets that predominantly settle NO". In broad-based markets, a group that includes Fed decisions, CPI and GDP, takers buy yes on 53.2% of trades, and only 38.4% of the markets settle yes. Makers win 53.9% of broad-based markets. Bürgi, Deng and Whelan (2025) find that Kalshi's takers lose much more than its makers. A resting bid for no is a resting offer of yes. It earns the maker's side of the optimistic yes taker's trade, and the yes takers lose to it.

The contrary evidence, known before this test:

- **Adverse selection.** A maker's bid fills only when a yes taker trades through it, so the yes price has risen past the last trade. A fill is more likely when the takers know something. `kalshi-fed-favourites-maker` and `kalshi-gdp-favourites-maker` bid as makers on other rules and were rejected. Bartlett and O'Hara's title is about this adverse selection.
- **Calibration.** The same paper finds broad-based markets "essentially calibrated", with a gap of only +0.2 percentage points between price and outcome. So the edge may be small even before fees.

## What the dependency graph says

`registry/graphs/all.json` has none of `KALSHI-FED`, `KALSHI-CPI`, `KALSHI-PAYROLLS` or `KALSHI-GDP` as a member, so no edge goes into or out of them. There is no research report `docs/tickers/KALSHI-*.md`. So the thesis uses no edge of the graph, and none agrees or disagrees with it.

## The sources

- Bartlett, R. and O'Hara, M. (2026), "Adverse Selection in Prediction Markets: Evidence from Kalshi", working paper, Stanford Law School and Cornell University. Its data run "from July 2021 through March 11, 2026" (its sample end). Its first version is dated 16 April 2026. Literature issue #1782.
- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19, reviewed in `docs/literature/kalshi-makers-takers.md`.

## The exact rule

- **Markets:** each Kalshi market of the Fed decision (`KALSHI-FED`), CPI (`KALSHI-CPI`), payrolls (`KALSHI-PAYROLLS`) and GDP (`KALSHI-GDP`) series.
- **When:** each day at 00:00 UTC, for each open market that closes within 30 days (`days_to_close: 30`).
- **Signal:** when the last traded yes price is from 30c to 70c (`low: 0.30`, `high: 0.70`), bid for no. Outside that band, bid for nothing.
- **Order:** a maker's bid for no, with a limit at the no price of the last trade (1 minus its yes price). The replay fills it only at trades within a day in which a taker bought yes, at a no price strictly below the limit. It fills at the limit and pays Kalshi's maker fee.
- **Size:** each order spends 2% of the bankroll (`stake: 0.02`). The replay buys a market at most once, and holds it to its payout.
- **Benchmark:** cash.

## The result expected, and what refutes it

Expected: more fills than the taker version, lower fees, a positive return on each dollar staked, a return a year above bills', and an edge that holds after the source's sample end of 11 March 2026.

Refuted: a return a year at or below bills', or a return on each dollar staked at or below zero. That would say that the yes takers who fill a maker's bid know more than the bid, so that the adverse selection is larger than the YES-optimism tax in these markets.

## The test

`scripts/backtest.py kalshi-macro-yes-optimism-maker` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's `KXFED`, `KXCPI`, `KXPAYROLLS` and `KXGDP` markets, from 2 July 2021 to 11 December 2026. The data are the stored pull that the earlier Kalshi units read. The rule is `open_familyoffice/strategies/kalshi/kalshi_macro_yes_optimism_maker.py`, which uses the `step` of `kalshi-macro-yes-optimism-fade` and puts a limit on each order. Its test is `tests/test_kalshi_macro_yes_optimism_maker.py`. Then `scripts/backtest.py kalshi-macro-yes-optimism-maker --family` ran both members again, so that each record counts the family's 2 trials. The first unit stays rejected, with a deflated Sharpe ratio of 0.787 in place of 0.856.

The table below comes from the same replay, with each fill recorded. It is not a second trial. The same method gives the first unit's published table exactly.

## The result

**Rejected.** The bankroll earned 4.4% a year, against bills' +3.7% a year. Its Sharpe ratio was +0.14 and its drawdown 5.8% (`backtests/kalshi-macro-yes-optimism-maker.json`). The mean excess over bills is above zero after costs, and the mean gross exposure is 1.29%. But the deflated Sharpe ratio is 0.529 against the level of 0.95, over 2 trials, and StepM doesn't reject a zero alpha. Of 7,055 orders, 420 filled, and fees were 1.22% of the starting capital, against 6.55% for the taker version. The `after the source` check reports a Sharpe ratio of −0.58 over the 275 days after the source's sample end of 11 March 2026.

The thesis did not hold. The maker's bid did what it was to do on cost: each contract cost 52.1c with the fee, against 55.4c for the taker. But the fills were worse by more than that. No won 46.7% of the time, against 49.9% for the taker's fills, so the average position lost 10.3% of its stake. Weighted by the money staked, the positions earned 2.4% on each dollar, against 9.8% for the taker version:

| Series | Positions | Mean cost with fee | No won | Return on each dollar | Mean return a position |
| --- | --- | --- | --- | --- | --- |
| CPI | 153 | 52.1c | 48.4% | −13.6% | −4.4% |
| Payrolls | 175 | 52.3c | 41.7% | −11.8% | −21.8% |
| GDP | 62 | 51.6c | 53.2% | +75.9% | +2.8% |
| Fed | 19 | 51.2c | 57.9% | +3.7% | +5.6% |

409 positions settled, and 11 are still open. The GDP series' +75.9% on each dollar rests on a few large fills: its mean return a position is only +2.8%. Before the source's sample end, the settled positions earned 12.3% on each dollar (292 positions). After it, they lost 27.9% (117 positions).

This is the adverse selection that the source's title names. A maker's bid for no fills only when a taker buys yes above the last price. Those takers were right more often than the price said, and more often than the takers who sold no to the taker version. The YES-optimism tax that Bartlett and O'Hara measure over all trades doesn't reach a bid that fills only on a rising yes price. The fills didn't grow either: the replay can see a maker's fill only at a trade that goes through the bid, and 420 orders filled, against 431.

## What the unit did without

- **An order book.** The replay fills a maker's bid only at a later trade whose price goes through it. A real bid at the front of the queue would also fill at its own price, from takers who didn't move the price. Those fills may be less adversely selected, and the trades can't show them.
- **A wider universe.** The source finds the YES optimism mostly in single-name markets, which the stored pull doesn't hold.

## Literature

- Bartlett and O'Hara (2026): #1782, already open. No new source was cited.
