# High-yield bonds while jobless claims are not rising

Draw `draw-1217071539` (strategies, explore, bonds, quarterly).

## In brief

- **Claim:** high-yield bonds pay more for each unit of risk when held only while weekly jobless claims are not rising.
- **Rule:** each quarter, hold VWEHX when the 13-week mean of initial claims is at or below the 52-week mean, else bills.
- **Result:** Sharpe +0.29 against VWEHX's +0.36 from 1980 to 2026, with a drawdown of 14% against 31%; candidate.

## Thesis

**Claim.** A high-yield bond fund earns more for each unit of risk when it is held only while weekly initial claims for unemployment insurance are not rising. Out of the fund in the quarters after claims turn up, the rule misses most of the default cycle's losses and keeps most of the coupon.

**Mechanism.** High-yield issuers are the companies with the least room in their balance sheets. When firms start to lay off staff, their revenue is falling, and the weakest of them default first. Initial claims are the earliest weekly count of lay-offs that the US publishes, a few days after the week ends. The high-yield spread widens as the default rate rises, and the default rate peaks some quarters after lay-offs begin. A holder who keeps the fund through that period pays for the spread's widening. Those who lose to the rule are holders who sell late, such as funds that must sell when ratings fall, and holders who keep the fund for its yield through the cycle.

**Sources.** No reviewed source in `docs/literature/` tests this rule on high-yield bonds, so the spec sets no `source` and the backtest has no after-source split. `ief-jobless-claims-trend` used the same series as a weekly signal for Treasuries (claims rising, hold IEF) and was rejected, at a Sharpe ratio of +0.06 against IEF's +0.19. That test is on the other side of the same cycle: this one asks whether the claims trend times credit risk, not duration.

**What the dependency graph says.** The ticker has no research report in `docs/tickers/`. The build as of 2020-01-01 suggests three edges onto VWEHX: CPIAUCSL at a lag of three months with a negative sign, and SPY and IVV at a lag of two days with a positive sign. It suggests no edge from ICSA. This thesis uses none of those edges, and it does not disagree with them: rising inflation and falling stocks are other signs of the same stress.

**Rule.** At the start of each quarter, hold VWEHX (Vanguard High-Yield Corporate Fund), with its distributions reinvested, when the mean of the last 13 weekly values of FRED's ICSA, as known then, is at or below the mean of its last 52 values. Otherwise hold three-month Treasury bills. Parameters: `short: 13` (one quarter of weeks), `long: 52` (one year). The benchmark is VWEHX bought and held. VWEHX's history from 1980 covers the recessions of 1981, 1990, 2001, 2008 and 2020.

**Result expected.** A net Sharpe ratio above VWEHX's own, with a smaller largest loss, because the rule should be out of the fund in late 2000 to 2002 and in 2008.

**What refutes it.** A net Sharpe ratio not above VWEHX's over the same span, or a deflated Sharpe ratio that fails. Claims also rise in short scares that do not end in defaults. If the rule spends many quarters in bills while the fund earns its coupon, it does not hold.

## The result

`scripts/backtest.py vwehx-jobless-claims-calm` ran from 1980-04-02 to 2026-12-15 (11,771 daily bars). The harness labels the unit **candidate**, but the thesis does not hold.

| | Rule, net | VWEHX bought and held |
| --- | --- | --- |
| Return a year | +5.3% | +6.4% |
| Volatility | 3.3% | 5.4% |
| Sharpe ratio | +0.29 | +0.36 |
| Largest loss | -14.4% | -31.4% |

- The deflated Sharpe ratio is 0.976 over one trial, so the rule earns more than bills. That is the coupon of the fund, not the timing.
- The rule holds the fund 64% of the time. In the market, its mean return is below the fund's by 0.0002% a day. Against random timing with the same exposure, it is at the 29th percentile (p = 0.71). The timing adds nothing.
- Its excess over the benchmark after costs and tax is negative, and StepM does not reject a zero alpha. Its mean excess over AGG, the competitor, is also negative.
- The smaller loss comes from fewer days in the fund. The rule was out from October 2000 to April 2002 and from October 2007 to October 2009, as the thesis expected. But it was also out from October 1981 to April 1983, when the fund rallied, and through most of 2009, when high yield recovered fastest. Claims peak near the end of a recession, so the mean of 13 weeks stays above the mean of 52 into the recovery, which is when spreads tighten most.
- The rule held the fund in 24 spells over 46 years, so its turnover is low.

**Did the thesis hold?** No. The net Sharpe ratio (+0.29) is not above VWEHX's (+0.36), which the thesis set as its refutation. The largest loss is smaller, but only because the rule holds less of the fund. The spec has no `source`, so there is no after-source check.

## What the unit had to do without

- **A fund, not the index.** VWEHX's net asset value is smoothed, with 363 runs of five or more equal closes, and the harness flags many large daily moves before 1990. The fund's smoothing raises the benchmark's Sharpe ratio, which makes the bar higher for any rule that leaves it.
- **No vintages of the seasonal factors.** ICSA is read as known then, but seasonal adjustment of weekly claims is revised each spring. A 13-week mean should damp them, but this run did not measure them.

## Datasets that would make it better

The YAML records the ICE BofA US High Yield Index total return under `wanted`. It would test the rule on the index, without the fund's fees and smoothing.

## Literature issues

None opened. The thesis cites no external source, and this run did not search the web.
