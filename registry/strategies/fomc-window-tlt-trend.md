# FOMC window on long-term Treasuries, only in a falling-yield trend

Draw `draw-1212142836`: a revise draw for an hourly strategy in the bonds market, on `fomc-window-tlt`. This thesis is committed before any test. It is a new trial in the `fomc-window-tlt` family.

## In brief

- **Claim:** The FOMC windows carry the trend in long yields, so holding TLT around each statement only while yields trend down beats bills.
- **Rule:** Hold TLT from 24 hours before each FOMC statement to 24 hours after it while its close is above its one-year mean, else bills.
- **Result:** Sharpe +0.31 and +2.7% a year, against bills' +1.8% a year, from 2003 to 2026, with a drawdown of 10%; rejected.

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

## The result

The test: `scripts/backtest.py fomc-window-tlt-trend`, on hourly `TLT` bars from `alpha-vantage-intraday` and `macro-calendar` `fomc.statement`, from 2003-08-01 to 2026-12-11 (41,064 periods). The run starts a year after the first bar, when the mean of 1,764 bars first has a value. It is trial 7 in the `fomc-window-tlt` family. Idle cash earns FRED's three-month bill rate (`DTB3`), which is also the benchmark. Fills pay IBKR US stock costs, with `TLT`'s 1 bp spread. The returns are before UK tax.

**Verdict label: rejected.** The look-ahead oracle passed, and so did the position check (mean gross exposure 2.9%). These checks failed:

- Deflated Sharpe ratio: 0.421 against 0.95, over the family's 7 trials.
- StepM: at a 10% family-wise error rate, it does not reject zero alpha.
- Excess after costs and tax: −0.000001 a period over `cash`.

| Metric | Strategy, net | Cash (`DTB3`) |
| --- | --- | --- |
| Total | +85.5% | +52.0% |
| A year | +2.7% | +1.8% |
| Volatility | 3.2% | — |
| Sharpe ratio | +0.31 | — |
| Max drawdown | −10.3% | 0.0% |

Costs summed to 2.5% of capital, 3% of the Sharpe ratio before costs. The excess over the market competitor `AGG` was −0.000003 a period. The 1,203 hours in the market had a null p-value of 0.041 and a PSR of 0.943, just short of the shared pool's levels.

**The window, a meeting at a time.** The return over bills, net of costs and before tax, summed over each window that the rule held:

| Meetings held | Count | Mean (bps) | t-stat | Positive |
| --- | --- | --- | --- | --- |
| All | 94 | +22.4 | +1.28 | 54.3% |
| To 2021 (the source's sample) | 87 | +28.1 | +1.53 | 56.3% |
| From 2022 | 7 | −48.5 | −0.95 | 28.6% |

The filter held 94 of about 197 meetings. Before 2022, the meetings that it held earned more than the unconditional window's (+28 bps against `fomc-post-window-tlt`'s +12 bps for its half of the window). From 2022, it stayed in bills for most meetings, as expected. But the seven meetings that it held, each after a rally had lifted `TLT` above its mean (February, June, July and September 2024, and September, October and December 2025), lost.

**Did the thesis hold? No.** Each refutation test fails. The mean excess over bills after tax is below zero. The Sharpe ratio, +0.31, is under the unconditional window's +0.34, though the drawdown is smaller (−10% against −15%). And the span after 2021 still loses.

**After the source.** The source's sample ends on 2021-12-31. The 8,687 periods after it had a mean excess of −0.0000039 a period over `cash`, and the 32,377 periods before it had +0.0000076. The edge did not hold after the source's date.

**The family.** Rerunning the family at 7 trials changed no verdict. Every member stays rejected: `fomc-window-tlt` (Sharpe +0.34), `fomc-post-window-tlt` (+0.22), `fomc-pre-window-tlt` (+0.18), `fomc-pre-window-tlt-macro` (+0.06), `fomc-tokyo-london-tlt` (+0.36) and `fomc-tokyo-london-zn` (−0.33).

## What it did without

- **Yields, not a fund's price.** The trend is read from `TLT`'s close, which leaves out its coupons. Over a year the coupons are about 2% to 4% of the price, so the filter sees a falling trend a little more often than the yield shows. A filter on the 10-year yield (FRED `DGS10`) would read the trend directly. It is daily, so it is a different rule on hourly bars.
- **The source's text.** The trend condition is an inference from Hillenbrand's model, not a rule in the paper. #1084 asks for a full review.
- **The surprise's sign.** As in `fomc-post-window-tlt`, no registered dataset gives each statement's policy surprise.

## Literature issues opened

None. #1084 already covers Hillenbrand (2025).
