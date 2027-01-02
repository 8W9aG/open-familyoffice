# Is yes too dear in Kalshi's Rotten Tomatoes markets? (#4996)

[Kalshi View](https://kalshiview.com/markets/accuracy/) (CC BY 4.0) published a sample of settled markets on 29 December 2026. In it, the yes side of a film's Rotten Tomatoes score looked far too dear a week before the close. This page tests that on every settled market, with the films that the sample lacks as the main test.

**Result: the main test does not pass.** On those films, a taker who sold yes at 50c to 90c, 7 days before the score, made +4.2 points a contract after the fee. The 95% interval is −1.8 to +10.2, and p is 0.086. One cell of the wider grid is worth a strategy: 60c to 70c, 14 days before.

## Method

- **Markets.** `scripts/kalshi_rotten_tomatoes_pull.py` ran on 2027-01-02. It read every settled market of `KXRT`, which starts on 30 December 2025, and of the one-film series that Kalshi used before, such as `KXRTWICKED`. That is 3,275 markets. The study reads the 3,229 that ask if a score is above a threshold. No market is left out for its volume.
- **Clock.** Time counts back from the score time in each market's rules, which was public at the listing. 12 markets give no date, so they use the recorded close. In `KXRT`, one settled market closed more than a minute before the rest of its event, so the close does not leak the result.
- **Price.** The last trade before the snapshot, at most a day old.
- **Gap.** The payout less that price, in points. A negative gap means that yes cost too much.
- **Profit.** A taker sells yes at the price of the next trade in which a taker really sold yes, within a day. The profit is that price less the payout, less Kalshi's taker fee on 100 contracts.
- **Errors.** Each interval is a 95% bootstrap over films, because the markets of one film share one score.
- **Grid.** 10 ranges by 5 times. A max-t bootstrap corrects for the cells that have at least 10 films, with 5 of each result.

The rules were [posted on the issue](https://github.com/8W9aG/open-familyoffice/issues/4996#issuecomment-8305206134) before any gap was computed.

`scripts/kalshi_rotten_tomatoes_study.py` writes `kalshi-rotten-tomatoes.jsonl`, and the tables come from that file.

## The main test: 50c to 90c, 7 days before

| Films | Markets | Films | Gap | Profit after the fee | p | Each film equal | Contracts |
|---|---:|---:|---:|---:|---:|---:|---:|
| Not in the CSV (the main test) | 407 | 178 | −8.2 [−14.4, −2.2] | +4.2 [−1.8, +10.2] | 0.086 | +3.6 [−2.3, +9.6] | 369 |
| All | 561 | 230 | −11.2 [−16.8, −5.7] | +7.8 [+2.2, +13.6] | 0.003 | +6.7 [+1.2, +12.1] | 452 |
| `KXRT` | 272 | 97 | −14.0 [−22.8, −5.4] | +10.8 [+2.3, +19.5] | 0.007 | +8.2 [+0.1, +16.6] | 533 |
| In the CSV | 154 | 52 | −19.2 [−31.8, −7.1] | +17.3 [+5.3, +29.3] | 0.002 | +17.0 [+5.4, +28.5] | 747 |
| One-film series | 289 | 133 | −8.6 [−15.9, −1.6] | +4.9 [−2.0, +12.3] | 0.090 | +5.6 [−1.7, +12.9] | 401 |

*Contracts* is the median number that takers sold at the fill's price or better in the next day.

The gap is real in the new films too, at −8.2 points. But it is under half of the −19.2 in the films of the CSV. The fee and the worse price of a real sale take about half of it.

## The gap by range and time, all films

| Yes price | 14 days | 7 days | 3 days | 2 days | 1 day |
|---|---:|---:|---:|---:|---:|
| 0c to 10c | −0.7 [−4.6, +5.0] | −2.3 [−3.7, −0.5] | −1.4 [−1.8, −0.9] | −1.2 [−1.6, −0.8] | −1.3 [−1.7, −0.9] |
| 10c to 20c | −8.1 [−12.0, −3.7] | −5.0 [−9.0, −0.5] | −0.2 [−7.1, +7.3] | −6.1 [−12.0, +1.1] | −6.0 [−13.1, +3.0] |
| 20c to 30c | −10.9 [−17.4, −3.6] | −5.9 [−12.5, +1.2] | −9.0 [−16.7, −0.5] | −5.5 [−16.7, +8.2] | −6.7 [−20.6, +8.6] |
| 30c to 40c | −8.9 [−17.6, +0.3] | −8.4 [−16.8, +0.5] | −2.0 [−13.8, +10.4] | −6.1 [−20.9, +10.5] | +24.9 [+1.8, +47.8] |
| 40c to 50c | −10.1 [−20.3, +0.4] | −5.2 [−14.9, +4.6] | −10.2 [−22.9, +3.1] | +2.3 [−14.6, +18.9] | −5.3 [−23.7, +16.2] |
| 50c to 60c | −9.0 [−19.0, +1.2] | −16.2 [−25.2, −7.0] | −2.4 [−15.5, +10.9] | +1.1 [−15.8, +17.7] | −25.2 [−46.7, −2.9] |
| 60c to 70c | −24.2 [−33.6, −14.6] | −16.3 [−25.4, −7.2] | −0.4 [−12.7, +11.0] | +15.3 [+3.4, +26.5] | −12.4 [−29.0, +4.3] |
| 70c to 80c | −16.9 [−27.0, −6.9] | −12.6 [−22.0, −3.6] | +7.6 [−2.0, +16.3] | +2.8 [−9.8, +13.9] | +7.9 [−5.7, +20.8] |
| 80c to 90c | −3.9 [−11.6, +3.1] | −2.9 [−9.1, +3.0] | +5.2 [−0.5, +10.4] | +5.9 [−1.3, +11.8] | +2.3 [−6.7, +10.2] |
| 90c to 100c | −5.4 [−11.2, −0.5] | −1.1 [−4.3, +1.4] | +2.2 [+1.8, +2.5] | +1.5 [+0.9, +2.0] | +1.7 [+1.4, +1.9] |

## The profit of selling yes after the fee, all films

| Yes price | 14 days | 7 days | 3 days | 2 days | 1 day |
|---|---:|---:|---:|---:|---:|
| 0c to 10c | −1.8 [−10.4, +4.1] | +1.4 [−0.8, +3.1] | +0.7 [−0.9, +2.0] | +0.3 [−1.7, +2.0] | +1.2 [−0.7, +2.7] |
| 10c to 20c | +5.6 [+1.1, +9.5] | +2.7 [−1.9, +6.7] | −2.2 [−10.3, +4.7] | +2.2 [−4.9, +8.1] | +1.8 [−7.2, +9.2] |
| 20c to 30c | +7.5 [−0.7, +14.5] | +3.1 [−3.5, +9.1] | +3.8 [−4.7, +11.4] | +2.8 [−9.2, +13.3] | −2.9 [−16.8, +9.4] |
| 30c to 40c | +6.8 [−2.7, +15.6] | +4.6 [−3.9, +12.8] | −3.0 [−14.7, +8.4] | +0.8 [−15.4, +15.2] | −28.9 [−51.6, −5.3] |
| 40c to 50c | +7.0 [−4.2, +17.4] | +0.2 [−9.5, +9.7] | +4.8 [−8.7, +17.4] | −5.3 [−21.9, +10.9] | −3.9 [−23.2, +14.4] |
| 50c to 60c | +7.2 [−3.6, +17.4] | +12.0 [+2.9, +20.8] | −1.8 [−15.6, +11.6] | −3.9 [−19.5, +11.7] | +13.2 [−10.3, +34.8] |
| 60c to 70c | **+21.7 [+10.6, +32.1]** | +13.6 [+4.5, +23.0] | −6.1 [−16.7, +5.4] | −23.7 [−35.2, −10.6] | +4.1 [−13.4, +21.2] |
| 70c to 80c | **+17.2 [+6.2, +28.2]** | +8.8 [+0.0, +17.9] | −10.4 [−20.0, +0.2] | −8.3 [−19.8, +4.6] | −7.2 [−19.6, +6.9] |
| 80c to 90c | +1.5 [−6.1, +9.7] | −0.7 [−6.7, +5.6] | −8.7 [−14.3, −2.6] | −12.5 [−17.6, −6.4] | −8.6 [−16.8, +0.5] |
| 90c to 100c | +5.3 [−1.6, +13.7] | −0.2 [−3.5, +3.7] | −3.4 [−3.9, −2.8] | −2.5 [−3.3, −1.5] | −2.6 [−3.1, −2.1] |

Bold cells survive the correction: 60c to 70c (p = 0.004) and 70c to 80c (p = 0.049), both 14 days before. In the last three days, selling yes above 70c mostly loses.

## The two cells that survive, by sample

| Films | 60c to 70c | Fills | 70c to 80c | Fills |
|---|---:|---:|---:|---:|
| Not in the CSV | +16.7 [+2.6, +30.7] | 56 | +8.5 [−5.6, +22.6] | 54 |
| All | +21.7 [+10.6, +32.1] | 91 | +17.2 [+6.2, +28.2] | 90 |
| `KXRT` | +25.1 [+10.0, +38.7] | 50 | +32.3 [+17.4, +46.0] | 51 |
| In the CSV | +29.6 [+12.6, +44.7] | 35 | +30.2 [+12.2, +46.3] | 36 |
| One-film series | +17.5 [+1.4, +33.3] | 41 | −2.6 [−17.2, +12.7] | 39 |

- **60c to 70c holds in each sample.** It is positive in the new films, in the old series and in `KXRT`.
- **70c to 80c does not.** It loses in the one-film series, so its result comes from `KXRT` alone.

These rows choose the cells with all films and then split the same films. They check that no one sample makes the result. They are not a new test.

## Decision

**Draw one strategy: sell yes at 60c to 70c, 14 days before the score.** The plan said that a surviving cell leads to a strategy. Only films scored after 29 December 2026 are out of sample, so its evidence starts with the films of 2027.

Expect it to be small. The median cell fill had 142 contracts sold in a day, which is about USD 50 of no at these prices. So the strategy can show that the bias exists, but it can't hold much money.

## Limits

- The main test failed at the level that the plan set. The grid's result is a second look at the same markets.
- 19 of the 110 markets in the 60c to 70c cell had no sale of yes in the next day, so they have no fill.
- A trade shows that a price was paid, not how much more the book would take. Kalshi has no historical order book.
- The intervals treat films as independent. Films of one weekend can share critics and traders.
- The cost of the money held until the score is not charged.
