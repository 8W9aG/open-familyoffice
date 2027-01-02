# Bid as a maker for a favourite in four Kalshi macro series after a quiet day's 10c fall

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

Draw `draw-1230220625`: a revise draw for a daily strategy in the prediction markets market. It revises `kalshi-daily-vwap-reversal` as the sixth trial in the `kalshi-daily-reversal` family. I wrote this thesis before any code or test of this unit. I did not count or price the new series' moves first.

## In brief

- **Claim:** A quiet day's 10c fall in a favourite reverses in all of Kalshi's macro series, the GDP markets included.
- **Rule:** After a quiet day's 10c move inside 30 days, bid for the fallen side at 50c to 85c for 24 hours with 5% of the bankroll, and hold it.
- **Result:** Sharpe +0.47 and +5.3% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 4.2%; rejected.

## What failed before

- `kalshi-daily-vwap-reversal` faded a day's 10c move in the volume-weighted price of Kalshi's Fed, CPI and payrolls markets, as a taker. It filled 118 orders in five and a half years. Its mean gross exposure was 0.66%, and its deflated Sharpe ratio was under 0.95. Its CPI and Fed positions lost.
- `kalshi-quiet-day-vwap-reversal` left out the days with a CPI, payrolls or FOMC release. It did better, but it filled only 83 orders.
- `kalshi-lone-rung-vwap-reversal` added a test of the neighbouring thresholds. Its own test refuted that filter.
- `kalshi-quiet-favourite-vwap-maker` bid as a maker, and only for sides from 50c to 85c. It has the family's best Sharpe ratio, +0.84. One check rejected it: the deflated Sharpe ratio, 0.842 over 5 trials. Its write-up says that 34 filled positions are "too thin to clear that bar".

Each revision since the drawn unit cut the number of positions, from 118 to 34. So each one had less evidence, whatever its edge. Another filter would make this worse. This revision adds no filter to the choice of a trade. It takes the best rule as it is, with every parameter unchanged, to a fourth series: Kalshi's markets on US GDP growth (`KALSHI-GDP`).

## The claim

Consider a Kalshi Fed, CPI, payrolls or GDP side that falls 10c in volume-weighted price between two quiet days, and still trades from 50c to 85c. A maker bid that rests at that side's last price for 24 hours, and holds each fill to settlement, earns more than bills after Kalshi's maker fee. The reversal is not a feature of the three series that the family was built on: it also holds in the GDP markets, which the family has never traded.

## The mechanism

The mechanism is that of `kalshi-quiet-favourite-vwap-maker`, and nothing in it is special to three series:

- **Overreaction to a price move.** Sung et al. (2019) found that bettors on an exchange over-react to price movements. On a day with no release that settles these markets, a 10c fall is more likely order pressure than news.
- **Pay for liquidity.** The resting bid buys from the impatient seller. A maker pays one quarter of the taker's fee. Makers earn after fees only at 50c and over (Bürgi, Deng and Whelan, 2025).
- **Who loses:** the traders who push a favourite down on a quiet day, and those who chase the longshot side.

GDP markets have the same form. Each event is a ladder of thresholds on one number, with the same venue, the same fee and the same kind of trader. If the edge is a general one, it should show there. If it is an accident of the three series, it should not.

There are two reasons for doubt. First, a maker's bid fills only when a later trade goes through it, so it fills most when the fall continues. Second, GDP is the sum of data that arrive all quarter, such as retail sales and trade. `kalshi-release-morning-follow` found that a GDP or Fed market's move after such a release tends to continue. Those releases are not on this rule's list, so some GDP falls on "quiet" days are news.

## The sources

- Sung, M.-C., McDonald, D. C. J., Johnson, J. E. V., Tai, C.-C. and Cheah, E.-T. (2019), "Improving prediction market forecasts by detecting and correcting possible over-reaction to price movements", *European Journal of Operational Research* 272(1), 389–405. It is the source of the family's idea. It was published in 2019. The page that the first trial could read states no sample end, so the spec gives none. Issue #1743 asks for its review.
- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`: makers earn more than takers, and only at 50c and over.
- The five earlier trials of this family. Their results chose this rule, so its result on the first three series is not independent evidence. Its result on the GDP markets is the only new evidence here.

## What the dependency graph says

`docs/tickers/KALSHI-FED.md` says that the graph has no edge to or from `KALSHI-FED`, because the series has no price. The other three series have no report, and the same reason applies to them. The thesis uses no graph edge.

## The exact rule

- Series: Kalshi's `KXFED`, `KXCPI`, `KXPAYROLLS` and `KXGDP`, with their earlier series, as their tickers name them.
- Decision: once a day at 00:00 UTC, for each open market that closes within `days_to_close` = 30 days. The replay buys each market at most once.
- Quiet: no order on a day when a CPI release, an Employment Situation release, an FOMC statement or a GDP release fell in the two days before the decision (`macro-calendar`). The first three are the earlier rule's. The GDP release is added for the same reason: it settles the fourth series. The list applies to every market, as before.
- Move: `p` is the volume-weighted mean yes price of the last `lookback` = 1 day, and `p0` is that price for the day before it. A market is skipped when either day traded fewer than `min_contracts` = 100 contracts.
- Side: only when `p` is from 1 − `cap` = 0.15 to `cap` = 0.85. If `p` − `p0` ≥ `move` = 0.10, the side is no. If `p0` − `p` ≥ `move`, the side is yes.
- Favourite: `s` is the side's price at the market's last trade, rounded to the cent. The order stands only when `low` = 0.50 ≤ `s` ≤ `cap`.
- Entry: a maker bid at `s` for `stake` = 5% of the bankroll. It rests for `rest` = 24 hours, or until the market closes. It fills only at later trades in which a taker sold that side below `s`, up to each trade's size, at Kalshi's maker fee.
- Exit: none. Each fill is held to settlement. Idle cash earns the bill rate.
- Benchmark: cash.

Every parameter is `kalshi-quiet-favourite-vwap-maker`'s. I try no other value.

## The result expected, and what refutes it

Expected: more filled positions than the parent's 34, a mean gross exposure above its 0.44%, and a Sharpe ratio near its +0.84. The GDP positions alone earn more than 0 on the dollars staked, after fees. GDP is quarterly, so I expect few of them.

- A mean excess return over bills at or below 0 refutes the claim. So does a rejection by the harness over the family's 6 trials.
- A net result at or below 0 on the GDP positions alone refutes the part of the claim that is new: that the reversal holds outside the first three series. This holds even if the whole unit beats bills.
- A deflated Sharpe ratio at or below the parent's, on the same 6 trials, means that breadth did not repair what failed.

## The test

`scripts/backtest.py kalshi-four-series-favourite-vwap-maker` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`). The data are the trades and settlements of Kalshi's `KXFED`, `KXCPI`, `KXPAYROLLS` and `KXGDP` markets from 2 July 2021 to 30 December 2026 (2,008 daily periods), and four `macro-calendar` series. The rule is `open_familyoffice/strategies/kalshi/macro/kalshi_four_series_favourite_vwap_maker.py`, with tests in `tests/test_kalshi_four_series_favourite_vwap_maker.py`. The five earlier members ran again, each as of its own record's time, so every record counts 6 trials. No verdict changed.

