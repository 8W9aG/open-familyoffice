# Buy the side of Kalshi's GDP markets that lending standards favour, when GDPNow agrees

Draw `draw-0101050649`: a revise draw for a quarterly strategy in the prediction markets market, on `kalshi-gdp-lending-standards`. This unit is the third trial in that unit's family (`family: kalshi-gdp-lending-standards`). The earlier units' results stay published. This thesis is committed before any code is written and before any backtest is run.

## The claim

The side of a Kalshi GDP market that the last large change in banks' lending standards favours is underpriced when the Atlanta Fed's GDPNow nowcast of the same quarter, as known then, is on the same side of the market's threshold. So buying no after a rise in net tightening of 10 points or more, and yes after a fall of 10 points or more, only when GDPNow agrees, earns more than Treasury bills after Kalshi's fees.

## What failed in the earlier units

- **The parent, `kalshi-gdp-lending-standards`,** bought the survey's side as a taker and was rejected: +3.3% a year against bills' +3.7% a year. Most of its loss came from one survey. Net tightening rose in May 2025, after the tariffs, and the rule bought no. Growth in the second and third quarters of 2025 was strong, so the no contracts lost.
- **The first revision, `kalshi-gdp-lending-standards-maker`,** changed only how the orders fill. It was rejected too, at +3.4% a year. It cut the fees, but its bids filled as often as the parent's orders, and each filled position lost more.

So cheaper fills did not help, and the fault that is left is the signal. The survey gives one number for the whole economy, once a quarter. The parent bought its side at every threshold, for up to three months, whatever the data of the quarter said. This revision addresses that fault. It does not address the few fills, and it can only make them fewer.

## The mechanism

- **Lending standards lead output.** Lown and Morgan (2006) find that shocks to the survey's standards go with changes in real output. The survey is also partly an opinion: banks tighten when their outlook darkens (`docs/tickers/DRTSCILM.md`, section 5). A rise that comes from the outlook alone need not cut the supply of credit, or growth.
- **GDPNow as a check.** GDPNow adds up the quarter's monthly data into an estimate of GDP growth. A change in credit that has begun to move output should show there. When the nowcast is on the other side of the threshold, the quarter's data contradict the survey. When both agree, the side rests on two separate readings: what banks say, and what the data show.
- **Why the market may still lag.** Wolfers and Zitzewitz (2004) list some lag on thin markets among a prediction market's faults (`docs/literature/prediction-markets-survey.md`). Kalshi's GDP markets are thin.
- **Who loses:** Kalshi GDP traders who price a quarter from the last print or a headline, against both credit and the quarter's data.

The check may also remove the edge. A market that reads GDPNow prices it already, and the survey is worth most where it says something that the nowcast does not. `kalshi-gdp-nowcast`, which bought GDPNow's side alone, only matched bills (Sharpe +0.02).

**Hindsight.** This revision comes from the parent's write-up, which names the survey that lost. I also know that growth was strong in those quarters, and that `kalshi-gdp-industrial-production-nowcast-agree` made the same change to another signal and was rejected at a small profit (Sharpe +0.15). So the filter may remove the loss of 2025 because it was chosen after it. A better result than the parent's is therefore weak evidence. The deflated Sharpe ratio counts all three trials of the family, but not the units outside it.

## The sources

- **Main source:** Lown, C. and Morgan, D. P. (2006). The credit cycle and the business cycle: new findings using the loan officer opinion survey. *Journal of Money, Credit and Banking* 38(6), 1575–1597. As the parent records, only its abstract was read. **Sample end:** not stated there, so none is given. **Published:** 2006, with no day stated. Kalshi's GDP markets start in 2021, so the whole test is after the source. Literature issue #1628 covers the paper.
- **The check:** Higgins (2014), "GDPNow: A Model for GDP 'Nowcasting'", Federal Reserve Bank of Atlanta Working Paper 2014-7, in literature issue #1769. It is the basis for the filter, not for the signal.
- Wolfers and Zitzewitz (2004), reviewed in `docs/literature/prediction-markets-survey.md`, for the lag only.

## What the dependency graph says

`KALSHI-GDP` is not a member of `registry/graphs/all.json`, so the graph has no edge into the GDP markets. The reports `docs/tickers/DRTSCILM.md` and `docs/tickers/GDPNOW.md` (both `data_through: 2026-10-01`) say that the latest build has no usable edge for either series. So the thesis uses no edge of the graph, and none agrees or disagrees with it. The rule is not one of those reports' ideas.

## The exact rule

Each day at the replay's decision time (00:00 UTC), read `DRTSCILM` and `GDPNOW` as known then.

- **The side and the markets:** the parent's, unchanged. The change is the newest survey's value less the value of the survey before it. After a rise of `move` = 10 points or more the side is no, and after a fall of 10 points or more it is yes. The markets are the open `KALSHI-GDP` markets with a numeric threshold, with a trade by the decision, that close within `days_to_close` = 90 days, where the side's last traded price is from `low` = 15c to `high` = 85c.
- **The check:** the latest nowcast of the market's quarter known at the decision. Yes needs the nowcast at `margin` = 0 points or more above the threshold, and no needs it at 0 points or more below. With no nowcast of that quarter, there is no order.
- **The order:** a taker order of `stake` = 3% of the bankroll. The replay buys each market once, pays Kalshi's taker fee, and holds the contract to its payout. Idle cash earns the bill rate.
- **Benchmark:** `cash`.
- **Parameters, fixed before the test and not searched:** the parent's five, and `margin: 0`, the least check that the nowcast is on the side's side of the threshold.

## The result expected, and what refutes it

- **Expected:** fewer positions than the parent's 65, a side that wins more often than its mean price, and a mean excess over bills above 0 after fees.
- **Refuted by:** a return a year at or below bills', a Sharpe ratio over bills at or below 0, or a `rejected` verdict. A share of wins at or below the mean cost of a contract would also refute it, even with a profit. With so few positions the test may lack power. Then the replay can't judge the claim, and that does not make the claim false.
