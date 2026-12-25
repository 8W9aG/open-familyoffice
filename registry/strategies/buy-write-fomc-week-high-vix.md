# Buy-writing on the S&P 500 through the week of an FOMC statement when VIX is above its 20-day mean

Draw `draw-1225172533`: a revise draw for `buy-write-pre-fomc-high-vix` (daily, options). It is the eleventh trial in the `pre-fomc-drift` family, and `buy-write-pre-fomc-high-vix` stays published unchanged. I commit this thesis before any test.

## In brief

- **Claim:** A call sold on the S&P 500 into an FOMC statement when VIX is high earns more than its costs if held for the week.
- **Rule:** Hold `CBOE-BXM` from the eve of a scheduled statement to the third trading day after it when `fred.VIXCLS` exceeds its 20-day mean, else bills.
- **Result:** Return of +1.9% a year against bills' +1.8% from 2002 to 2026, with a drawdown of 10.8%; rejected.

## The claim

Hold `CBOE-BXM` from the close on the eve of a scheduled FOMC statement to the close three trading days after the statement, only when the VIX known on the eve is above its 20-trading-day mean. (`CBOE-BXM` holds the S&P 500 and sells a one-month at-the-money call each month.) Hold three-month Treasury bills at all other times. This earns more than bills after costs and UK tax. The sold call also earns more than one round trip costs, which it did not do in one day.

## What failed in the unit that it revises

`buy-write-pre-fomc-high-vix` passed as a `paper trade`. [Its paper](../../papers/buy-write-pre-fomc-high-vix/README.md) then showed what the pass rests on:

- **The option earns about its own cost.** Of 32.5 bps an event, the index's move gives 25 to 28. The rest, 4 to 8 bps, is the option's part. An entry and an exit cost 4.56 bps. So `SPY` on the same days does as well, with one order.
- **The filter is not needed for the verdict.** The rule passes without it too.

`otm-buy-write-pre-fomc-high-vix` changed the strike. The option's part was then +4 to +6 bps before a cost of 3.3, and the unit was rejected. So a new strike did not repair the first fault.

This revision changes one thing: the exit. The cost is paid once an event, however long the rule holds. The sold call earns its premium over days, not on one day. So three more days give the option's part more time to exceed the cost.

## The mechanism

- **The sold call earns with time.** Option buyers pay more than the volatility that follows (Carr and Wu, 2009). When the VIX is above its mean before a statement, that gap is probably wider. The statement removes one source of uncertainty at once, but implied volatility goes back to its normal level over days. The seller earns both the time value and that fall.
- **The FOMC week.** Cieslak, Morse and Vissing-Jorgensen (2019) report that stocks earned a high excess return in week 0 of the FOMC cycle, trading days −1 to 3 around the scheduled meeting. The exit comes from that window. It ends on day 3.

The loser is the investor who buys protection before the statement and keeps it for the week, or who sells stocks before it and buys them back late.

The case against has four parts:

- The parent's return came on the statement day. Days 1 to 3 can add only noise, and then the Sharpe ratio falls.
- `fomc-cycle-even-weeks` found that the FOMC cycle in `SPY` trailed `SPY` held after the source's sample.
- A move in stocks after the statement hurts the seller of the call in both directions: a rise is capped, and a fall is not covered.
- The eleventh trial raises the bar of the deflated Sharpe ratio.

## The sources

- Hu, G. X., Pan, J., Wang, J., and Zhu, H. (2022). Premium for heightened uncertainty: Explaining pre-announcement market returns. *Journal of Financial Economics* 145(3), 909–936. Working paper: NBER Working Paper 25817, May 2019. Issue #2633 tracks its review. The filter rests on it. The spec sets `published: 2019` and no sample end, as the parent does.
- Cieslak, A., Morse, A. and Vissing-Jorgensen, A. (2019). Stock returns over the FOMC cycle. *Journal of Finance* 74(5), 2201–2248. Issue #1298 tracks its review. I know only the summary in `fomc-cycle-even-weeks`, which says that its sample ends in 2016. The exit rests on it. It came out in the same year as the working paper above, so one split serves both.
- Carr, P. and Wu, L. (2009). Variance Risk Premiums. Its review is `docs/literature/variance-risk-premiums.md`. Its options run for 30 days, so it does not test a hold of four days.
- Israelov, R. and Nielsen, L. (2015). Covered Calls Uncovered. Its review is `docs/literature/covered-calls-uncovered.md`. It splits a covered call into stocks and short volatility, and I use that split below.

