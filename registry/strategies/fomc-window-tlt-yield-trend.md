# FOMC window on long-term Treasuries, on the side of the 10-year yield's trend

Draw `draw-1224210422`: a revise draw for an hourly strategy in the bonds market, on `fomc-window-tlt-trend`. This thesis is committed before any test. It is a new trial in the `fomc-window-tlt` family.

## In brief

- **Claim:** The FOMC windows carry the trend in long yields whatever its sign, so trading TLT on the trend's side in them beats bills.
- **Rule:** In the 48 hours around each FOMC statement, hold TLT long while the 10-year yield is below its one-year mean and short while above, else bills.
- **Result:** Sharpe -0.01 and +1.7% a year, against bills' +1.8% a year, from 2002 to 2026, with a drawdown of 13%; rejected.

## The claim

The 48 hours around each scheduled FOMC statement carry the trend in long yields, whatever its sign. So hold `TLT` long in the window while the 10-year Treasury yield is below its one-year mean, and short while it is above. Hold three-month Treasury bills at all other hours. This earns more than bills, and both sides earn it.

## What failed in the parent

`fomc-window-tlt-trend` held the window only while `TLT`'s close was above its one-year mean. It was rejected, with a Sharpe ratio of +0.31. Its write-up shows two faults that this revision addresses:

- **It tested half of its mechanism.** The parent says that the windows carry the trend "whatever its sign". But it only ever held `TLT` long. It sat in bills in 103 of about 197 meetings, and it did not test the claim that yields rise in the windows of a rising trend.
- **It read the trend from the fund's price.** That price leaves out the coupons, and a long bond fund's price also moves with its own duration. The parent names the yield (`DGS10`) as the direct measure.

## The mechanism

Hillenbrand (2025) finds that the three-day windows around FOMC meetings carry nearly all of the decline in long US yields from 1980 to 2021. In that model, investors learn the long-run level of rates from the Fed. If they learn slowly, then the news at one meeting tends to have the same sign as the news at the last few. The trend in the yield over the past year shows that sign.

The loser is the investor who holds a stale view of the long-run rate through the statement: long duration while the Fed is still raising that view, or short duration while the Fed is still lowering it.

The claim can fail in a simple way. If investors learn at once, then each meeting's news is a surprise with no trend in it. The sign then tells nothing, and the short side pays the fund's coupons for no gain.

## The sources

- Hillenbrand, S. (2025). The Fed and the secular decline in interest rates. *The Review of Financial Studies* 38(4), 981–1013. The family's write-ups record its sample end as 2021 and its publication as 2025. This unattended run read no web page, so it rests on the summary in this repo. #1084 asks for a full review. The two-sided rule is this thesis's inference, not a rule in the paper.
- Moskowitz, Ooi and Pedersen (2012), in [its review](../../docs/literature/time-series-momentum.md): the past year's return predicts the next month's in bond futures too. It supports a one-year window for the trend.

## What was seen before the test

This thesis isn't blind to the sample. The family's write-ups show that the long window lost a little after 2021, while yields rose. So a short side in those years is partly chosen with hindsight, and a gain from 2022 is weak evidence. The short side before 2022, when yields rose for a time inside a falling trend, is the cleaner test. No earlier unit reports it.

## What the dependency graph says

The latest build has no usable edge into `TLT` (section 4 of [its report](../../docs/tickers/TLT.md)). The thesis uses no edge, and sets no `edges`.

## The exact rule

- **Ticker:** `TLT`, hourly bars from `alpha-vantage-intraday`, with a spread of 1 basis point.
- **Window:** from 24 hours before each scheduled `macro-calendar` / `fomc.statement` to 24 hours after it, as in the parent.
- **Score:** the mean of the last 252 daily values of FRED's `DGS10`, less its newest value. Each value is read only once it is public.
- **Position:** the whole book, long when the score is above 0 and short when it is below 0. Bills outside the window.
- **Benchmark:** `cash`.
- **Family:** `fomc-window-tlt`.
- **Source:** `sample_end: 2021`, `published: 2025`.

The window's hours and the one-year length are the parent's. No other value is tried.

## The result expected, and what refutes it

**Expected:** a mean excess over bills above zero from the long side and from the short side, with about eight round trips a year.

**Refuted if** any of these holds:

- The mean excess over bills is at or below zero.
- The Sharpe ratio is not above the unconditional window's +0.34.
- The short side's mean return over bills, a meeting at a time, is at or below zero. Then the windows don't carry a rising trend, and the mechanism fails.
- The harness rejects the unit.

