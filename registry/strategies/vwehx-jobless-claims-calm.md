# High-yield bonds while jobless claims are not rising

Draw `draw-1217071539` (strategies, explore, bonds, quarterly).

## Thesis

**Claim.** A high-yield bond fund earns more for each unit of risk when it is held only while weekly initial claims for unemployment insurance are not rising. Out of the fund in the quarters after claims turn up, the rule misses most of the default cycle's losses and keeps most of the coupon.

**Mechanism.** High-yield issuers are the companies with the least room in their balance sheets. When firms start to lay off staff, their revenue is falling, and the weakest of them default first. Initial claims are the earliest weekly count of lay-offs that the US publishes, a few days after the week ends. The high-yield spread widens as the default rate rises, and the default rate peaks some quarters after lay-offs begin. A holder who keeps the fund through that period pays for the spread's widening. Those who lose to the rule are holders who sell late, such as funds that must sell when ratings fall, and holders who keep the fund for its yield through the cycle.

**Sources.** No reviewed source in `docs/literature/` tests this rule on high-yield bonds, so the spec sets no `source` and the backtest has no after-source split. `ief-jobless-claims-trend` used the same series as a weekly signal for Treasuries (claims rising, hold IEF) and was rejected, at a Sharpe ratio of +0.06 against IEF's +0.19. That test is on the other side of the same cycle: this one asks whether the claims trend times credit risk, not duration.

**What the dependency graph says.** The ticker has no research report in `docs/tickers/`. The build as of 2020-01-01 suggests three edges onto VWEHX: CPIAUCSL at a lag of three months with a negative sign, and SPY and IVV at a lag of two days with a positive sign. It suggests no edge from ICSA. This thesis uses none of those edges, and it does not disagree with them: rising inflation and falling stocks are other signs of the same stress.

**Rule.** At the start of each quarter, hold VWEHX (Vanguard High-Yield Corporate Fund), with its distributions reinvested, when the mean of the last 13 weekly values of FRED's ICSA, as known then, is at or below the mean of its last 52 values. Otherwise hold three-month Treasury bills. Parameters: `short: 13` (one quarter of weeks), `long: 52` (one year). The benchmark is VWEHX bought and held. VWEHX's history from 1980 covers the recessions of 1981, 1990, 2001, 2008 and 2020.

**Result expected.** A net Sharpe ratio above VWEHX's own, with a smaller largest loss, because the rule should be out of the fund in late 2000 to 2002 and in 2008.

**What refutes it.** A net Sharpe ratio not above VWEHX's over the same span, or a deflated Sharpe ratio that fails. Claims also rise in short scares that do not end in defaults. If the rule spends many quarters in bills while the fund earns its coupon, it does not hold.
