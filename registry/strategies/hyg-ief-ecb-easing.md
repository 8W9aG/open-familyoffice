# High yield or Treasuries by the credit spread, and bills after the ECB raises its rate

At the start of each quarter, hold bills if the ECB's deposit rate is higher than six months before. Otherwise hold HYG (the iShares high-yield corporate bond ETF) if the Baa credit spread is no wider than a quarter before, and IEF (the iShares 7-10 year Treasury ETF) if it is wider. This unit revises `hyg-euro-rate-easing`, for the draw `draw-1225105414`.

## In brief

- **Claim:** The ECB's own rate and the credit spread together choose the right quarters for high yield, Treasuries and bills.
- **Rule:** Each quarter, hold bills if the ECB's rate rose over six months, else IEF if the Baa spread widened over a quarter, else HYG.
- **Result:** Sharpe +0.29 against buy and hold's +0.35 from 2007 to 2026, with a drawdown of 22% against 17%; rejected.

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

## The test

`uv run python scripts/backtest.py hyg-ief-ecb-easing --family`, on 2026-12-25. It ran on daily bars from 2007-07-03 to 2026-12-24 (4,902 bars). It is the third trial of the family `hyg-uk-rate-easing`. The run also reran the first two trials, so their records now count three. Both stay `rejected`.

**One change after the first run.** The thesis said that the spec would not list the graph's edge in `edges`. That was wrong: a rule that rests on an edge must name it there. I had seen the first run's result when I added it. The rule and its returns are the same in both runs. But the verdict now reads only the 1,755 days after the graph's build of 2020-01-01, which is the stricter test. The deflated Sharpe ratio was 0.884 on the whole span, and is 0.026 on those days. Both runs give `rejected`.

## The result

**Verdict: `rejected`, and the thesis is refuted.** All three of its refutations came true.

| Test fixed in the thesis | Result |
| --- | --- |
| Net Sharpe ratio above the benchmark's | **No**, +0.29 against +0.35 |
| Largest loss smaller than the benchmark's | **No**, 22.1% against 17.3% |
| Mean excess over the benchmark after 2020-01-01 above zero | **No**, −0.007% a day |

The harness's checks agree. On the days after the build, the deflated Sharpe ratio is 0.026 over three trials, against the level of 0.95. StepM does not reject a zero alpha. After costs and tax, the rule's monthly Sharpe ratio over the bills is 0.069 below the benchmark's (one-sided p 0.76). The harness caught its look-ahead oracle.

| 2007 to 2026, net of costs and before UK tax | The rule | HYG and IEF, bought and held |
| --- | --- | --- |
| Return a year | +3.5% | +3.5% |
| Volatility | 7.8% | 6.0% |
| Sharpe ratio | +0.29 | +0.35 |
| Max drawdown | −22.1% | −17.3% |

**What each state earned.** I matched each quarter's returns to the fund that the rule held. The table gives mean returns in basis points a day, with one standard error, from the stored prices before costs.

| State | Share of days | HYG less IEF | HYG less bills | IEF less bills |
| --- | ---: | ---: | ---: | ---: |
| HYG: rate not raised, spread not wider | 50% | +2.0 ± 1.6 | +2.8 ± 1.2 | +0.8 ± 0.8 |
| IEF: rate not raised, spread wider | 33% | +0.4 ± 1.9 | +0.2 ± 1.5 | −0.2 ± 1.1 |
| Bills: rate raised | 17% | −2.2 ± 3.9 | +0.1 ± 3.4 | +2.4 ± 2.0 |

- **The HYG state fits the thesis, but weakly.** HYG earned the most over bills in it. The gap to IEF is only 1.3 standard errors.
- **The IEF state is the part that failed.** IEF did not beat HYG in it, and did not beat bills. After 2020, IEF lost 2.9 ± 1.9 basis points a day against bills there.
- **The bills state shows nothing clear.** Over the whole span, IEF did better than bills in it, not worse.

**Two spells explain most of the loss after 2020.**

- **January to October 2022.** The ECB first raised its rate on 2022-07-27, after bonds had fallen for months. The spread was wider, so the rule held IEF and lost 14.2%. HYG lost 14.1% in the same spell, so no choice between the two funds could help. The rule read `ECBDFR` for a cause that came from inflation and from the US.
- **October 2019 to June 2020.** The rule held HYG through the Covid crash. It then moved into IEF from April to June 2020, when HYG gained 7.4% and the rule lost 3.5%. The thesis named this weakness before the test. The rule's largest loss, 22.1%, is from 2020-02-13 to 2020-03-23.

**The faults of the first trials.**

1. **The data hole is closed.** `ECBDFR` has a value for each day through 2014 to 2018, and it is current.
2. **The return into HYG before the low is fixed.** The rule held bills from October 2008 and IEF from January to March 2009, when HYG lost 8.2% and 8.6%. But it held HYG from July to September 2008 and lost 7.9%, because the spread was below its peak of March 2008.
3. **The second asset did not help.** The harness's exposure null gives a p-value of 0.26, so the choice of quarters is not clearly better than chance.

Before 2020, the rule's Sharpe ratio was already below the benchmark's: +0.78 against +0.86. After it, the ratio is −0.05 against +0.20. The harness computes these four figures without taking off the bill rate, so they do not compare with +0.29 and +0.35. The first two trials did better after 2020 than this one, at +0.59 and +0.47, against HYG's +0.32. They held bills where this rule held IEF.

**What the family shows now.** Three trials have found no rule that passes. A widening of the Baa spread over the last quarter does not say that Treasuries will beat high yield in the next one. I would not try a fourth value or a fourth state on this short sample.

## What it had to do without

- **A longer sample.** HYG starts in 2007, so the test holds two crises and one long rise of rates.
- **A spread of high-yield bonds.** `BAA10Y` covers investment-grade bonds. FRED serves only about three years of the high-yield spread, so `wanted` names the full history.
- **Records of when the ECB's rate was public before March 2021.** ALFRED's first vintage of `ECBDFR` is 2021-03-11. The harness estimates the earlier release dates from the series' usual lag. The ECB announces a change about a week before it takes effect, and the series shows it only from the day that it takes effect.

## Literature issues opened

None. The thesis cites no paper, and this was an unattended run that read no new source.
