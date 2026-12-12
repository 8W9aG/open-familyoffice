# EEM held overnight after a deep daytime selloff

Draw `draw-1212121948`: a revise draw for an hourly strategy in the equities market. It revises `equity-etf-overnight-daytime-selloff`, and it is trial 4 of `family: equity-etf-overnight`. This thesis was written before any test.

## What failed, and what this changes

`equity-etf-overnight-daytime-selloff` (trial 3) held `IWM` and `EEM` at 50% each from the 16:00 close to 10:30, only after a daytime return from 10:30 to 15:30 below minus one hourly standard deviation. It returned +1.0% a year against bills' +1.9% (Sharpe −0.08, DSR 0.037 over 3 trials), and costs took 59% of its pre-cost Sharpe ratio. Its write-up split the signal by ticker:

- `IWM` selloff nights earned +1.3 bps against +3.1 bps on other nights. US small-cap selloffs kept going into the next morning. They did not revert.
- `EEM` selloff nights earned +6.1 bps (t = +1.44) against +1.1 bps on other nights, in the thesis's direction in both halves of the sample.

This revision makes two changes:

1. **It drops `IWM` and holds only `EEM`,** at up to 100% of capital. The reason is a mechanism that only `EEM` has (below), not only the in-sample split. The split is hindsight from trial 3, so this unit counts as a new trial in the family, and the DSR deflates it.
2. **It raises the threshold from −1 to −1.5 hourly standard deviations.** A deeper selloff asks more of the liquidity providers who take the other side, so the rebound per night should be larger (Nagel 2012). Fewer nights also mean fewer round trips, which attacks the cost share that failed trial 3.

## The claim

Holding `EEM` from the 16:00 close to 10:30 New York time only after a daytime return from 10:30 to 15:30 below −1.5 hourly standard deviations, and bills otherwise, earns more than bills after costs and tax.

## The mechanism

- **Stale home markets.** Most of `EEM`'s holdings trade in Asia, which is closed during the US session. During the US day, `EEM`'s price moves on US risk appetite and on ETF order flow, with no trade in its holdings to anchor it. A deep US-session selloff in `EEM` partly prices news that Asian markets will price at their next open, and partly prices US investors' demand to exit at once. The second part should revert when the home markets reopen overnight and arbitrageurs can trade the basket against the fund.
- **Liquidity provision.** Nagel (2012) shows that short-term reversal pays liquidity providers for taking on selling pressure, and pays more when the selling is heavy. Authorised participants and market makers who buy `EEM` into a US-day selloff carry the overnight risk until the basket trades. Investors who sell in the US day pay them for it.
- **Intraday-to-overnight reversal.** Lou, Polk and Skouras (2019) find that intraday returns reverse overnight.

Who loses: US investors who sell `EEM` in the US day and who will not wait for the underlying markets to open.

## The sources

- Lou, D., Polk, C. and Skouras, S. (2019). A tug of war: Overnight versus intraday expected returns. *Journal of Financial Economics* 134(1), 192–213. Reviewed in `docs/literature/overnight-intraday-tug-of-war.md`. Sample end: 2013. Published: 2019. This is the family's primary source and sets the spec's `source` split.
- Nagel, S. (2012). Evaporating liquidity. *The Review of Financial Studies* 25(7), 2005–2039. Sample end: December 2010. Published: 2012.
- The split by ticker in `registry/strategies/equity-etf-overnight-daytime-selloff.md` (trial 3), on data to 2026-12-04. It is hindsight: the choice of `EEM` was made after that test.

## What the dependency graph says

No report `docs/tickers/EEM.md` exists yet. The suggested edges of the build as of 2020-01-01 that name `EEM` are monthly edges from euro-area prices and UK interbank rates, and two daily edges from `EEM` to other series. None bears on an overnight hold of a few hours. This thesis uses no graph edge.

## The exact rule

- Ticker: `EEM` (quoted spread 2 bps).
- Horizon: `hourly`. Benchmark: `cash` (three-month bills, `DTB3`). `family: equity-etf-overnight`.
- Parameters: `close_hour: 15.5`, `day_bars: 5`, `vol_window: 140`, `threshold: -1.5`, `max_weight: 1.0`.
- Decision bar: `clock(America/New_York) >= $close_hour` (the 15:30 bar, which fills at the 16:00 close and exits at 10:30 the next morning, as in trials 1 to 3).
- Entry condition: `ratio(return(price, day_bars), volatility(price, vol_window)) < $threshold`, the five-hour return from the 10:30 close to the 15:30 close over the standard deviation of the last 140 hourly returns (20 sessions).
- Sizing: long, 100% of capital in `EEM` when the condition holds, and bills otherwise.

`day_bars`, `vol_window` and `close_hour` are as in trial 3. The threshold −1.5 and the single ticker are set here, before any test, and are not tuned.

## The result expected, and what refutes it

Expected: the condition holds on roughly 10% to 15% of sessions (about 25 to 40 nights a year), so mean exposure is near 3% to 5%. Mean return on qualifying nights should be above trial 3's +6.1 bps for `EEM`, perhaps +8 to +12 bps, against a round trip of about 4 bps of spread plus commission. I expect a net return a little above bills, and a DSR that still falls short of 0.95 over four trials, because the edge per night is small and the nights are few.

Refuted if any of these holds:

- The mean excess return over bills after costs and tax is at or below zero.
- Nights that qualify earn no higher mean return from 16:00 to 10:30 than other nights.
- Trading costs take more than one third of the pre-cost Sharpe ratio (`trading speed` failure).
