# Do 1,000 more stocks confirm the drift after an earnings miss? (#3733)

On the S&P 100, stocks went on falling after an earnings miss, but too few misses were left to confirm it (#3848, [event-surprise.md](event-surprise.md)). This page repeats that study each year on the 1,000 most traded US stocks, less every company that was ever in the S&P 100. So its evidence is new. The rules were [posted on the issue](https://github.com/8W9aG/open-familyoffice/issues/3733#issuecomment-7972146464) before any return was read.

## Decisions

**No. The drift after a miss doesn't repeat.** After 4,842 misses from 2015 to 2023, these stocks moved +3 bp against their hedge in 3 sessions. The interval is −21 to +27 bp, so it rules out the −49 bp of the S&P 100. No size group differs.

**Good news drifted up until 2023, and the holdout doesn't confirm it.** Six of 27 trials pass, all on good news or on the signed spread. None is significant from 2024.

**Don't trade an earnings surprise, and don't buy data for it.** No effect here holds both in the sample and in the holdout. The pooled model (#3735) still has no confirmed effect to start from.

## Misses, by size

This is the main question: 3 sessions, 2015 to 2023. A rank is the stock's place by traded value in the year before.

| group | misses | mean, bp | 95% interval | cost, bp |
|---|---:|---:|---:|---:|
| miss | 4,842 | +3.2 | −20.8 to +27.3 | 16.6 |
| miss, rank 1 to 333 | 1,161 | +7.2 | −36.1 to +50.5 | 9.3 |
| miss, rank 334 to 667 | 1,802 | −3.0 | −31.2 to +25.1 | 13.8 |
| miss, rank 668 to 1000 | 1,879 | +6.8 | −27.0 to +40.6 | 23.9 |

**Survivorship doesn't explain the difference by itself.** More companies lack a consensus in the early years. If that hid the drift, those years would show less of it, and they don't: the mean is +2 bp in 2015 to 2018, and +4 bp after. Still, a company that missed and later failed isn't in this sample. So the true mean can be lower than +3 bp.

## The six pairs that passed, in the holdout

They passed at a 10% false discovery rate over these 27 trials and the 153 of the two earlier studies. The holdout runs from January 2024 to November 2026, and was read once.

| group | sessions | 2015–2023 mean, bp | adjusted p | holdout events | holdout mean, bp | 95% interval | p | cost, bp |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| beat | 1 | +13.7 | 0.026 | 5,973 | −2.2 | −17.4 to +13.0 | 0.92 | 15.7 |
| beat | 3 | +16.4 | 0.075 | 5,973 | −12.4 | −40.1 to +15.3 | 0.38 | 15.7 |
| better than usual | 1 | +23.0 | 0.028 | 1,514 | +20.4 | −4.0 to +44.8 | 0.10 | 15.8 |
| better than usual | 3 | +28.5 | 0.050 | 1,514 | +15.2 | −22.0 to +52.3 | 0.42 | 15.8 |
| better less worse | 1 | +18.8 | 0.015 | 2,888 | +11.8 | −6.3 to +29.9 | 0.20 | 15.8 |
| better less worse | 3 | +19.7 | 0.075 | 2,888 | +13.3 | −13.8 to +40.5 | 0.33 | 15.8 |

- **`beat` changes sign.** It fails.
- **`better than usual` over 1 session keeps its size**, at +20 bp. That is 5 bp above its assumed cost, and its interval includes zero.
- **The effect was already fading.** `better than usual` over 1 session was +30, +82, 0, +32 and +64 bp in 2015 to 2019. It was −4, +8, +34 and +4 bp in 2020 to 2023.
- **Survivorship favours good news.** A company that is still listed today did better than one that isn't.

A separate plain calculation gives the same means for `miss` over 3 sessions and `better than usual` over 1.

## The method

The events, groups, entry, hedge and tests are those of [event-surprise.md](event-surprise.md). These parts are new:

- **The universe.** Each year takes the 1,000 stocks with the largest traded value in the year before, from 9,929 listed and delisted common stocks. Taking out the S&P 100's companies leaves about 858.
- **The costs are assumed.** These stocks have no registered spread. A round trip pays 5, 10 or 20 bp by size, plus the hedge and commission. No borrowing fee or price impact is charged.
- **The sample** starts in 2015, because Alpha Vantage lists few delistings before then (#1352).

With no event asked for, the same hedged return is −1.2, −2.2 and −3.2 bp for 1, 3 and 5 sessions.

## Who is missing

Alpha Vantage gives a consensus only for companies that are listed today, with few exceptions.

| year | stocks | no consensus | of those, delisted since |
|---|---:|---:|---:|
| 2015 | 858 | 276 | 268 |
| 2016 | 857 | 231 | 225 |
| 2017 | 858 | 222 | 216 |
| 2018 | 858 | 198 | 192 |
| 2019 | 858 | 156 | 151 |
| 2020 | 855 | 139 | 133 |
| 2021 | 857 | 116 | 108 |
| 2022 | 858 | 89 | 81 |
| 2023 | 858 | 74 | 68 |
| 2024 | 860 | 58 | 55 |
| 2025 | 859 | 48 | 44 |
| 2026 | 859 | 32 | 28 |

## Every new trial

The break-even cost is the size of the mean: the round trip that would take all of it.

| type | on | holding | events | days | mean, bp | 95% interval | adjusted p | break-even, bp | cost, bp |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| beat | hedged stock | 1 sessions | 14,356 | 1,641 | +13.7 | +5.6 to +21.7 | 0.026 | 13.7 | 15.8 |
| better less worse | hedged stock | 1 sessions | 7,670 | 1,381 | +18.8 | +8.5 to +29.1 | 0.015 | 18.8 | 15.9 |
| better than usual | hedged stock | 1 sessions | 4,176 | 1,107 | +23.0 | +9.2 to +36.8 | 0.028 | 23.0 | 15.9 |
| meet | hedged stock | 1 sessions | 1,196 | 635 | +18.3 | -2.7 to +39.3 | 0.493 | 18.3 | 16.2 |
| miss | hedged stock | 1 sessions | 4,842 | 1,105 | -2.5 | -18.0 to +13.0 | 0.988 | 2.5 | 16.6 |
| miss, rank 1 to 333 | hedged stock | 1 sessions | 1,161 | 634 | +0.3 | -30.5 to +31.0 | 0.988 | 0.3 | 9.3 |
| miss, rank 334 to 667 | hedged stock | 1 sessions | 1,802 | 745 | -0.7 | -21.0 to +19.5 | 0.988 | 0.7 | 13.8 |
| miss, rank 668 to 1000 | hedged stock | 1 sessions | 1,879 | 725 | -5.8 | -29.9 to +18.2 | 0.988 | 5.8 | 23.9 |
| worse than usual | hedged stock | 1 sessions | 3,494 | 1,038 | -13.8 | -28.9 to +1.3 | 0.452 | 13.8 | 16.0 |
| beat | hedged stock | 3 sessions | 14,356 | 1,641 | +16.4 | +4.8 to +27.9 | 0.075 | 16.4 | 15.8 |
| better less worse | hedged stock | 3 sessions | 7,670 | 1,381 | +19.7 | +5.7 to +33.6 | 0.075 | 19.7 | 15.9 |
| better than usual | hedged stock | 3 sessions | 4,176 | 1,107 | +28.5 | +10.1 to +47.0 | 0.050 | 28.5 | 15.9 |
| meet | hedged stock | 3 sessions | 1,196 | 635 | +26.0 | -5.5 to +57.5 | 0.498 | 26.0 | 16.2 |
| miss | hedged stock | 3 sessions | 4,842 | 1,105 | +3.2 | -20.8 to +27.3 | 0.988 | 3.2 | 16.6 |
| miss, rank 1 to 333 | hedged stock | 3 sessions | 1,161 | 634 | +7.2 | -36.1 to +50.5 | 0.988 | 7.2 | 9.3 |
| miss, rank 334 to 667 | hedged stock | 3 sessions | 1,802 | 745 | -3.0 | -31.2 to +25.1 | 0.988 | 3.0 | 13.8 |
| miss, rank 668 to 1000 | hedged stock | 3 sessions | 1,879 | 725 | +6.8 | -27.0 to +40.6 | 0.988 | 6.8 | 23.9 |
| worse than usual | hedged stock | 3 sessions | 3,494 | 1,038 | -9.0 | -31.7 to +13.7 | 0.863 | 9.0 | 16.0 |
| beat | hedged stock | 5 sessions | 14,356 | 1,641 | +10.6 | -3.6 to +24.8 | 0.573 | 10.6 | 15.8 |
| better less worse | hedged stock | 5 sessions | 7,670 | 1,381 | +11.2 | -4.4 to +26.8 | 0.598 | 11.2 | 15.9 |
| better than usual | hedged stock | 5 sessions | 4,176 | 1,107 | +17.0 | -4.4 to +38.4 | 0.551 | 17.0 | 15.9 |
| meet | hedged stock | 5 sessions | 1,196 | 635 | +34.2 | -1.6 to +70.1 | 0.448 | 34.2 | 16.2 |
| miss | hedged stock | 5 sessions | 4,842 | 1,105 | +8.1 | -18.6 to +34.7 | 0.988 | 8.1 | 16.6 |
| miss, rank 1 to 333 | hedged stock | 5 sessions | 1,161 | 634 | +4.4 | -43.4 to +52.2 | 0.988 | 4.4 | 9.3 |
| miss, rank 334 to 667 | hedged stock | 5 sessions | 1,802 | 745 | +16.4 | -16.8 to +49.7 | 0.988 | 16.4 | 13.8 |
| miss, rank 668 to 1000 | hedged stock | 5 sessions | 1,879 | 725 | +2.3 | -35.0 to +39.6 | 0.988 | 2.3 | 23.9 |
| worse than usual | hedged stock | 5 sessions | 3,494 | 1,038 | -4.2 | -31.5 to +23.0 | 0.988 | 4.2 | 16.0 |

## Limits

- **Survivors only.** 32% of 2015's stocks have no consensus, and 9% of 2023's.
- **The consensus may not be the one from before the report** (#3377).
- **Foreign companies are mostly absent.** They file no 8-K. 196 of the 1,306 stocks with a consensus have no earnings 8-K.
- **Only earnings were tested.** The other event types of #3729 weren't repeated on these stocks.
- **A reused symbol** returns the later company's prices only.

## Reproduce

```bash
uv run python scripts/event_wide_pull.py   # needs ALPHA_VANTAGE_API_KEY and SEC_USER_AGENT, about 4 hours
uv run python scripts/event_wide.py        # writes event-surprise-wide.jsonl
uv run python scripts/event_wide.py --holdout
uv run python scripts/event_wide.py --table
```

The recorded rows are in [event-surprise-wide.jsonl](event-surprise-wide.jsonl). The prices and the consensus are private.