**Hindsight.** I read the write-ups of the parent, of `otm-buy-write-pre-fomc-high-vix` and of `fomc-cycle-even-weeks`, and the paper. So I know the return on the statement days, on both sides of the filter. It is not new evidence. The new evidence is days 1 to 3. I have computed nothing on them, and no unit or paper that I read gives them for a buy-write.

## What the dependency graph says

`CBOE-BXM` has no report in `docs/tickers/`, and `registry/graphs/suggested-edges.json` holds no edge. This thesis uses no edge.

## The exact rule

- **Ticker:** `CBOE-BXM`. **Benchmark:** cash (three-month Treasury bills, `fred.DTB3`).
- **Datasets:** `macro-calendar` (`fomc.statement`, `field: statement`) and `fred` (`VIXCLS`).
- **Entry:** at the close on the eve of a scheduled statement, when the last known `VIXCLS` is above its mean over `vix_window` (20) closes. This is the parent's entry.
- **Exit:** at the close of the third trading day after the statement day. The rule then has held four trading days: 0, 1, 2 and 3. The VIX is read once, at the entry. A later change in it does not end the hold.
- **Otherwise:** three-month Treasury bills.
- **Parameters:** `vix_window: 20` from the parent, and a hold of 4 trading days from the source's week 0. I tune neither, and I will try no other value.

## The result expected, and what refutes it

I expect the same 83 events as the parent from March 2002, about 330 days held (5% of all days), and a mean net excess of +30 to +45 bps an event. Four days have about twice the volatility of one. So I expect a Sharpe ratio of +0.3 to +0.5, at or below the parent's, and `rejected` is more likely than a pass.

An *event* is one entry and its four days. The *option's part* is the event's gross excess less `SPY`'s excess times a beta. The beta is the slope of `CBOE-BXM` on `SPY` on the days outside every statement's days 0 to 3. The thesis is refuted if any of these is true:

- The mean gross excess over days 1 to 3 of the held events is at or below 0.
- The option's part over the four days is at or below the cost of a round trip, 4.56 bps.
- The mean gross excess over days 1 to 3 is at or below that of the same days after low-VIX statements.
- The mean net excess of the held events after 2019 is at or below 0.

I will also report the option's part on days 1 to 3 alone, the parent's return on the same events, and the mean without the five best events. None of these refutes the claim alone.

## The test

`uv run python scripts/backtest.py buy-write-fomc-week-high-vix` ran on 2026-12-26. It tested `CBOE-BXM` on daily bars from 2002-03-28 to 2026-12-24 (6,224 periods), with costs, the monthly roll cost and UK tax. It is the eleventh trial of the family.

**I checked the days held before I read any return.** The first draft of the spec held the wrong days: it skipped day 1, held day 4 and followed unscheduled statements. I corrected it from the list of held days only. The spec now holds days 0 to 3 of the parent's 83 events, and no low-VIX event. It also holds four days in September 2003, because the calendar gives that meeting two days (#2170). So the record has 336 days held (5.4%). The tables below leave that meeting out.

## The result

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.126 over the family's 11 trials, under the level of 0.95. StepM does not reject a zero alpha. After costs and UK tax, the monthly Sharpe ratio over bills beats the benchmark by 0.010 (one-sided p = 0.43 over 298 months).

| 2002 to 2026 | The rule, net | Bills |
| --- | --- | --- |
| Total | +59.8% | +55.0% |
| Return a year | +1.9% | +1.8% |
| Volatility | 4.1% | 0.2% |
| Sharpe ratio | +0.06 | |
| Max drawdown | −10.8% | 0.0% |

These figures are net of costs and before UK tax. Only the verdict's excess over bills is after UK tax.

- **Costs** took 5.8% of starting capital over the whole span.
- **Timing:** against `CBOE-BXM` held at random times with the same exposure, the rule ranks at the 43rd percentile (p = 0.57). So the days it chose were no better than others.
- **Factors:** the alpha after the Fama–French five factors and momentum is −0.17% a year (standard error 0.76%).
- **After the source (published 2019):** the mean excess is −0.0035% a period after 2019-12-31, against +0.0025% before.

### The four refutation tests

