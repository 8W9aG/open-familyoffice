# Buy-writing on the S&P 500 through the week of an FOMC statement when VIX is above its 20-day mean

Draw `draw-1225172533`: a revise draw for `buy-write-pre-fomc-high-vix` (daily, options). It is the eleventh trial in the `pre-fomc-drift` family, and `buy-write-pre-fomc-high-vix` stays published unchanged. I commit this thesis before any test.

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
