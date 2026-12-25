# Crypto at the turn of the month, through BITO

Draw `draw-1204161054`: a revise draw for a daily strategy in the crypto market, on `crypto-turn-of-month`. This unit is a new trial in that unit's family. This thesis was written before any test.

## In brief

- **Claim:** Bitcoin earns more on the month's last trading day and the next month's first three, and BITO's low costs let a rule keep that edge.
- **Rule:** Hold BITO long on the month's last trading day and the next month's first three trading days, else bills.
- **Result:** Sharpe −1.17 against BITO held's −0.04 from 2021 to 2026, with a drawdown of 75% against 78%; rejected.

## The claim

Bitcoin earns more in the four trading days around the turn of each calendar month than on the other days, and the effect is large enough to earn money when it is traded through a cheap vehicle. So hold BITO, the ProShares Bitcoin Strategy ETF, on the last trading day of each month and the first three trading days of the next, and hold bills on all other days. This rule earns more a unit of risk, after costs, than holding BITO all the time.

## What failed before, and what this changes

`crypto-turn-of-month` held BTC-USD and ETH-USD on Coinbase Exchange in the window `[−1, +3]` on calendar days. It was rejected, with a Sharpe ratio of −0.71 against the 1/N book's +0.89. Its write-up gives two causes:

1. **Costs.** On Coinbase Advanced's Intro tier, each fill pays a fee of 0.5% to 0.9%, and the harness adds half of a spread estimated from each bar's range, which is wide for these coins. The `trading speed` check says that costs took 189% of the Sharpe ratio before costs. The rule enters and exits about once a month, so the costs come to more than 1% a month.
2. **Decay.** Before the source's publication (2022-03-18), the window earned +0.69% a day before costs, against +0.18% on other days. After it, the window earned −0.15% a day, against +0.09%.

This unit addresses the first cause. BITO trades on NYSE Arca. Its issuer gives a 30-day median bid/ask spread of 0.10% (read on 2026-12-03), and it pays the run's equity broker fees, not a crypto venue's fees. So a round trip costs about a tenth of what it cost on Coinbase. With these costs, the test measures the turn-of-the-month effect and not the costs.

This unit doesn't address the second cause. BITO started on 2021-10-18, five months before the source's publication, so almost all of its sample is after the source. This makes the test hard: it is mostly a test of whether the effect continued after publication, and the parent's diagnostic says it didn't for the spot coins. That is a fair test of the claim, not a reason to avoid it.

## The mechanism

As in the parent: month-end flows, such as recurring retail purchases scheduled for payday and the monthly rebalances of crypto funds and, since 2024, spot ETFs, come in at the turn of the month. If no sellers time the calendar against them, prices rise in the days after the orders. The scheduled buyers lose to the rule, because they buy on a calendar day and not at a chosen price. BITO holds front-month CME bitcoin futures, which follow spot bitcoin closely over a few days. BITO trades only on weekdays, so the window is counted in weekdays, as in `equity-turn-of-month`. Its first day's return includes the weekend's move in bitcoin when the month turns on a weekend.

## The sources

- Kumar, S. (2022). Turn-of-the-month effect in cryptocurrencies. *Managerial Finance* 48(5): 821–829. <https://doi.org/10.1108/MF-02-2022-0084>. This is the main source, as in the parent. Its abstract gives its sample as "from August 2015 to August 2021", which is a month and not a day, so the spec gives only its publication date, 2022-03-18.
- Vasileiou (2023), Kinateder and Papavassiliou (2021), Lakonishok and Smidt (1988) and McConnell and Xu (2008), as the parent cites them. Literature issues #1644 to #1647, #1313 and #1314 cover them.
- ProShares' BITO page, <https://www.proshares.com/our-etfs/strategic/bito>, for the 30-day median bid/ask spread (0.10%, as of 2026-12-03) and the inception date (2021-10-18).

## The exact rule

- Ticker: `BITO`, daily bars from Yahoo Finance.
- Condition (`when`): `month_end(weekdays) <= 3 or month_start(weekdays) <= 1`. This is the rule of `equity-turn-of-month`. Under the harness's daily timing, it holds the returns of the trading days `t = −1`, `+1`, `+2` and `+3`.
- Sizing: long only, the whole book in BITO in the window. Bills (DTB3) on all other days.
- Parameters: `end_days: 3`, `start_days: 1`, the canonical window, not tuned. One trial, the family's second.
- Benchmark: the default, BITO held long.