I computed the tables below from the record's daily returns, `cboe-indices/BXM` and `SPY` with dividends. Each mean is the excess over bills in bps an event, with its standard error. A net figure includes the cost of the exit, which the record books on the next day. The beta of `CBOE-BXM` on `SPY` outside the event days is 0.67.

| Test | Mean (SE) | Against | Refuted? |
| --- | --- | --- | --- |
| Days 1 to 3 of the held events, gross (83) | −20.8 (19.8) | 0 | **Yes** |
| The option's part, days 0 to 3, gross (83) | −1.0 (7.6) | the round trip's 4.56 | **Yes** |
| Days 1 to 3 of the held events, gross (83) | −20.8 (19.8) | after low-VIX statements (113): +4.9 (8.2) | **Yes** |
| Held events after 2019, net (25) | −24.5 (40.3) | 0 | **Yes** |

**The thesis did not hold.** All four refutations happened. Each error is large, so the tests do not show that days 1 to 3 lose money. They show no sign of the gain that the thesis needs.

### Where the return went

| Day | `CBOE-BXM`, high VIX (83) | Option's part, high VIX | `CBOE-BXM`, low VIX (113) |
| --- | --- | --- | --- |
| 0, the statement day | +32.5 (10.9) | +7.3 (4.0) | +5.9 (4.4) |
| 1 | −12.9 (14.1) | −8.5 (4.5) | −6.8 (5.2) |
| 2 | −1.3 (11.8) | −0.1 (4.7) | −2.7 (5.0) |
| 3 | −6.6 (11.4) | +0.4 (4.2) | +14.4 (6.3) |

- **The parent's exit was the better one.** On the same 83 events, the parent earned +27.9 bps net (standard error 10.9). This rule earned +6.5 (standard error 22.6), so three more days doubled the error and took most of the mean.
- **More time did not help the sold call.** Its part of +7.3 bps on the statement day was gone one day later. With the beta of the held days (0.77), its part over the four days is −2.8 bps (standard error 7.3).
- **The typical event is small, and the losses are large.** The median net event is +9.0 bps, and 49 of 83 are positive. The worst are 2018-12-19 (−696 bps), 2018-01-31 (−496) and 2022-05-04 (−422). The best are 2011-08-09 (+550) and 2008-09-16 (+528). Without the five best events, the mean is −23.0 (standard error 19.7).

| Span | Held events | Mean net (SE) | Option's part, gross (SE) |
| --- | --- | --- | --- |
| March 2002 to March 2011 | 35 | +45.3 (24.9) | +13.7 (11.5) |
| April 2011 to 2015 | 16 | +32.1 (62.0) | +2.9 (21.2) |
| 2016 to 2019 | 7 | −135.1 (121.3) | −46.2 (22.2) |
| 2020 to 2026 | 25 | −24.5 (40.3) | −11.3 (11.5) |

**What this says about the family.** The gain on high-VIX statement days is a gain of one day, mostly from stocks. Neither a higher strike nor a longer hold has found an option premium in it that is larger than its cost. A further change of the strike, the exit or the filter would read the same 83 events again.

**The rest of the family.** I reran the other 10 trials at the times of their records, so their returns are the same and only the count of trials changed. This trial's Sharpe ratio is far below the best ones. So the trials' Sharpe ratios now spread more, the bar of the deflated Sharpe ratio rises, and two verdicts change:

- **The parent, `buy-write-pre-fomc-high-vix`, goes from `paper trade` to `rejected`** (DSR 0.978 to 0.924).
- **`pre-fomc-drift-overlay` goes from `candidate` to `rejected`** (DSR 0.957 to 0.905).

`pre-fomc-drift-hourly` stays `candidate` (0.999 to 0.997). The other seven stay `rejected`. Each changed unit's write-up and paper has a dated note.

## What it had to do without

- **The option's own delta and quotes.** The option's part comes from one beta for all days. The call's true delta moves with the index, and it can be near 0 or 1 on a day of the FOMC week. Intraday option quotes are under `wanted`.
- **1994 to March 2002.** `CBOE-BXM`'s daily file starts on 2002-03-22.
- **A current VIX.** The rule reads the VIX of two trading days before the eve, as the parent does.

## Literature

This draw opens no new literature issue. `docs/literature/variance-risk-premiums.md` and `docs/literature/covered-calls-uncovered.md` cover two of the sources. Issue #2633 tracks Hu, Pan, Wang and Zhu (2022), and issue #1298 tracks Cieslak, Morse and Vissing-Jorgensen (2019).
