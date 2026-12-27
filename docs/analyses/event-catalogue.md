# Which events move a price after they are public? (#3729)

This page reports one study of every event type that the store holds for the S&P 100 and for macro releases. It is the first step of the event epic (#3731). The rules were [posted on the issue](https://github.com/8W9aG/open-familyoffice/issues/3729#issuecomment-7881510455) before any return was read.

## Decisions

**No event type clears its costs.** The study made 135 trials on 2009 to 2023. One passed at a 10% false discovery rate. It then failed in the holdout, where its sign flipped. Six trials have a p-value under 0.05, and luck alone gives about seven.

**Don't buy data on 1,000 stocks to repeat this study.** The epic says to stop and decide again when nothing clears on the S&P 100. That decision is the maintainer's, on #3733. Two findings bear on it:

- **The typical effect is smaller than its cost.** Over one session, the median company type moves 4.1 bp, and a hedged round trip costs about 6.5 bp. A smaller stock has a wider spread, so it needs a larger effect.
- **The test is too coarse to rule small effects out.** The median 95% interval is 7.4 bp each way over one session, and 17 bp over five. So an effect of a few basis points can still exist. This study doesn't show that smaller stocks lack one.

**A pooled model (#3735) has no confirmed effect to start from.** The holdout from 2024 was read for one pair only. It is still unread for the rest.

## The one that passed, and then failed

A *sector break down* is a day on which a stock falls more than 3 standard deviations against its hedge. The study then holds the stock for the next session, from the open to the close.

| sample | events | days | mean, bp | 95% interval | p | cost, bp |
|---|---:|---:|---:|---:|---:|---:|
| 2009 to 2023 | 2,440 | 1,441 | −18.2 | −26.8 to −9.6 | under 0.0001 | 6.4 |
| 2024 to November 2026 | 612 | 347 | +14.8 | −5.7 to +35.4 | 0.16 | 7.1 |

The rules expected a reversal. The study found that the fall went on, with an adjusted p-value of 0.005. The stricter Benjamini–Yekutieli value is 0.028. A separate plain calculation gave the same mean, and a median of −14.3 bp. The mean was negative in 12 of the 15 years. In the holdout the stocks rose instead. So the effect isn't stable enough to trade.

## The catalogue

The catalogue has 96,837 events, from 42,515 EDGAR filings of 165 companies and from the stored series. Each row gives the type, the subject, when it happened, when it became public, its size, its source, and whether the time is assumed.

- **Filings** count from EDGAR's acceptance time. EDGAR's index gives it in UTC. The filings' own headers, which use New York time, agree with it.
- **Insider trades** in the SEC's quarterly files have a filing date only. They count from the end of that day.
- **Price and volume shocks** compare a session with the sessions before it only.
- **A company's events** count only while `index-history` had it in the S&P 100.
- **US releases** use their usual time of day, because FRED gives the day only. The catalogue marks them as assumed.

The rows are on the private Volume, in `events/`. A test cuts the prices at a day, and no earlier event changes.

## The method

- **Entry.** Company events enter at the first daily open after the event became public. Macro events enter at the first hourly bar that opens after it.
- **Hedge.** A company's return is taken less SPY's and less its best-fitting sector fund's. The weights come from the 252 sessions before the entry. A macro event's return is taken less the mean of the same clock window on nearby sessions with no such event.
- **Errors.** Two tests run, and the larger p-value counts. The first clusters the events by day. The second is the Boehmer, Musumeci and Poulsen test with the adjustment of Kolari and Pynnönen (`docs/literature/event-study-cross-correlation.md`).
- **Count.** Benjamini and Hochberg's procedure runs over all 135 trials together.
- **Costs.** A hedged round trip pays the stock's registered spread, SPY's, 2 bp for the sector fund and 1 bp of commission. The last two are assumptions. A macro trade pays its instrument's registered spread. USO had none when the study ran, so it pays 2 bp. The registry has since given it a stand-in of 9.13 bp (#4485), which the study does not use.

With no event asked for, the same hedged return over every member day is −0.2, +0.5 and +1.1 bp for 1, 3 and 5 sessions. So the hedge leaves almost no drift of its own.

## Every trial

The break-even cost is the size of the mean: the round trip that would take all of it.

| type | on | holding | events | days | mean, bp | 95% interval | adjusted p | break-even, bp | cost, bp |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| 8-K 1.01 | hedged stock | 1 sessions | 1,364 | 1,124 | -8.0 | -15.8 to -0.1 | 0.726 | 8.0 | 6.8 |
| 8-K 1.02 | hedged stock | 1 sessions | 231 | 226 | -3.1 | -25.0 to +18.7 | 0.988 | 3.1 | 6.4 |
| 8-K 2.01 | hedged stock | 1 sessions | 171 | 163 | +13.5 | -4.8 to +31.7 | 0.879 | 13.5 | 6.5 |
| 8-K 2.02 | hedged stock | 1 sessions | 6,073 | 1,956 | -5.0 | -10.2 to +0.3 | 0.810 | 5.0 | 6.5 |
| 8-K 2.03 | hedged stock | 1 sessions | 749 | 664 | +0.1 | -10.4 to +10.7 | 0.988 | 0.1 | 6.8 |
| 8-K 2.05 | hedged stock | 1 sessions | 116 | 116 | +16.1 | -14.3 to +46.4 | 0.870 | 16.1 | 6.9 |
| 8-K 3.03 | hedged stock | 1 sessions | 191 | 186 | -2.2 | -23.7 to +19.4 | 0.988 | 2.2 | 7.6 |
| 8-K 5.02 | hedged stock | 1 sessions | 3,896 | 2,364 | -4.7 | -8.7 to -0.7 | 0.726 | 4.7 | 6.6 |
| 8-K 5.03 | hedged stock | 1 sessions | 994 | 854 | +2.6 | -4.6 to +9.8 | 0.988 | 2.6 | 6.6 |
| 8-K 5.07 | hedged stock | 1 sessions | 1,354 | 758 | +2.4 | -2.8 to +7.7 | 0.938 | 2.4 | 6.5 |
| 8-K 7.01 | hedged stock | 1 sessions | 4,075 | 2,416 | -3.0 | -8.5 to +2.5 | 0.838 | 3.0 | 6.5 |
| 8-K 8.01 | hedged stock | 1 sessions | 5,616 | 2,805 | -4.9 | -8.5 to -1.2 | 0.548 | 4.9 | 6.6 |
| activist stake, amended | hedged stock | 1 sessions | 209 | 201 | -4.9 | -21.5 to +11.6 | 0.988 | 4.9 | 6.5 |
| gap down | hedged stock | 1 sessions | 3,071 | 1,678 | -7.5 | -13.4 to -1.6 | 0.548 | 7.5 | 6.4 |
| gap up | hedged stock | 1 sessions | 3,063 | 1,662 | -3.2 | -9.1 to +2.6 | 0.988 | 3.2 | 6.6 |
| insider buys | hedged stock | 1 sessions | 1,337 | 1,071 | +1.1 | -6.4 to +8.6 | 0.988 | 1.1 | 6.9 |
| insider sales | hedged stock | 1 sessions | 11,870 | 3,441 | -1.2 | -2.9 to +0.5 | 0.810 | 1.2 | 6.6 |
| sector break down | hedged stock | 1 sessions | 2,440 | 1,441 | -18.2 | -26.8 to -9.6 | 0.005 | 18.2 | 6.4 |
| sector break up | hedged stock | 1 sessions | 2,723 | 1,577 | +0.7 | -6.2 to +7.5 | 0.988 | 0.7 | 6.6 |
| share offering | hedged stock | 1 sessions | 112 | 109 | +3.5 | -23.7 to +30.8 | 0.988 | 3.5 | 6.2 |
| volatility jump | hedged stock | 1 sessions | 2,136 | 871 | -8.8 | -17.8 to +0.1 | 0.810 | 8.8 | 6.5 |
| volume spike | hedged stock | 1 sessions | 3,814 | 1,725 | -5.9 | -11.2 to -0.5 | 0.726 | 5.9 | 6.4 |
| 8-K 1.01 | hedged stock | 3 sessions | 1,363 | 1,123 | -8.8 | -24.3 to +6.7 | 0.831 | 8.8 | 6.8 |
| 8-K 1.02 | hedged stock | 3 sessions | 230 | 225 | -6.6 | -54.0 to +40.9 | 0.988 | 6.6 | 6.4 |
| 8-K 2.01 | hedged stock | 3 sessions | 170 | 162 | +18.4 | -11.6 to +48.4 | 0.810 | 18.4 | 6.5 |
| 8-K 2.02 | hedged stock | 3 sessions | 6,071 | 1,954 | -6.8 | -14.5 to +0.9 | 0.810 | 6.8 | 6.5 |
| 8-K 2.03 | hedged stock | 3 sessions | 749 | 664 | -6.7 | -28.3 to +14.9 | 0.988 | 6.7 | 6.8 |
| 8-K 2.05 | hedged stock | 3 sessions | 116 | 116 | +1.2 | -48.3 to +50.6 | 0.988 | 1.2 | 6.9 |
| 8-K 3.03 | hedged stock | 3 sessions | 190 | 185 | -5.5 | -38.4 to +27.5 | 0.988 | 5.5 | 7.6 |
| 8-K 5.02 | hedged stock | 3 sessions | 3,895 | 2,364 | +0.8 | -7.0 to +8.6 | 0.988 | 0.8 | 6.6 |
| 8-K 5.03 | hedged stock | 3 sessions | 993 | 854 | +3.1 | -12.0 to +18.1 | 0.988 | 3.1 | 6.6 |
| 8-K 5.07 | hedged stock | 3 sessions | 1,353 | 757 | +6.1 | -5.5 to +17.7 | 0.938 | 6.1 | 6.5 |
| 8-K 7.01 | hedged stock | 3 sessions | 4,074 | 2,416 | -5.7 | -13.5 to +2.1 | 0.810 | 5.7 | 6.5 |
| 8-K 8.01 | hedged stock | 3 sessions | 5,613 | 2,803 | -6.9 | -13.2 to -0.6 | 0.726 | 6.9 | 6.6 |
| activist stake, amended | hedged stock | 3 sessions | 209 | 201 | +5.4 | -25.5 to +36.3 | 0.988 | 5.4 | 6.5 |
| gap down | hedged stock | 3 sessions | 3,071 | 1,678 | -10.0 | -21.9 to +2.0 | 0.803 | 10.0 | 6.4 |
| gap up | hedged stock | 3 sessions | 3,062 | 1,662 | -4.8 | -14.5 to +4.8 | 0.988 | 4.8 | 6.6 |
| insider buys | hedged stock | 3 sessions | 1,337 | 1,071 | +9.0 | -4.2 to +22.2 | 0.810 | 9.0 | 6.9 |
| insider sales | hedged stock | 3 sessions | 11,869 | 3,440 | -3.4 | -6.6 to -0.3 | 0.726 | 3.4 | 6.6 |
| sector break down | hedged stock | 3 sessions | 2,440 | 1,441 | -12.5 | -26.3 to +1.3 | 0.726 | 12.5 | 6.4 |
| sector break up | hedged stock | 3 sessions | 2,723 | 1,577 | -3.0 | -15.7 to +9.7 | 0.988 | 3.0 | 6.6 |
| share offering | hedged stock | 3 sessions | 112 | 109 | -8.0 | -45.4 to +29.4 | 0.988 | 8.0 | 6.2 |
| volatility jump | hedged stock | 3 sessions | 2,135 | 871 | -10.1 | -25.7 to +5.6 | 0.810 | 10.1 | 6.5 |
| volume spike | hedged stock | 3 sessions | 3,813 | 1,725 | -8.0 | -16.7 to +0.8 | 0.726 | 8.0 | 6.4 |
| 8-K 1.01 | hedged stock | 5 sessions | 1,362 | 1,123 | -11.7 | -30.4 to +7.0 | 0.810 | 11.7 | 6.8 |
| 8-K 1.02 | hedged stock | 5 sessions | 230 | 225 | +0.9 | -43.5 to +45.2 | 0.988 | 0.9 | 6.4 |
| 8-K 2.01 | hedged stock | 5 sessions | 170 | 162 | +29.0 | -15.3 to +73.4 | 0.810 | 29.0 | 6.5 |
| 8-K 2.02 | hedged stock | 5 sessions | 6,073 | 1,956 | -8.3 | -17.3 to +0.7 | 0.810 | 8.3 | 6.5 |
| 8-K 2.03 | hedged stock | 5 sessions | 749 | 664 | -11.1 | -37.8 to +15.7 | 0.953 | 11.1 | 6.8 |
| 8-K 2.05 | hedged stock | 5 sessions | 116 | 116 | -12.3 | -74.2 to +49.6 | 0.988 | 12.3 | 6.9 |
| 8-K 3.03 | hedged stock | 5 sessions | 190 | 185 | -1.0 | -50.8 to +48.8 | 0.988 | 1.0 | 7.6 |
| 8-K 5.02 | hedged stock | 5 sessions | 3,892 | 2,363 | -2.3 | -13.0 to +8.3 | 0.988 | 2.3 | 6.6 |
| 8-K 5.03 | hedged stock | 5 sessions | 993 | 854 | +16.5 | -5.6 to +38.6 | 0.810 | 16.5 | 6.6 |
| 8-K 5.07 | hedged stock | 5 sessions | 1,353 | 757 | +2.7 | -9.6 to +15.1 | 0.988 | 2.7 | 6.5 |
| 8-K 7.01 | hedged stock | 5 sessions | 4,074 | 2,416 | -3.6 | -13.2 to +6.0 | 0.959 | 3.6 | 6.5 |
| 8-K 8.01 | hedged stock | 5 sessions | 5,610 | 2,802 | -6.1 | -14.0 to +1.7 | 0.810 | 6.1 | 6.6 |
| activist stake, amended | hedged stock | 5 sessions | 208 | 200 | -6.8 | -52.5 to +39.0 | 0.988 | 6.8 | 6.5 |
| gap down | hedged stock | 5 sessions | 3,070 | 1,677 | -12.0 | -26.1 to +2.0 | 0.810 | 12.0 | 6.4 |
| gap up | hedged stock | 5 sessions | 3,062 | 1,662 | -12.9 | -25.9 to +0.1 | 0.810 | 12.9 | 6.6 |
| insider buys | hedged stock | 5 sessions | 1,336 | 1,070 | +7.6 | -12.3 to +27.4 | 0.959 | 7.6 | 6.9 |
| insider sales | hedged stock | 5 sessions | 11,863 | 3,438 | -2.9 | -7.0 to +1.2 | 0.938 | 2.9 | 6.6 |
| sector break down | hedged stock | 5 sessions | 2,438 | 1,440 | -3.5 | -18.8 to +11.9 | 0.988 | 3.5 | 6.4 |
| sector break up | hedged stock | 5 sessions | 2,723 | 1,577 | -1.8 | -16.5 to +12.8 | 0.988 | 1.8 | 6.6 |
| share offering | hedged stock | 5 sessions | 112 | 109 | -8.1 | -51.1 to +34.9 | 0.988 | 8.1 | 6.2 |
| volatility jump | hedged stock | 5 sessions | 2,135 | 871 | -10.2 | -32.4 to +12.1 | 0.938 | 10.2 | 6.5 |
| volume spike | hedged stock | 5 sessions | 3,811 | 1,723 | -6.9 | -16.9 to +3.1 | 0.810 | 6.9 | 6.4 |
| RBA decision | AUDUSD | first hour | 165 | 165 | -0.5 | -3.0 to +1.9 | 0.988 | 0.5 | 2.0 |
| RBA decision | AUDUSD | close | 165 | 165 | -2.7 | -13.5 to +8.2 | 0.988 | 2.7 | 2.0 |
| RBA decision | AUDUSD | 1 day | 165 | 165 | +0.5 | -14.0 to +15.0 | 0.988 | 0.5 | 2.0 |
| ECB decision | EURUSD | first hour | 144 | 144 | -1.7 | -8.4 to +5.1 | 0.988 | 1.7 | 1.0 |
| ECB decision | EURUSD | close | 144 | 144 | -6.2 | -18.5 to +6.0 | 0.938 | 6.2 | 1.0 |
| ECB decision | EURUSD | 1 day | 144 | 144 | -14.6 | -31.9 to +2.7 | 0.803 | 14.6 | 1.0 |
| Bank of England decision | GBPUSD | first hour | 151 | 151 | +1.7 | -1.4 to +4.8 | 0.988 | 1.7 | 1.0 |
| Bank of England decision | GBPUSD | close | 151 | 151 | -2.8 | -10.2 to +4.7 | 0.988 | 2.8 | 1.0 |
| Bank of England decision | GBPUSD | 1 day | 151 | 151 | -13.5 | -27.9 to +1.0 | 0.726 | 13.5 | 1.0 |
| CPI | SPY | first hour | 193 | 193 | -2.5 | -9.0 to +4.1 | 0.988 | 2.5 | 1.0 |
| CPI | SPY | close | 193 | 193 | -0.3 | -12.4 to +11.7 | 0.988 | 0.3 | 1.0 |
| CPI | SPY | 1 day | 193 | 193 | -10.6 | -34.0 to +12.9 | 0.988 | 10.6 | 1.0 |
| Employment Situation | SPY | first hour | 183 | 183 | -1.2 | -8.5 to +6.0 | 0.988 | 1.2 | 1.0 |
| Employment Situation | SPY | close | 183 | 183 | +4.4 | -7.5 to +16.2 | 0.959 | 4.4 | 1.0 |
| Employment Situation | SPY | 1 day | 183 | 183 | -10.5 | -33.5 to +12.4 | 0.988 | 10.5 | 1.0 |
| PPI | SPY | first hour | 191 | 191 | +0.6 | -4.8 to +5.9 | 0.988 | 0.6 | 1.0 |
| PPI | SPY | close | 191 | 191 | -3.6 | -16.2 to +9.1 | 0.988 | 3.6 | 1.0 |
| PPI | SPY | 1 day | 191 | 191 | +7.7 | -12.1 to +27.4 | 0.959 | 7.7 | 1.0 |
| GDP | SPY | first hour | 207 | 207 | -0.9 | -7.1 to +5.3 | 0.988 | 0.9 | 1.0 |
| GDP | SPY | close | 207 | 207 | +8.3 | -4.8 to +21.5 | 0.810 | 8.3 | 1.0 |
| GDP | SPY | 1 day | 207 | 207 | -1.8 | -22.5 to +18.9 | 0.988 | 1.8 | 1.0 |
| retail sales | SPY | first hour | 189 | 189 | -1.2 | -6.9 to +4.4 | 0.988 | 1.2 | 1.0 |
| retail sales | SPY | close | 189 | 189 | +9.6 | -2.6 to +21.7 | 0.810 | 9.6 | 1.0 |
| retail sales | SPY | 1 day | 189 | 189 | +0.2 | -17.8 to +18.3 | 0.988 | 0.2 | 1.0 |
| FOMC statement | SPY | first hour | 119 | 119 | +1.5 | -10.8 to +13.7 | 0.988 | 1.5 | 1.0 |
| FOMC statement | SPY | close | 119 | 119 | -5.6 | -21.6 to +10.4 | 0.988 | 5.6 | 1.0 |
| FOMC statement | SPY | 1 day | 119 | 119 | -40.5 | -70.4 to -10.5 | 0.726 | 40.5 | 1.0 |
| monthly expiry | SPY | first hour | 180 | 180 | +3.5 | -3.3 to +10.3 | 0.879 | 3.5 | 1.0 |
| monthly expiry | SPY | close | 180 | 180 | +2.2 | -11.5 to +16.0 | 0.988 | 2.2 | 1.0 |
| monthly expiry | SPY | 1 day | 180 | 180 | +7.7 | -10.3 to +25.6 | 0.938 | 7.7 | 1.0 |
| VIX expiry | SPY | first hour | 180 | 180 | -2.4 | -7.2 to +2.4 | 0.970 | 2.4 | 1.0 |
| VIX expiry | SPY | close | 180 | 180 | -5.9 | -18.5 to +6.7 | 0.938 | 5.9 | 1.0 |
| VIX expiry | SPY | 1 day | 180 | 180 | -28.8 | -49.6 to -8.0 | 0.679 | 28.8 | 1.0 |
| period end | SPY | first hour | 180 | 180 | +4.4 | -2.9 to +11.7 | 0.810 | 4.4 | 1.0 |
| period end | SPY | close | 180 | 180 | +2.1 | -11.4 to +15.6 | 0.988 | 2.1 | 1.0 |
| period end | SPY | 1 day | 180 | 180 | +2.9 | -17.9 to +23.7 | 0.988 | 2.9 | 1.0 |
| CPI | TLT | first hour | 193 | 193 | +0.5 | -4.5 to +5.5 | 0.988 | 0.5 | 1.0 |
| CPI | TLT | close | 193 | 193 | -1.3 | -13.3 to +10.7 | 0.988 | 1.3 | 1.0 |
| CPI | TLT | 1 day | 193 | 193 | +3.0 | -13.5 to +19.4 | 0.988 | 3.0 | 1.0 |
| Employment Situation | TLT | first hour | 183 | 183 | -2.7 | -9.0 to +3.6 | 0.938 | 2.7 | 1.0 |
| Employment Situation | TLT | close | 183 | 183 | +0.3 | -10.0 to +10.6 | 0.988 | 0.3 | 1.0 |
| Employment Situation | TLT | 1 day | 183 | 183 | -0.3 | -16.2 to +15.5 | 0.988 | 0.3 | 1.0 |
| PPI | TLT | first hour | 191 | 191 | +0.7 | -4.7 to +6.1 | 0.988 | 0.7 | 1.0 |
| PPI | TLT | close | 191 | 191 | +1.1 | -8.6 to +10.8 | 0.988 | 1.1 | 1.0 |
| PPI | TLT | 1 day | 191 | 191 | +5.3 | -11.6 to +22.2 | 0.988 | 5.3 | 1.0 |
| GDP | TLT | first hour | 207 | 207 | -1.8 | -6.4 to +2.8 | 0.959 | 1.8 | 1.0 |
| GDP | TLT | close | 207 | 207 | +5.3 | -4.2 to +14.8 | 0.955 | 5.3 | 1.0 |
| GDP | TLT | 1 day | 207 | 207 | +14.2 | -1.0 to +29.4 | 0.810 | 14.2 | 1.0 |
| retail sales | TLT | first hour | 189 | 189 | +1.6 | -2.9 to +6.1 | 0.988 | 1.6 | 1.0 |
| retail sales | TLT | close | 189 | 189 | -2.4 | -13.8 to +9.0 | 0.988 | 2.4 | 1.0 |
| retail sales | TLT | 1 day | 189 | 189 | -3.8 | -24.0 to +16.4 | 0.988 | 3.8 | 1.0 |
| FOMC statement | TLT | first hour | 119 | 119 | +5.0 | -5.1 to +15.1 | 0.879 | 5.0 | 1.0 |
| FOMC statement | TLT | close | 119 | 119 | +7.6 | -2.8 to +18.0 | 0.810 | 7.6 | 1.0 |
| FOMC statement | TLT | 1 day | 119 | 119 | +12.5 | -11.6 to +36.6 | 0.879 | 12.5 | 1.0 |
| 10-year auction | TLT | first hour | 182 | 182 | +4.2 | +0.1 to +8.3 | 0.726 | 4.2 | 1.0 |
| 10-year auction | TLT | close | 182 | 182 | +4.5 | -2.4 to +11.3 | 0.810 | 4.5 | 1.0 |
| 10-year auction | TLT | 1 day | 182 | 182 | +1.7 | -14.9 to +18.2 | 0.988 | 1.7 | 1.0 |
| 30-year auction | TLT | first hour | 178 | 178 | -3.7 | -8.2 to +0.9 | 0.831 | 3.7 | 1.0 |
| 30-year auction | TLT | close | 178 | 178 | -2.4 | -9.0 to +4.2 | 0.988 | 2.4 | 1.0 |
| 30-year auction | TLT | 1 day | 178 | 178 | +5.4 | -11.6 to +22.4 | 0.988 | 5.4 | 1.0 |
| Bank of Canada decision | USDCAD | first hour | 120 | 120 | +1.6 | -2.7 to +5.9 | 0.959 | 1.6 | 2.0 |
| Bank of Canada decision | USDCAD | close | 120 | 120 | -1.2 | -7.8 to +5.4 | 0.988 | 1.2 | 2.0 |
| Bank of Canada decision | USDCAD | 1 day | 120 | 120 | -4.7 | -16.4 to +6.9 | 0.988 | 4.7 | 2.0 |
| Bank of Japan decision | USDJPY | first hour | 158 | 158 | -1.4 | -5.7 to +2.9 | 0.988 | 1.4 | 1.0 |
| Bank of Japan decision | USDJPY | close | 158 | 158 | -8.5 | -19.1 to +2.1 | 0.810 | 8.5 | 1.0 |
| Bank of Japan decision | USDJPY | 1 day | 158 | 158 | -10.6 | -25.9 to +4.7 | 0.810 | 10.6 | 1.0 |
| WPSR | USO | first hour | 646 | 646 | -3.5 | -8.8 to +1.7 | 0.812 | 3.5 | 2.0 |
| WPSR | USO | close | 646 | 646 | -8.4 | -18.1 to +1.3 | 0.803 | 8.4 | 2.0 |
| WPSR | USO | 1 day | 646 | 646 | -4.7 | -25.1 to +15.7 | 0.988 | 4.7 | 2.0 |

## Too few events to test

A company type needed 100 events on 50 days, and a macro type 60 events. These had fewer from 2009 to 2023:

- **8-K items 1 to 3:** 1.03 (1), 1.04 (8), 2.04 (27), 2.06 (88), 3.01 (18) and 3.02 (68).
- **8-K items 4 and 5:** 4.01 (9), 4.02 (5), 5.01 (6), 5.04 (56), 5.05 (15) and 5.08 (4). Item 1.05 began in December 2023, and has none.
- **Other filings:** activist stakes (13) and late filings (3).
- **Macro:** 20-year auctions (45), MSCI reviews (57), S&P rebalances (30), early closes (30) and Russell reconstitutions (15).

Weekly SPX expiries, the natural gas report and the crypto events are in the catalogue. They have no instrument in this study.

## Limits

- **The surprise is missing.** An earnings release or a CPI figure can be good or bad. This study pools both, so it can only find a drift that they share. [event-surprise.md](event-surprise.md) splits the earnings releases by surprise (#3848).
- **The hedge takes off part of the event.** A large company is a large part of its own sector fund. That pulls its effect toward zero.
- **Some entries are late.** Daily bars make a company event wait for the next open. A move in the minutes after the news isn't in the table.
- **A few delisted members have no prices here.** Dell before 2013 is one. So a little survivorship bias remains.
- **Share offerings are broad.** The type includes some merger and dividend-plan prospectuses, because their covers also offer common stock.
- **Many types overlap.** One bad day can be a gap, a volume spike and a break from the sector at once. The trials aren't independent.

## Reproduce

```bash
uv run python scripts/event_filings_pull.py   # needs SEC_USER_AGENT, about 30 minutes
uv run python scripts/event_catalogue.py
uv run python scripts/event_study.py          # writes event-catalogue.jsonl
uv run python scripts/event_study.py --holdout
uv run python scripts/event_study.py --table
```

The recorded rows are in [event-catalogue.jsonl](event-catalogue.jsonl), the types with too few events included.