The splits by series come from a second replay of the same rule, which matches the record's returns. They are a reading of the result, not a further trial.

## The result

**Rejected, and both parts of the claim are refuted.** The bankroll earned +5.3% a year, against bills' +3.7% a year. Its Sharpe ratio was +0.47 and its drawdown 4.2% (`backtests/kalshi-four-series-favourite-vwap-maker.json`). These figures are net of costs and before UK tax. The deflated Sharpe ratio is 0.557 over the family's 6 trials, against the level of 0.95. StepM does not reject a zero alpha. The excess over bills after costs and UK tax has a one-sided p of 0.159, not under the level of 10%. The mean excess over bills is above 0, but too small to tell from luck. The whole span is after the source's publication in 2019, so the `after the source` check reads the same run: the mean excess is above 0.

Against the drawn unit and the parent, each over 6 trials:

| | `kalshi-daily-vwap-reversal` | `kalshi-quiet-favourite-vwap-maker` | this unit |
| --- | ---: | ---: | ---: |
| Orders | 213 | 49 | 54 |
| Filled | 118 | 34 | 35 |
| Fees (% of capital) | 3.17% | 0.40% | 0.33% |
| A year | +6.1% | +6.6% | +5.3% |
| Sharpe | +0.55 | +0.84 | +0.47 |
| Drawdown | 3.3% | 3.5% | 4.2% |
| Deflated Sharpe ratio | 0.628 | 0.847 | 0.557 |

The fourth series did not bring breadth. It added 7 filled positions, and its release days took 6 away, so the total rose from 34 to 35. The return on each dollar is the net result over the dollars staked, with fees:

| Series | Orders | Positions | Won | Return on each dollar | Net result | The parent's net result |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| CPI | 28 | 19 | 68.4% | -23.8% | -$4,017 | -$4,892 |
| Fed | 7 | 6 | 83.3% | +57.5% | +$14,518 | +$19,352 |
| Payrolls | 5 | 3 | 100.0% | +79.1% | +$1,083 | +$3,114 |
| GDP | 10 | 7 | 71.4% | -40.1% | -$2,493 | not traded |

The orders are counted once for each market, so they sum to 50 and not to 54: a bid that does not fill can be placed again.

**The GDP markets lost.** This is the only evidence that the earlier trials did not choose, and the thesis named it as a refutation. Seven positions are few, though. One of them, a bid for yes on growth above 2.5% for the last quarter of 2025, lost $3,857. The other six made $1,364 together. So the result does not show that GDP falls continue. It shows no sign that they reverse.

**The parent's result is fragile.** The added GDP release days also stop bids in the first three series. They removed 6 of the parent's 34 positions, which had made $5,245 net. Two of those made more than that sum between them: a Fed bid on 26 May 2023 (+$4,089) and a payrolls bid on 1 May 2025 (+$3,458). Each came the day after a GDP release. That list of quiet days is as reasonable as the parent's, and the thesis fixed it before the test. The parent's Sharpe ratio of +0.84 depended on a handful of large fills: four Fed positions made $18,502, more than its whole net result of $17,573. A rule with a real edge would not lose so much of it to 6 positions.

## What this says about the family

Six trials have now changed how the move is read, which days count, which side is bought, how the order fills and which markets it trades. None has passed. CPI has the most positions in this unit and in its parent, and it lost money in both. The profit comes from a few Fed fills. A better filter can't repair this, because the evidence is too thin to judge a filter. I would not revise this family again until there is more data, such as an order book or more years.

## What it had to do without

- No historical order book. A maker's bid fills only when a later trade goes through it, which selects the falls that continue. 19 of 54 orders did not fill.
- Few GDP markets. GDP is quarterly, and only 10 of its markets had a qualifying fall on 100 contracts a day.
- Only the releases that settle the four series count as news. Retail sales, trade and other data that move GDP markets still pass as quiet days.
- A short sample with no crisis.
- The source studied a betting exchange, not Kalshi. The page that could be read states no sample period.

## Literature

- Sung et al. (2019): open issue #1743.
- Bürgi, Deng and Whelan (2025): `docs/literature/kalshi-makers-takers.md`.
- No new source was cited, so no new issue was opened.
