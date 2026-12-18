# Buy the underdog of Polymarket's daily Bitcoin market on the days of the main US macro releases

Draw `draw-1213201758`: an explore draw for a weekly strategy in the prediction markets market. Its first suggestion, `POLYMARKET-US-ELECTIONS`, comes from the `polymarket-prices` dataset, which has prices but no trades. So the contract replay can't fill an order on it (`event_contracts.DATASETS` reads only `kalshi` and `polymarket`), as `polymarket-btc-weekend-favourites` found. This unit uses `POLYMARKET-BTC-DAILY`, and reads the days of the US macro releases from the registered `macro-calendar` dataset. No Polymarket unit has read that calendar yet. This thesis was written before any test of this rule.

What I read before it, and so what this thesis may have seen:

- The theses and results of `polymarket-btc-daily-favourites` and `polymarket-btc-weekend-favourites`. At 00:00 UTC, the favourites from 70c to 95c won 2.0 points more often than their last price from Monday to Friday, and 4.7 points more at the weekend. Those tables don't split the weekdays by release days, and I didn't read any split of them.
- The one-line results of `polymarket-btc-daily-final-hours-favourites`, `polymarket-btc-weekend-fresh-favourites`, `polymarket-btc-daily-fair-value` and `polymarket-btc-monday-up`.

## In brief

- **Claim:** On days of the main US 08:30 releases, the underdog in Polymarket's daily Bitcoin market at 00:00 UTC wins more often than its price says.
- **Rule:** On a day with CPI, payrolls, PPI, GDP or retail sales, buy the side at 10c to 45c at 00:00 UTC with 5% of the bankroll, held to resolution.
- **Result:** Sharpe +0.50 and +20.9% a year, against bills' +4.0% a year, from 2025 to 2026, with a drawdown of 33.2%; rejected.

## The claim

On a weekday when the BLS, the BEA or the Census Bureau publishes one of the main US macro releases at 08:30 New York time, the underdog in Polymarket's daily Bitcoin market at 00:00 UTC wins more often than its price says.

## The mechanism

Each market asks whether Bitcoin's price at noon New York time is above its price at noon the day before. At 00:00 UTC, about 8 of the market's 24 hours have passed. Bitcoin's move in those hours made one side the favourite. The chance that the favourite still wins depends on how much Bitcoin moves in the 16 hours that are left: the more it moves, the nearer the chance is to 50%.

A scheduled release at 08:30 New York time (12:30 or 13:30 UTC) falls in those hours. Since the US spot ETFs started in January 2024, and before them, Bitcoin has traded as a risk asset that moves on inflation and jobs news. So on a release day, the hours that are left should move more than on an average weekday. A price set from an average day's move then makes the favourite too dear and the underdog too cheap.

The weekend unit tested the same idea from the other side: when the hours left move less, the favourite is too cheap. Its favourites did better at the weekend than on weekdays, but by too little to show (t about 0.6). This unit tests the days on which the hours left should move most.

Who loses: the takers who buy the favourite in the first hours of the market and don't price the release, and the makers who quote the underdog at an average day's price.

## The sources

