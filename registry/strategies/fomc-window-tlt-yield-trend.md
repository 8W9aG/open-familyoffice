# FOMC window on long-term Treasuries, on the side of the 10-year yield's trend

Draw `draw-1224210422`: a revise draw for an hourly strategy in the bonds market, on `fomc-window-tlt-trend`. This thesis is committed before any test. It is a new trial in the `fomc-window-tlt` family.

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