## The test

`uv run python scripts/backtest.py fomc-window-tlt-yield-trend --family`, on hourly bars from 2002-07-30 to 2026-12-23 (42,884 periods). It is the ninth trial of the family `fomc-window-tlt`. No other form of the rule was run.

The returns are net of costs and before UK tax. The tax rules here don't cover short positions, so the verdict's excess is before tax too.

## The result

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.043 over 9 trials, against the level of 0.95. StepM does not reject a zero alpha, and the excess over bills is not above zero.

| | The rule, net | Bills |
| --- | --- | --- |
| Total return | +50.6% | +54.1% |
| Return a year | +1.7% | +1.8% |
| Volatility | 4.1% | 0.2% |
| Sharpe ratio over bills | −0.00 | |
| Largest drawdown | 13.3% | 0.0% |

- **Time in the market:** 6.4%, 2,732 bars.
- **The exposure test:** random exposure of the same size did better on 54% of draws (null p 0.539).
- **Costs** came to 10.2% of capital over 24 years, which is 16% of the Sharpe ratio before costs. So costs did not cause the failure.
- **Factors:** the alpha on the five factors and momentum is +0.2% a year, with a standard error of 0.9%.

**The meetings.** This table sums the excess over bills, net of costs, over each window in the record. The split by side is the one that the thesis named.

| Windows | Count | Mean (bps) | t-statistic | Positive |
| --- | --- | --- | --- | --- |
| All | 195 | +1.6 | +0.14 | 53.3% |
| Long, yield below its mean | 91 | +25.3 | +1.34 | 57.1% |
| Short, yield above its mean | 104 | −19.1 | −1.51 | 50.0% |
| Long, to 2021 | 85 | +30.0 | +1.52 | 58.8% |
| Short, to 2021 | 70 | −9.1 | −0.72 | 52.9% |
| Long, from 2022 | 6 | −42.2 | −0.70 | 33.3% |
| Short, from 2022 | 34 | −39.7 | −1.39 | 44.1% |

The yield crossed its mean inside a few of the windows, so the side changed there. Each such window is in the row of the side that it held for most of its bars.

## Did the thesis hold?

No. All four refutation tests fail:

- The mean excess over bills is at or below zero over the record.
- The Sharpe ratio is far below the unconditional window's +0.34, or its +0.31 in this rerun.
- The short side lost 19 basis points a meeting.
- The harness rejects the unit.

**The short side is the finding.** It lost before 2022 and after it. From 2022, when the yield was mostly above its mean, `TLT` rose on average in the windows that the rule sold. So the windows did not carry a rising trend, which is what the mechanism needs. That is weak evidence, because no row's t-statistic reaches 2.

The long side did about as well as the parent's, with +25 basis points a meeting. Reading the trend from the yield in place of the price changed little. The long side's gain is also all from the years to 2021, the source's own sample, when yields mostly fell.

**After the source.** The mean excess over bills was +0.0000048 a period to 2021-12-31 and −0.0000190 after it. So the `after the source` check fails.

**The family.** The other eight members were run again to count nine trials. Each stays rejected. Their deflated Sharpe ratios run from 0.018 to 0.446. After nine trials, no choice of hours, side or trend filter has made this window pay. A further revision needs new data, such as the surprise in each statement, and not another gate.

## What it had to do without

- **The policy surprise.** The rule guesses the sign of each meeting's news from the past year. The move in short-rate futures around the statement would measure it. It is recorded under `wanted`.
- **`TLT`'s own borrow fee.** The short side pays the harness's default of 0.20% a year, and not a quoted rate. The fund is held for two days a meeting, so the fee is small.
- **Exact statement times.** `macro-calendar` gives 14:15 ET for every statement to 2012. The window is 48 hours wide, so this matters little.
- **The paper's text.** This run read no web page.

## Literature

No new issue was opened. #1084 already asks for the review of Hillenbrand (2025), and Moskowitz, Ooi and Pedersen (2012) has its review here.

## The rerun of 2027-01-02

On 2027-01-02 the harness ran the rule again after a correction to short positions (#5170). A short now pays the whole of each payout. Before, it paid only what is left after the tax withheld from a holder, which is 85% of a US dividend. The verdict is still **rejected**. The return a year went from +1.69% to +1.66%, and the daily Sharpe ratio over bills went from -0.002 to -0.011. The data also changed between the two runs, so the correction is not the only cause. The figures above, other than those in the summary, are from earlier runs.
