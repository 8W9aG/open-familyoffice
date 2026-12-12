# EEM held overnight after a deep daytime selloff

Draw `draw-1212121948`: a revise draw for an hourly strategy in the equities market. It revises `equity-etf-overnight-daytime-selloff`, and it is trial 4 of `family: equity-etf-overnight`. This thesis was written before any test.

## In brief

- **Claim:** Holding EEM overnight only after a deep US-day selloff earns a rebound above bills after costs and tax.
- **Rule:** Hold EEM with all capital from 16:00 to 10:30 New York time when its 10:30–15:30 return falls below −1.5 hourly standard deviations, else bills.
- **Result:** Sharpe +0.09 and +2.2% a year, against bills' +1.8% a year, from 2003 to 2026, with a drawdown of 30%; rejected.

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

## The result

The test: `scripts/backtest.py eem-overnight-deep-daytime-selloff`, on Alpha Vantage's hourly `EEM` bars from 2003-05-20 to 2026-12-11 (41,430 hourly periods after the 140-bar warm-up), with idle cash at FRED's three-month bill rate (`DTB3`), a quoted spread of 2 bps, IBKR US-stock commissions, and UK tax. The three earlier members of `family: equity-etf-overnight` were rerun, one per call, so that each record counts four trials. All stayed rejected.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.220 against the level 0.95 over 4 trials. StepM does not reject zero alpha at 10% family-wise error. The excess-return gate fails: the mean excess over exposure-matched buy and hold of `EEM` is −0.000077 a period. The mean excess over bills is positive, +0.000004 a period both before and after 2014.

| Metric | Strategy, net | Bills (the benchmark) |
| --- | --- | --- |
| Total | +67.4% | +52.3% |
| A year | +2.2% | +1.8% |
| Volatility | 7.7% | 0.2% |
| Sharpe ratio | +0.09 | — |
| Sortino ratio | +0.13 | — |
| Max drawdown | −30.2% | 0.0% |

- **It traded less, and costs took less, but still too much.** It held `EEM` on 695 bars (`time in market` 1.7%, above the 1% minimum), fewer than the 3% to 5% expected. Turnover fell to 0.033 a period, against trial 3's 0.061. Costs took 36.8% of starting capital and 36% of the pre-cost Sharpe ratio, just over Carver's limit of a third (`trading speed`).
- **Qualifying nights beat other nights, but not by more than at −1.** A replication outside the harness, on the same bars, measured the return from the 16:00 close to the 10:30 close:

  | Threshold | Qualifying nights | Other nights |
  | --- | --- | --- |
  | −1.5 (this unit) | +7.8 bps (570 nights, t = +1.35) | +0.5 bps (5,327 nights, t = +0.31) |
  | −1 (trial 3's threshold, `EEM` only) | +7.8 bps (1,033 nights, t = +1.81) | −0.2 bps (4,864 nights, t = −0.09) |

  The deeper threshold halved the nights with no larger rebound a night, so the expected +8 to +12 bps did not come. The spread between qualifying and other nights held in both halves at −1.5: +7.1 against +2.1 bps before 2014, and +9.0 against −0.6 bps after 2013. At −1, all of the rebound came before 2014 (+15.2 bps, t = +2.41), and none after (−1.0 bps). The harness's in-market return was +4.7 bps a bar after costs and +5.4 bps before.
- **Drawdown and years.** The max drawdown of −30.2% ran from 2011-06-14 to 2020-05-14. The worst years were 2020 (−18.8%), 2013 (−9.0%) and 2006 (−6.7%). The best were 2026 (+35.1%), 2007 (+21.1%) and 2009 (+18.7%).
- **Factors and competitor.** In FF5 + momentum over 5,899 daily periods, alpha was −0.6% ± 1.5% a year, with market beta +0.085 ± 0.016 and `Mom` +0.028 ± 0.009 (`R²` 0.048). `SPY` bought and held beat the rule by 0.000132 a period.
- **After the source (passed).** Split at Lou, Polk and Skouras's sample end (2013-12-31), the Sharpe ratio was +0.25 before (18,661 periods) and +0.41 after (22,769 periods). The mean excess over bills was +0.000004 a period in each half.
- **The thesis is refuted, narrowly.** Two of the three refutation checks passed: the excess over bills was positive, and qualifying nights earned more than other nights. The third failed: costs took 36% of the pre-cost Sharpe ratio, against the limit of a third. Of the four trials of the family, this one has the highest net Sharpe ratio after trial 2 (+0.20), and the smallest cost share. But the edge a night, about 8 bps before costs, is too small and too uncertain (t = +1.35) to pass the DSR over four trials.

Comparison across `family: equity-etf-overnight` (four trials):

| Unit | Return / yr | Sharpe | Max drawdown | DSR (4 trials) |
| --- | --- | --- | --- | --- |
| `equity-etf-overnight` | −6.5% | −0.45 | −86.0% | 0.000 |
| `equity-etf-overnight-turn-of-month` | +3.1% | +0.20 | −16.2% | 0.303 |
| `equity-etf-overnight-daytime-selloff` | +1.0% | −0.08 | −31.4% | 0.027 |
| `eem-overnight-deep-daytime-selloff` | +2.2% | +0.09 | −30.2% | 0.220 |

## What it had to do without

- **Official 09:30 opening prints.** Alpha Vantage's hourly grid closes its first bar at 10:30 New York time, so the hold still includes the first US trading hour. The mechanism ends when Asian markets close, hours before the US open. A sell at the 09:30 opening auction would keep the overnight part and skip that hour.
- **Auction execution.** The harness charges a static half-spread (2 bps on `EEM`) plus IBKR commissions. A buy in the closing auction and a sell in the opening auction could pay less.
- **`EEM`'s net asset value.** A test that buys only when `EEM` closes at a discount to the value of its basket would measure the stale-price mechanism directly.

## Literature issues

No new issue. Nagel (2012) has #2178 open, and Bogousslavsky (2021) has #2179 open. Lou, Polk and Skouras (2019) is reviewed in `docs/literature/overnight-intraday-tug-of-war.md`.
