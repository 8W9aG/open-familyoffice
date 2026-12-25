# High yield or Treasuries by the credit spread, and bills after the ECB raises its rate

At the start of each quarter, hold bills if the ECB's deposit rate is higher than six months before. Otherwise hold HYG (the iShares high-yield corporate bond ETF) if the Baa credit spread is no wider than a quarter before, and IEF (the iShares 7-10 year Treasury ETF) if it is wider. This unit revises `hyg-euro-rate-easing`, for the draw `draw-1225105414`.

## The claim

A rule that reads the ECB's own rate, and that asks the credit spread why the rate is not rising, earns a higher Sharpe ratio than HYG and IEF bought and held in equal shares. The gain stays after 2020.

## What failed before, and what changes

`hyg-euro-rate-easing` held HYG unless the euro area's three-month interbank rate had risen over six months. It was rejected. Its write-up names three faults, and this rule answers each one:

1. **The data had a hole.** ALFRED has no vintage of `IR3TIB01EZM156N` for 2014 to 2017 (#2764), so the rule read a value from 2013 until 2018. The series also stops at January 2026. This rule reads `ECBDFR`, the ECB's deposit facility rate, which FRED gives for each calendar day from 1999. The interbank rate follows this rate. A daily value also shows a rise of the rate at once, not about six weeks later.
2. **It went back into HYG before the low of the crisis.** The ECB cuts its rate when the economy is in trouble. So a rate that is not rising means one of two things: calm, or a crisis. The old rule treated both as good for high yield. This rule reads the Baa spread to tell them apart.
3. **It earned no more than HYG while it held HYG.** Its higher Sharpe ratio came from the time in bills. This rule has a second asset, IEF, for the quarters when rates do not rise and credit gets worse.

## The mechanism

- **Rates rise: bills.** A central bank that raises its rate makes funding dearer for the holders of risky credit, and it also lowers the price of bonds with a long duration. So neither fund is a good holding, and bills pay the higher rate.
- **Rates do not rise and the spread is not wider: HYG.** Funding is easy and credit is stable, so the holder earns the high-yield coupon with few defaults.
- **Rates do not rise and the spread is wider: IEF.** Investors leave credit for Treasuries, and central banks cut. Treasuries gain from both. Credit spreads tend to move in long runs, because funds sell over months as their investors leave.

The losers are the holders who must stay in high yield through a widening, such as funds with a fixed mandate, and the holders who keep duration while rates rise.

## The sources

- The dependency graph's build as of 2020-01-01 (`all-2020-01-01`) found the edge `fred/IR3TIB01EZM156N -> yahoo-finance/HYG`, at a lag of four months with a negative sign. The family rests on it. The spec gives `published: 2020-01-01`, so the span from 2020 is out of sample for the edge.
- `hyg-euro-rate-easing` and `hyg-uk-rate-easing` are the first trials of the family `hyg-uk-rate-easing`. This is the third.
- The step from the edge to a rule with three states is this thesis's own. No paper is the source.

**Hindsight.** The choice of the second condition is not blind. The write-ups of the first trials show the loss in early 2009. `hyg-baa-wide-easing` had already shown a smaller loss from the same quarterly change of the Baa spread, on data to 2026. The path of the ECB's rate since 2020 is also known. So the span after 2020 is out of sample for the edge, but not for the design of this rule.

## What the dependency graph says

The thesis agrees with the sign of the one edge above: a rise of the euro rate goes with a lower HYG return later. No edge joins `ECBDFR` to a fund, because the series is new here. The spec does not list the edge in `edges`, because the rule no longer reads that edge's source series. The rule uses no edge for the Baa spread or for IEF. No ticker report covers HYG or IEF.

## The exact rule

- Tickers: HYG and IEF, with dividends reinvested. The benchmark is both bought and held in equal shares (the default).
- Rebalance: quarterly, on daily bars. Each series is read as it was public then.
- Raised: `ECBDFR` is above its value 182 daily values before (six months).
- Wider: `BAA10Y` is above its value 63 daily values before (one quarter).
- Hold bills if raised. Else hold IEF with the whole book if wider, and HYG with the whole book if not.
- No parameter was tuned. Six months comes from the family, and one quarter comes from `hyg-baa-wide-easing` and is the time between two decisions.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above the benchmark's from 2007, with a smaller largest loss. The rule should hold bills for most of 2022 to early 2024, and should not hold HYG in late 2008.

A weakness is known before the test. When a spread jumps and closes again inside a quarter, as in March 2020, the rule moves into IEF after the fall and misses the recovery.

Refuted if any of these is true:

- the net Sharpe ratio is not above the benchmark's;
- the largest loss is not smaller than the benchmark's;
- the mean excess over the benchmark after 2020-01-01 is not above zero.
