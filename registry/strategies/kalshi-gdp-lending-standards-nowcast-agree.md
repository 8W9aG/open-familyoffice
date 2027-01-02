# Buy the side of Kalshi's GDP markets that lending standards favour, when GDPNow agrees

**Correction (#5007).** The old count includes all buy requests. The replay skips repeats while a bid rests or after it buys a market. Disregard any estimate of missing trades below based on the gap between requests and fills. Exposure depends on purchase size, time held and how many markets the rule bought.

Draw `draw-0101050649`: a revise draw for a quarterly strategy in the prediction markets market, on `kalshi-gdp-lending-standards`. This unit is the third trial in that unit's family (`family: kalshi-gdp-lending-standards`). The earlier units' results stay published. This thesis is committed before any code is written and before any backtest is run.

## In brief

- **Claim:** Kalshi's GDP markets lag a 10-point change in banks' lending standards when GDPNow agrees with the side that the change favours.
- **Rule:** After net tightening rises 10 points buy no, and after it falls 10 points buy yes, at 15c to 85c within 90 days of the close, with 3% each, if GDPNow is past the threshold.
- **Result:** Sharpe +0.19 and +3.9% a year, against bills' +3.7% a year, from 2021 to 2027, with a drawdown of 0.8%; rejected.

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

## The test

`uv run python scripts/backtest.py kalshi-gdp-lending-standards-nowcast-agree`, on 2027-01-01. The contract replay ran on daily decisions from 2021-07-02 to 2027-01-01 (2,010 days). The rule and its parameters are the thesis's, fixed before the run, and this was the only run. The two earlier units then ran again as of their own records' times. Their returns stayed the same, and their records now count the family's 3 trials. Both stay `rejected`.

## The result

- **Verdict:** `rejected`. A return of +3.9% a year against bills' +3.7% a year, a Sharpe ratio of +0.19, and a drawdown of 0.8% (`backtests/kalshi-gdp-lending-standards-nowcast-agree.json`). These are net of costs and before UK tax.
- **Checks failed:** the deflated Sharpe ratio (0.415 against the level 0.95, over 3 trials), StepM, and the excess after costs and tax (a one-sided p of 0.33 over 67 months, against the level of 0.10).
- **Fills:** 38 of 950 orders filled at a later taker trade. The fees were 0.18% of the starting capital. The mean gross exposure was 0.26%.
- **By year,** the excess over bills (my own sum of the record's daily series, not a harness check): +1.00% in 2022, −0.35% in 2024, −0.05% in 2025, and within 0.03% of 0 in the other years.
- **After the source:** all 2,010 days are after Lown and Morgan (2006), so the check has no span before it to compare.

The breakdown below is my own diagnostic, not a harness check and not another trial. It runs the harness's `replay` again with each fill recorded. For both units in the table, its daily returns match the record's.

| | The parent | This unit |
| --- | ---: | ---: |
| Positions | 65 | 38 |
| Share that won | 43% | 68% |
| Mean cost of a contract, with fees | 55c | 70c |
| Profit | −$2,760 | +$626 |
| Profit in the second and third quarters of 2025 | −$3,836 | −$48 |
| Profit in every other quarter | +$1,076 | +$674 |

- **The whole gain over the parent comes from 2025.** The check removed $3,788 of the parent's loss in those two quarters, the ones that the filter was chosen after. In every other quarter together, it made $402 less than the parent.
- **The side won no more often than its price said.** It won 26 of 38 positions, 68%, at a mean cost of 70c. The check raised the share that won, but it also chose dearer contracts: the market had already priced most of what GDPNow said.
- **One quarter makes the profit.** The four no positions on the second quarter of 2022 made $1,416. Without them, the other 34 positions lost $790.
- **Where both readings were wrong:** in the first quarter of 2024, standards had eased and GDPNow was above the thresholds, but 6 of 7 yes positions lost, for −$855.

**Did the thesis hold?** No. Two of its tests of refutation are met: the verdict is `rejected`, and the side won no more often than its mean cost. The return a year and the Sharpe ratio are a little above bills', so the other two are not. The filter did what it was chosen to do, which was to remove the loss of 2025. Outside those quarters it did not help. So the better Sharpe ratio is hindsight, not evidence that the survey and the nowcast together lead the market. With 38 positions in 12 quarters, the test has little power either way.

The family now has three trials on about eight large changes in the survey. Another filter on the same few quarters would be fitted to them. More quarters, or fills at the quotes, would say more.

## What the unit had to do without

- **Fills at the quotes.** The replay recorded 38 fills from 950 requests. The other 912 requests could include skipped repeats. The parent's `wanted` entry for Kalshi's historical order book covers this.
- **A measure of credit supply alone.** The survey mixes banks' outlook with their supply of credit. The parent's `wanted` entry for loan demand (`DRSDCILM`) would help to separate the two. It is not registered here.
- **The paper's full text,** as for the parent: only its abstract was read.
- **A long sample.** Kalshi's GDP markets start in 2021.

## Literature

Lown and Morgan (2006) is in #1628 and Higgins (2014) is in #1769, both literature issues opened before this draw. So no new issue was opened.
