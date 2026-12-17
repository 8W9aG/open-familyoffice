# Bid as a maker for the side of Kalshi's GDP markets that the last change in lending standards favours

Draw `draw-1217171119`: a revise draw for a quarterly strategy in the prediction markets market, of `kalshi-gdp-lending-standards`. This thesis was written before any code and before any test. This unit is a new trial in the family of `kalshi-gdp-lending-standards`. It does not replace that unit, whose result stays published.

## In brief

- **Claim:** After a 10-point change in the loan officer survey's net tightening, a maker's bid for the side it favours in Kalshi's GDP markets beats bills.
- **Rule:** After a rise bid for no, after a fall bid for yes, at the last price from 15c to 85c in GDP markets within 90 days, with 3% each, as a maker.
- **Result:** +3.4% a year against bills' +3.7% a year (Sharpe -0.40) from 2021 to 2026, with a drawdown of 0.7% and 0.29% exposure; rejected.

## The claim

When the newest loan officer survey shows a rise of 10 points or more in the net percentage of banks that tightened their standards for business loans, the quarter's real GDP growth is more likely to fall short of Kalshi's thresholds than the GDP markets price. After a fall of 10 points or more, growth is more likely to beat them. A maker who bids for that side of each Kalshi GDP market that closes within 90 days, at the side's last traded price, and who holds each contract to its payout, earns more than Treasury bills after Kalshi's maker fee.

## What failed in the parent

`kalshi-gdp-lending-standards` bought the same sides as a taker, and it was rejected: +3.1% a year against bills' +3.7% a year, a Sharpe ratio of −0.63, and a mean gross exposure of 0.36%. Two things failed:

- **The fills.** The replay fills a taker's order only at a later trade in which a taker bought the same side. Only 65 of its 2,485 orders found such a trade. So the test had little power, and the exposure was under the harness's least of 1%.
- **The fee.** Each fill paid Kalshi's taker fee, 0.07 × P × (1 − P) a contract. The fees were 0.36% of the starting capital, against a loss of about 0.6% a year to bills.

The parent's write-up also found that most of the loss came from one survey, the rise of May 2025. This revision doesn't change the signal or its threshold to avoid that survey: a change chosen after the loss would be fitted to it.

## The mechanism

- **The signal is the parent's.** Lown and Morgan (2006) find that shocks to the survey's lending standards go with changes in real output. When banks tighten, firms that depend on bank credit spend and hire less, and growth slows. The survey comes out once a quarter, and the GDP markets trade little far from the advance estimate. The thesis is that their prices don't take in all of a change in the survey.
- **The maker's side of the book.** Bürgi, Deng and Whelan (2025) find that on Kalshi the makers earn much more than the takers: −11.99% against −31.46% after fees on average. A maker sells the takers' demand for immediacy. The maker's fee is a quarter of the taker's, 0.0175 × P × (1 − P) a contract.
- **More fills.** A bid fills at a trade in which a taker bought the other side, which the parent's taker order could not use. After a rise in tightening, the bid is for no, and it fills when a taker buys yes, that is, when a trader bets that growth beats the threshold. The thesis is that some of these traders read the recent prints and the nowcasts, and not the survey.
- **Who loses:** the GDP market's takers who buy the side that the survey argues against.

The risk is adverse selection. The replay fills a bid only when a taker of the other side trades through it, that is, when the bid's side has become cheaper. A nowcast or a monthly release that moves against the side makes such trades. So the fills may come most often when the side has become less likely. `kalshi-gdp-favourites-maker` met this: its bids filled 98 times, against its parent's 117 taker fills, and it lost more on each dollar staked. The difference here is that the side is chosen by a survey, not by the market's own price, so a fill is not a bet that the market's favourite stays the favourite.

## The sources

- **Main source:** Lown, C. and Morgan, D. P. (2006). The credit cycle and the business cycle: new findings using the loan officer opinion survey. *Journal of Money, Credit and Banking* 38(6), 1575–1597. As the parent records, only its abstract was read, as the full text is behind a paywall. **Sample end:** not stated in the abstract, so none is given. **Published:** 2006, with no day stated, so the `source` field gives the year, as the parent's does. Kalshi's GDP markets start in 2021, so all of the backtest is after the source. Open literature issue #1628 covers the paper.
- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19, reviewed in `docs/literature/kalshi-makers-takers.md`. Its sample runs from 2021 to April 2025, and its text is dated September 2025, with no day for either. It is the basis for the maker's bid, not for the signal, so the spec's `source` stays Lown and Morgan's.
- The parent's write-up, `registry/strategies/kalshi-gdp-lending-standards.md`, and `kalshi-gdp-favourites-maker`, which made the same change to another GDP rule.

## What the dependency graph says

`registry/graphs/all.json` has no `KALSHI-GDP` member, so the graph has no edge into the GDP markets. The research report `docs/tickers/DRTSCILM.md` (`data_through: 2026-10-01`) says in section 4 that the latest build has no usable edge from the survey. So the thesis uses no edge of the graph, and none agrees or disagrees with it. The rule is not one of that report's ideas.

## The exact rule

Each day at 00:00 UTC, read `DRTSCILM` as known then (`params["signals"]`). Keep the latest value of each survey date.