- Snowberg and Wolfers (2010), `docs/literature/favourite-longshot-bias.md`: in betting markets, long shots are overpriced on average. That bias runs against this rule, so the release effect must be larger than it.
- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`: the favourite–longshot bias on Kalshi. It runs against this rule too.
- Page and Clemen (2013), `docs/literature/prediction-market-calibration.md`: the bias shrinks near expiry. These markets have 16 hours left.
- The larger move on release days is this run's own premise, not a source's result. The test checks it on Bitcoin's own hourly prices before the series starts, as the section on the result says. No source gives a sample end or a day of publication for this rule, so the spec has no `source`.
- `polymarket-btc-daily-favourites` and its revisions read the same market at the same time, with a band of the same last price. This unit buys the other side, on a subset of their weekdays, to test the same question: does the price allow for the hours that are left? So it is a new trial in their family (`family: polymarket-btc-daily-favourites`), and the family's members are run again to count it.

## What the dependency graph says

`POLYMARKET-BTC-DAILY` has no research report in `docs/tickers/`, and no strategy that uses a graph edge reads it. The rule uses no edge from the graph.

## The exact rule

- Series: Polymarket's `btc-up-or-down-daily` (`POLYMARKET-BTC-DAILY`). The first outcome is Up.
- Releases: from the `macro-calendar` dataset, the days of five releases from FRED's release calendar, each at its usual 08:30 New York time: CPI (`release.10`), the Employment Situation (`release.50`), PPI (`release.46`), GDP (`release.53`) and retail sales (`release.9`). The dataset makes each day known from 00:00 New York time on the day before, so a rule at 00:00 UTC on the day can read it. The five are chosen before the test, as the 08:30 releases that markets watch most. Weekly jobless claims are left out.
- Decision: at 00:00 UTC each day, for each open market that closes within `days_to_close` = 1 day. That is the market that closes on the same day, about 16 hours later. The rule buys only when one of the five releases has a time after the decision and at or before the market's close. On the other days it buys nothing. Each market is bought at most once.
- Underdog: the last traded Up price before the decision. From `low` = 0.10 to `high` = 0.45, buy Up. If the Down price, rounded to the cent, is from 0.10 to 0.45, buy Down. Else buy nothing. The band mirrors the favourites' band of 55c to 90c, chosen before the test and not tuned.
- Stake: `stake` = 5% of the bankroll per market, as the daily unit.
- Fill: as a taker, at the prices of later trades in which a taker bought the same side, as the replay does for every Polymarket unit. Polymarket's taker fee is paid on each fill.
- Exit: none. Each contract is held to its resolution.
- Benchmark: cash.

## The result expected, and what refutes it

- **Premise check, before the series:** on Coinbase's BTC-USD hourly bars before 2025-03-16, the standard deviation of Bitcoin's move from 00:00 to 16:00 UTC is larger on the weekdays with one of the five releases than on the other weekdays. If it is not larger, the mechanism is wrong, whatever the replay shows.
- **Expected:** the underdogs win more often than their mean fill price by more than the fee, the return on the money staked is above 0, and the underdogs' edge (win rate less mean price) on release days is larger than on the other weekdays.
- **Refuted:** the underdogs win no more often than their fill price says, or the return on the money staked is 0 or less after fees, or their edge on release days is no larger than on the other weekdays. The verdict label is not `candidate`.

## The test

The thesis above was committed before any test, and the rule was not changed after it. The spec needed one new ticker: `RETAIL-SALES-RELEASE`, the days of FRED's release 9 from `macro-calendar`, because the registry refuses a series that no ticker names.

- **Premise check.** I ran it after the replay, on data from before the series starts: Coinbase's BTC-USD hourly bars to 2025-03-15. It compares the log move from 00:00 to 16:00 UTC on weekdays with one of the five releases against the other weekdays.

  | Span | Release weekdays | Standard deviation | Mean absolute move | Other weekdays | Standard deviation | Mean absolute move |
  |---|---|---|---|---|---|---|
  | 2018 to 2025-03-15 | 443 | 3.22% | 2.11% | 1,437 | 3.08% | 2.17% |
  | 2015 to 2025-03-15 | 612 | 3.18% | 2.03% | 2,050 | 3.43% | 2.13% |
  | 2024-01-11 (the spot ETFs) to 2025-03-15 | 74 | 2.51% | 1.92% | 233 | 2.48% | 1.97% |

  The premise doesn't hold. The standard deviation is 5% larger on release days from 2018, but smaller from 2015, and the mean absolute move is smaller in every span. So a release at 08:30 New York time does not make Bitcoin's hours to noon move more by a measure that a price could miss. The weekend's difference was about 30%.
- **Replay.** `uv run python scripts/backtest.py polymarket-btc-release-day-underdogs` replayed the rule on the 630 days from 2025-03-16 to 2026-12-05. It placed 58 orders, and each one filled at later trades. The fees were 1.34% of the starting capital. It is the fifth trial of the family `polymarket-btc-daily-favourites`, so the family was run again with `--family`. No member's verdict changed.

## The result

The verdict is **rejected**. The bankroll made 20.9% a year, against bills' 4.0% a year, with a Sharpe of +0.50, a Sortino of +1.51 and a drawdown of 33.2%. Three checks failed:

- **Deflated Sharpe ratio:** 0.350, under the level of 0.95, over 5 trials.
- **StepM:** at a family-wise error of 10%, it doesn't reject a zero alpha.
- **Position:** the mean gross exposure is 0.02%, under the least of 1%. As for the other units of the family, the check reads the marks at 00:00 UTC, and each position opens after 00:00 and settles the same day.

The thesis failed on two of its three tests. The first table uses each market's last price before the decision. The second uses the replay's own positions at their fills, after the fee. The rows for the other weekdays run the same rule on Monday to Friday without a release, as a diagnostic that the thesis named. It is not a unit.

| | Bets | Mean price | Won | Edge |
|---|---|---|---|---|
| Release weekdays, last price | 58 | 31.8c | 31.0% | −0.8 points |
| Other weekdays, last price | 308 | 32.8c | 31.8% | −1.0 points |

| | Positions | Won | Return a dollar | Standard deviation | t | Bootstrap 95% |
|---|---|---|---|---|---|---|
| Release weekdays, fills | 58 | 18 | +16.7% | 240% | 0.53 | −37.5% to +85.4% |
| Other weekdays, fills | 308 | 98 | −10.0% | 142% | −1.23 | −25.3% to +6.2% |

- **The underdogs won less often than their price.** On release days they won 31.0% of the time at a mean price of 31.8c. That is the favourite–longshot bias of the sources, not the reverse.
- **The return on the money staked was above 0,** at +16.7% a dollar, but from a few fills at later trades, far below the last price, that then won. The replay doesn't record each fill's time, so I didn't check whether they came after 08:30. Its standard deviation is 240%, its t-statistic 0.53, and its interval includes 0.
- **The release days' edge was no larger than the other weekdays',** in any way that the sample can show: −0.8 points against −1.0.

The premise failed before the series, and the edge at the last price is near 0 on both kinds of day. So the market already prices the release days as it prices the others, and on neither does the underdog pay. The Sharpe of +0.50 comes from the lucky fills, not from the rule's claim. The spec has no `source`, so there is no after-the-source check.

## What it had to do without

- **A longer sample.** The series starts in March 2025: 58 bets on release days. A gap of a few points between two kinds of day needs several hundred bets on each.
- **The quote at the decision.** The replay fills at later trades in which a taker bought the same side. A few release-day fills were far below the last price and then won, and they give the whole of the return.
- **The size of each release's surprise.** The rule treats every release alike. The consensus forecast of each release is not free, so a rule can't tell a release that moved markets from one that didn't.
- **Bitcoin's moves on the markets' own source.** The premise check used Coinbase's BTC-USD. The markets resolve from Binance's BTC/USDT, which moves almost the same.

The `wanted` entries in the spec give the data that would help. No new source was cited, so no literature issue was opened: each source is already in `docs/literature/`.

## Note, 2026-12-17 (draw-1216210735)

`polymarket-btc-weekend-settled-favourites` is a new trial in this family, so this unit was rerun to count it. The record now reads: DSR 0.061 against the level 0.95, over 7 trial(s). The verdict stays rejected.
