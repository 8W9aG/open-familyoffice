# FOMC window on long-term Treasuries, only in a falling-yield trend

Draw `draw-1212142836`: a revise draw for an hourly strategy in the bonds market, on `fomc-window-tlt`. This thesis is committed before any test. It is a new trial in the `fomc-window-tlt` family.

## The claim

Hold `TLT` in the 48 hours around each scheduled FOMC statement, as `fomc-window-tlt` does, but only while `TLT`'s close is above its mean close of about one year (1,764 hourly bars). Hold three-month Treasury bills at all other hours. This earns more than bills, and it does better than the unconditional window.

## What failed in the family

`fomc-window-tlt` and its five revisions are rejected. On the long sample (hourly `TLT` from 2002), the unconditional 48-hour window has a Sharpe ratio of +0.34 against bills, and its deflated Sharpe ratio fails over the family's trials. `fomc-post-window-tlt` found the gain in the source's own sample: about +12 bps a meeting to 2021, and −3 bps a meeting from 2022. The other revisions changed only the hours of the window (before the statement, after it, the Tokyo and London sessions, other macro releases), and none did better. No revision asked when the window works.

## The mechanism

Hillenbrand (2025) finds that the three-day windows around FOMC meetings carry nearly all of the secular decline in long-term US yields from 1980 to 2021. In that model, the market learns the long-run trend of rates from the Fed's communications. So the windows carry the trend, whatever its sign. From 1980 to 2021 the trend was down, and a long position in duration in the windows earned it. From 2022 the trend was up, and the same windows lost. The family's results agree with this: the gain was in the source's sample and not after it.

So the rule holds the window only while the trend in long yields is down, as the price of `TLT` shows it: its close above its mean of about a year. When yields trend up, the rule stays in bills and does not take the window's loss. The investor who loses to it is the one who holds duration through the window against the trend that the Fed is about to confirm.

This is the most direct test of the mechanism with registered data. It does not need the sign of each statement's surprise, which no registered dataset gives (`fomc-post-window-tlt`'s `wanted`).

## The sources

- Hillenbrand, S. (2025). The Fed and the secular decline in interest rates. *The Review of Financial Studies* 38(4), 981–1013. The family's write-ups record its sample end as 2021 and its publication as 2025. Only its published summary was read, not the full text. #1084 asks for a full review. The trend condition is this thesis's own inference from the model, not a rule in the paper.
- `fomc-post-window-tlt`'s write-up, for the split of the window's gain before and after 2021.
- No web search: this run is unattended (#1528).

## What the dependency graph says

No report `docs/tickers/TLT.md` exists. The latest build has `yahoo-finance/TLT` as a member, and the suggested edges of the build as of 2020-01-01 name no edge into `TLT`. The thesis uses no graph edge, and sets no `edges`.

## The exact rule

- Ticker: `TLT`, hourly bars from `alpha-vantage-intraday`, 1 bp spread.
- Dataset: `macro-calendar` / `fomc.statement`, its `scheduled` field, known from 1 January of each year.
- Parameters: `lead_hours: 24`, `trail_hours: 24`, as in `fomc-window-tlt`; `trend_bars: 1764` (252 sessions of 7 hourly bars).
- Condition: `(before(fomc.statement, lead_hours) or after(fomc.statement, trail_hours)) and price > mean(price, trend_bars)`.
- Score `price`, sizing `weights: equal`, `side: long`: 100% `TLT` when the condition holds, else bills.
- Benchmark: `cash` (three-month bills), as in the family's later members.
- Source: Hillenbrand (2025), `sample_end: 2021`, `published: 2025`, so the harness reports the span after the source.

The one-year mean is the usual length of a trend filter, chosen before the test. No other length is tried.

## The result expected, and what refutes it

Expected: a mean excess return over bills above zero, a Sharpe ratio over bills above the unconditional window's +0.34, and a smaller drawdown than its −15%. From 2022 the rule should sit in bills for most meetings and lose less than the unconditional window.

Refuted if the mean excess over bills is at or below zero, if the Sharpe ratio is not above the unconditional window's, or if the span after 2021 still loses. The harness may still reject it on the deflated Sharpe ratio over the family's seven trials, and that is the verdict.
