# Bid as a maker for a favourite in four Kalshi macro series after a quiet day's 10c fall

Draw `draw-1230220625`: a revise draw for a daily strategy in the prediction markets market. It revises `kalshi-daily-vwap-reversal` as the sixth trial in the `kalshi-daily-reversal` family. I wrote this thesis before any code or test of this unit. I did not count or price the new series' moves first.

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