- **The change:** the newest survey's value less the value of the survey before it, in net percentage points.
- **The side:** after a rise of `move` = 10 points or more, the side is no. After a fall of 10 points or more, the side is yes. Otherwise, or with fewer than two surveys known, there are no orders.
- **The markets:** each open `KALSHI-GDP` market with a numeric threshold in its id, with a trade by the decision, that closes within `days_to_close` = 90 days.
- **The bid:** when the side's last traded price is from `low` = 15c to `high` = 85c, a bid of `stake` = 3% of the bankroll for that side, with a limit of that last traded price. These are the parent's orders, each with a limit.
- **The fill:** as a maker, at the limit, only at a later trade in which a taker bought the other side and this side's price is strictly below the limit, up to that trade's size, within one day. Kalshi's maker fee is paid on each fill. A bid that doesn't fill is made again the next day, at the new last price, while the side holds. Each market is bought at most once.
- **Exit:** none. Each contract is held to its payout. Idle cash earns the bill rate.
- **Benchmark:** `cash`.
- **Parameters:** the parent's, unchanged and not searched: `days_to_close: 90`, `move: 10`, `low: 0.15`, `high: 0.85`, `stake: 0.03`. The only change is the limit.

## The result expected, and what refutes it

- **Expected:** more fills than the parent's 65, lower fees for each dollar staked, and a mean excess over bills above 0.
- **Refuted by:** a return a year at or below bills', a Sharpe ratio over bills at or below 0, or a `rejected` verdict. If the bids fill mostly after the side's price has fallen, and the filled contracts pay less than their limits, adverse selection explains the refutation. If the bids fill no more often than the parent's orders, or the exposure stays under the harness's least of 1%, the replay still can't judge the claim.

## The test

`uv run python scripts/backtest.py kalshi-gdp-lending-standards-maker --family`, on 2026-12-17. The contract replay ran on daily decisions from 2021-07-02 to 2026-12-17 (1,995 days). The spec and the parameters were fixed before the run. The same command reran the parent, so that both records count the family's 2 trials. Two earlier starts of the run were stopped before they finished, to fix a docstring that failed the lint. Their results were not read, and the module's rule did not change.

## The result

- **Verdict:** `rejected`. A return of +3.4% a year against bills' +3.7% a year, a Sharpe ratio of −0.40, and a drawdown of 0.7% (`backtests/kalshi-gdp-lending-standards-maker.json`).
- **Checks failed:** the deflated Sharpe ratio (0.159 against the level 0.95, over 2 trials), StepM, and the excess after costs and tax (a mean excess of −0.0008% a day). The position check passed on its 65 fills. The mean gross exposure was 0.29%.
- **Fills:** 65 of 2,485 bids filled, the same count as the parent's 65 orders, but on other trades and other prices. The fees were 0.07% of the starting capital, against the parent's 0.42%.
- **The filled contracts:** my own replay of both units, with the harness's `replay`, not a check of the harness. 26 of the maker's 65 positions paid out, against 28 of the parent's 65. The mean return on each position's cost was −37.0%, against the parent's −29.1%.
- **By year,** the excess over bills (my own sum of the record's daily series): −0.21% in 2021, −0.14% in 2022, +0.05% in 2023, +0.23% in 2024, −1.53% in 2025, and 0.00% in 2026. The parent's no side after the rises of 2022 earned +1.55% that year. The maker's bids for no filled less of it. As for the parent, the survey's rise of May 2025 gave the largest loss.
- **After the source:** all 1,995 days are after Lown and Morgan's publication, 2006-12-31, so the split says nothing more than the full result: the mean excess after that date is −0.001% a day, below 0.
- **The parent's rerun:** +3.3% a year, Sharpe −0.34, a drawdown of 1.8%, and `rejected`, over 2 trials. Its verdict did not change. The record on `main` already gave these numbers, so only the trial count and one more day changed. The parent's summary still gives its first run's Sharpe ratio, −0.63, from before later changes of the harness's protocol.

**Did the thesis hold?** No. Each of its tests of refutation is met: the return a year is below bills', the Sharpe ratio over bills is below 0, and the verdict is `rejected`. The maker cut the fees by five sixths, as expected. But it did not fill more often than the parent, so the test still has little power. And each filled position lost more, which is the adverse selection that the thesis named: a bid fills when a taker sells the side, that is, when the side's price falls. This is the result of `kalshi-gdp-favourites-maker` and of the Fed maker revisions again.

## What the unit had to do without

- **Fills.** Kalshi's GDP markets trade little far from the advance estimate. A bid fills only at a later trade that goes through it, so 2,420 of 2,485 bids found none. Without the order book, the replay can't see the queue at the bid, or a quote that would let the bid rest one cent better. The parent's `wanted` entry for the historical order book covers this.
- **The paper's full text,** as for the parent: only Lown and Morgan's abstract was read.
- **A long sample.** Kalshi's GDP markets start in 2021, so the sample holds one tightening cycle and eight signals.

## Literature

Lown and Morgan (2006) is covered by the open literature issue #1628. Bürgi, Deng and Whelan (2025) is reviewed in `docs/literature/kalshi-makers-takers.md`. So no new literature issue was opened.