## The result expected, and what refutes it

- **Expected:** a mean daily return in the window above the mean on other days, and a Sharpe ratio above BITO held long. The rule is in the market about 4 days in 21 (19% of days).
- **Refuted:** a Sharpe ratio at or below BITO held long after costs, or a mean excess over the benchmark after 2022-03-18 that isn't above 0 (the harness's `after the source` check). The parent's diagnostic makes a refutation the likelier result.

## The test

`uv run python scripts/backtest.py crypto-turn-of-month-bito`, on Yahoo Finance daily bars for `BITO`, from 2021-10-22 to 2026-12-04 (1,285 trading days). Idle cash earns FRED's three-month bill rate (`DTB3`). Fills pay half of a spread estimated from each bar's range. UK tax applies. The benchmark is BITO held long, and BTC-USD held is the competitor. This is the family's second trial, so `uv run python scripts/backtest.py crypto-turn-of-month-bito --family` reran `crypto-turn-of-month` too: its Sharpe ratio went from −0.71 to −0.73 with two trials counted, and its verdict, rejected, didn't change.

## The result

**Rejected.** The record is `backtests/crypto-turn-of-month-bito.json`.

| | Strategy, net | BITO held |
|---|---|---|
| Return a year | −22.2% | −12.1% |
| Sharpe ratio | −1.17 | −0.04 |
| Max drawdown | −74.8% | −77.9% |

- The rule was in the market on 18.4% of days, as planned. Its deflated Sharpe ratio is 0.000 over 2 trials, against the level 0.95. StepM doesn't reject a zero alpha. Its mean excess over the benchmark is −0.098% a day.
- **After the source** (`after the source` check, split at the publication, 2022-03-18). Before it, only 102 days: Sharpe −1.51 against the benchmark's −1.38. After it, 1,183 days: Sharpe −0.95 against +0.17, with a mean excess of −0.122% a day.
- **The costs.** The `trading speed` check says that the return before costs isn't positive, so costs take all of the Sharpe ratio. In the record's series, the strategy's return trails BITO's by about 0.5% on the day it enters and by about 0.5% on the day it exits. So the harness charges about 1% for each round trip on BITO, not the 0.2% that the issuer's quoted spread of 0.10% implies. The range estimate for a volatile fund is mostly its volatility, not its spread (`open_familyoffice/costs/spreads.py`), and BITO has no `spread` in its ticker file.

**A diagnostic of the window, before costs.** This is BITO's mean daily return on each held day of the window, from the record's series, not a further trial. Over 61 windows:

| Day | −1 | +1 | +2 | +3 | others |
|---|---|---|---|---|---|
| Mean | −0.98% | +0.19% | +0.37% | −0.12% | +0.07% |
| t | −2.90 | +0.51 | +1.00 | −0.23 | +0.68 |

Over the whole window, BITO lost about 0.5% a month before costs, against about +0.3% on four other days.

**Did the thesis hold? No.** The lower costs did not help, because the effect was absent before costs. Over BITO's sample, almost all after the source's publication, the month's last trading day was BITO's worst day of the month, and the first two days were above the mean but not significantly. This agrees with the parent's diagnostic for the spot coins after 2022: the turn-of-the-month effect in bitcoin was a feature of the 2015–2021 sample or was traded away after it. A cost of 0.2% for each round trip, in place of about 1%, would not make the window's gross return positive.

## What it did without

- **BITO's quoted spread.** The harness estimates BITO's spread from its daily range, at about 0.5% a side, five times the issuer's 30-day median of 0.10%. The gross result is negative, so a lower cost would not change the verdict. A `spread` for BITO in `registry/tickers/BITO.yaml` would also change `bito-vol-managed`'s record, so it belongs in its own PR.
- **A short sample.** BITO started on 2021-10-18, so the test has 102 days before the source's publication and no crisis window.
- **The futures roll.** BITO holds front-month CME futures. Its monthly roll and its distributions fall near the turn of the month, and these may move its price on the window's days in ways that spot bitcoin does not.
- **The source's own rule.** As in the parent, Kumar's full text is behind a login.

## Datasets wanted

None new. The parent's `crypto-quoted-spreads` covers the spot coins.

## Literature issues opened

None. Every source has an issue already (#1313, #1314, #1644 to #1647).
