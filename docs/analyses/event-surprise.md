# Does an earnings surprise move a price after it is public? (#3848)

The first event study (#3729, [event-catalogue.md](event-catalogue.md)) pooled good and bad news under one type, and found no effect that clears its costs. This page splits its earnings releases by their surprise. It is the second step of the event epic (#3731). The rules were [posted on the issue](https://github.com/8W9aG/open-familyoffice/issues/3848#issuecomment-7970447059) before any return was read.

## Decisions

**Bad earnings news drifts from 2009 to 2023, but the holdout doesn't confirm it.** After a miss, an S&P 100 stock lost another 49 bp against its hedge in 3 sessions. A round trip costs about 7 bp. From 2024 the loss was 44 bp, but only 158 misses give an interval from −119 to +32 bp. So the size held, and the evidence is too thin to call it real.

**Good news doesn't drift.** Neither a beat nor a surprise that is better than usual passes at any holding period.

**Don't trade it yet.** Three questions are open:

- **Whether the consensus is the one from before the report.** The dataset doesn't show that it is (#3377). A later revision could put the outcome into the surprise.
- **More misses.** The S&P 100 gives about 60 a year. [event-surprise-wide.md](event-surprise-wide.md) then tested 1,000 stocks a year outside it (#3733), and **the drift didn't repeat there**.
- **The cost of borrowing.** A miss is a short trade, and this study charges no borrowing fee.

**A miss alone can't reach the epic's Sharpe ratio of 3.** Its t-statistic of about 4.4 over 15 years is a ratio of about 1.1 a year before costs.

**Macro surprises can't be tested yet.** See below.

## The seven pairs that passed, in the holdout

The study made 18 new trials. Seven pass at a 10% false discovery rate over these and the first study's 135 together. The holdout runs from January 2024 to November 2026. It was read once, for these seven only.

| group | sessions | 2009–2023 mean, bp | adjusted p | holdout events | holdout mean, bp | 95% interval | p | cost, bp |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| miss | 1 | −25.4 | 0.077 | 158 | −22.4 | −74.6 to +29.7 | 0.40 | 7.4 |
| miss | 3 | −49.2 | 0.001 | 158 | −43.6 | −119.0 to +31.7 | 0.25 | 7.4 |
| miss | 5 | −61.0 | 0.001 | 157 | −52.8 | −140.5 to +34.8 | 0.23 | 7.4 |
| worse than usual | 3 | −30.3 | 0.077 | 174 | −4.3 | −69.5 to +61.0 | 0.90 | 7.1 |
| worse than usual | 5 | −41.7 | 0.029 | 172 | −19.2 | −91.8 to +53.4 | 0.60 | 7.1 |
| better less worse | 3 | +19.8 | 0.077 | 425 | +5.1 | −32.8 to +43.0 | 0.79 | 7.4 |
| better less worse | 5 | +25.1 | 0.051 | 422 | +5.3 | −35.0 to +45.6 | 0.80 | 7.4 |

- **All seven keep their sign.** They overlap, so that is far less than seven confirmations.
- **`miss` keeps its size.** `better less worse` keeps about a quarter of its size.
- **None is significant.** With so few events, a true effect of 49 bp would usually fail this test too. So the holdout neither confirms nor rejects `miss`.

Only `miss` at 3 and 5 sessions also passes the stricter Benjamini–Yekutieli test, at 0.005. A separate plain calculation of `miss` at 3 sessions gives the same mean, and a median of −44 bp. The mean was negative in 14 of the 15 years.

## The groups

- **`beat`, `meet` and `miss`** are a reported EPS above, at or below the analysts' consensus.
- **`better than usual` and `worse than usual`** compare the surprise with the company's last 8. It must be more than 1 standard deviation from their mean. Most reports are beats, so a plain beat is little news.
- **`better less worse`** joins those two, with each return multiplied by the sign of its news.

The surprise is `alpha-vantage-earnings`. Each 8-K Item 2.02 takes the quarter whose reacting close is nearest, within 5 days. The event counts as public at the later of the two times. So a report that the dataset dates too early can't cause an early entry.

The entry, the hedge, the tests, the costs and the sample are the first study's. Run on every release unsplit, this code gives the first study's recorded rows again.

## The surprise does measure news

This is the hedged return of the session that reacts to the report, from the close before it. It can't be traded, because it starts before the entry. It isn't a trial.

| group | events | mean, bp |
|---|---:|---:|
| beat | 4,075 | +52.8 |
| meet | 421 | −64.7 |
| miss | 903 | −182.1 |
| better than usual | 1,123 | +144.7 |
| worse than usual | 868 | −169.4 |
| better less worse | 1,991 | +155.5 |

Meeting the consensus loses 65 bp. So the market expects a beat.

## Every new trial

The break-even cost is the size of the mean: the round trip that would take all of it.

| type | on | holding | events | days | mean, bp | 95% interval | adjusted p | break-even, bp | cost, bp |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| beat | hedged stock | 1 sessions | 4,075 | 1,484 | -0.8 | -7.1 to +5.6 | 0.988 | 0.8 | 6.5 |
| better less worse | hedged stock | 1 sessions | 1,991 | 1,038 | +11.1 | +1.5 to +20.6 | 0.292 | 11.1 | 6.5 |
| better than usual | hedged stock | 1 sessions | 1,123 | 711 | +8.2 | -4.0 to +20.4 | 0.684 | 8.2 | 6.5 |
| meet | hedged stock | 1 sessions | 421 | 341 | +4.9 | -13.5 to +23.4 | 0.988 | 4.9 | 6.0 |
| miss | hedged stock | 1 sessions | 903 | 648 | -25.4 | -41.9 to -8.9 | 0.077 | 25.4 | 6.7 |
| worse than usual | hedged stock | 1 sessions | 868 | 620 | -14.8 | -30.5 to +1.0 | 0.573 | 14.8 | 6.5 |
| beat | hedged stock | 3 sessions | 4,075 | 1,484 | +4.0 | -5.5 to +13.5 | 0.844 | 4.0 | 6.5 |
| better less worse | hedged stock | 3 sessions | 1,991 | 1,038 | +19.8 | +6.3 to +33.2 | 0.077 | 19.8 | 6.5 |
| better than usual | hedged stock | 3 sessions | 1,123 | 711 | +11.6 | -6.6 to +29.8 | 0.684 | 11.6 | 6.5 |
| meet | hedged stock | 3 sessions | 421 | 341 | -20.2 | -44.7 to +4.2 | 0.573 | 20.2 | 6.0 |
| miss | hedged stock | 3 sessions | 903 | 648 | -49.2 | -71.1 to -27.3 | 0.001 | 49.2 | 6.7 |
| worse than usual | hedged stock | 3 sessions | 868 | 620 | -30.3 | -51.0 to -9.7 | 0.077 | 30.3 | 6.5 |
| beat | hedged stock | 5 sessions | 4,075 | 1,484 | +5.4 | -5.6 to +16.5 | 0.784 | 5.4 | 6.5 |
| better less worse | hedged stock | 5 sessions | 1,991 | 1,038 | +25.1 | +9.5 to +40.8 | 0.051 | 25.1 | 6.5 |
| better than usual | hedged stock | 5 sessions | 1,123 | 711 | +12.3 | -8.0 to +32.7 | 0.684 | 12.3 | 6.5 |
| meet | hedged stock | 5 sessions | 421 | 341 | -22.3 | -48.9 to +4.2 | 0.573 | 22.3 | 6.0 |
| miss | hedged stock | 5 sessions | 903 | 648 | -61.0 | -87.8 to -34.3 | 0.001 | 61.0 | 6.7 |
| worse than usual | hedged stock | 5 sessions | 868 | 620 | -41.7 | -65.9 to -17.5 | 0.029 | 41.7 | 6.5 |

## Macro surprises: too few to test

`release-forecasts` (#1405) starts in 2023. The rules need 60 events.

| release | 2009–2023 | all, to December 2026 |
|---|---:|---:|
| CPI | 12 | 48 |
| payrolls | 9 | 43 |
| Fed decision | 8 | 30 |
| GDP | 4 | 15 |

The Fed's surprise was other than zero once in 30, so it can't split that release at all. CPI reaches 60 in all at the end of 2027.

## Limits

- **The consensus may not be the one from before the report** (#3377).
- **More survivorship bias than in the first study.** 12 departed members and AES have no surprises. They leave out 288 of the 6,356 releases before 2024.
- **The holdout isn't fully clean.** Earlier strategies have seen those years, `pead-sp100-sue` included.
- **The trials overlap.** The three holding periods share sessions, and a miss is often worse than usual too.

## Reproduce

It needs the first study's catalogue (`events/catalogue.jsonl` on the private Volume, or `scripts/event_catalogue.py`), and the two surprise datasets in the staging folder.

```bash
uv run python scripts/event_surprise.py            # writes event-surprise.jsonl
uv run python scripts/event_surprise.py --holdout
uv run python scripts/event_surprise.py --table
```

The recorded rows are in [event-surprise.jsonl](event-surprise.jsonl).
