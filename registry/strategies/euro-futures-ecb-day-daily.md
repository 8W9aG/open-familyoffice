# Euro futures on scheduled ECB decision days

Draw `draw-1227104911`: an explore draw for a daily strategy in the futures market. We commit this thesis before any test.

## The claim

CME Euro FX futures (`6E`) earn a monetary-policy announcement premium on the days of scheduled European Central Bank (ECB) Governing Council policy decisions. The rule holds `6E` long from the close on the eve of each scheduled ECB decision to the close on decision day. It holds three-month US Treasury bills (`DTB3`) on all other days and aims to beat bills after costs and UK tax.

## The mechanism

Ai and Bansal (2018) study investors whose preferences are not expected utility. Those investors demand a risk premium to hold an asset across the resolution of scheduled macroeconomic uncertainty. Mueller, Tahbaz-Salehi and Vedolin (2017) extend this mechanism to foreign exchange. Financially constrained intermediaries bear higher monetary-policy uncertainty before a scheduled central bank announcement and earn compensation when that uncertainty resolves.

For `6E` (the EUR/USD futures contract), the ECB Governing Council sets the euro short-term policy rate directly. Each scheduled decision arrives at 13:45 Frankfurt time (14:15 from July 2022), followed by the press conference within 45 minutes, well before CME's daily settlement. An investor who holds `6E` long from the eve's close through decision day bears the euro's policy-resolution risk. Those who lose to the rule are hedgers and risk-averse market participants who reduce euro exposure ahead of the decision and re-enter after the announcement.

An important counter-hypothesis comes from Brusa, Savor and Wilson (2020). They find that global equity markets earn a large announcement-day premium around Federal Open Market Committee (FOMC) meetings. They find no significant premium around ECB, Bank of England, or Bank of Japan meetings ("one central bank to rule them all"). Testing `6E` directly on scheduled ECB days checks whether that null result for global equities also holds in the ECB's own currency future.

Trading only on scheduled ECB decision days keeps turnover near 8 to 12 round trips a year. The ECB met monthly through 2014 and eight times a year from 2015. Because turnover stays low, futures commissions and spread costs remain small relative to daily strategies.

## The sources

- Brusa, F., Savor, P. and Wilson, M. (2020). One central bank to rule them all. *Review of Finance* 24(2), 263–304. Published online on `2019-07-30`, as recorded in `gold-fomc-statement-gld.md`. Its abstract states no sample end, so the spec sets `published: 2019-07-30` and no `sample_end`. Open literature issue `#1378` covers its review.
- Ai, H. and Bansal, R. (2018). Risk preferences and the macroeconomic announcement premium. *Econometrica* 86(4), 1383–1421. Open literature issue `#1282` covers its review.
- Mueller, P., Tahbaz-Salehi, A. and Vedolin, A. (2017). Exchange rates and monetary policy uncertainty. *Journal of Finance* 72(3), 1213–1252. Open literature issue `#1234` covers its review.
- Related registry units: `eurusd-post-ecb-drift` tested the five-day post-ECB reaction drift on hourly spot `EURUSD` and earned a `rejected` verdict. `fomc-eurusd-dollar-short` and `fomc-week-dollar-short` tested FOMC windows on spot `EURUSD` and G10 pairs. No unit in the registry tests scheduled ECB decision days on `6E` or uses `macro-calendar`'s `ecb.ahead` series. So this is a new family.

## What the dependency graph says

No ticker research report in `docs/tickers/` covers `6E`. The latest dependency graph (`registry/graphs/all.json`) lists zero edges targeting `yahoo-finance/6E=F`, and `draw-1227104911` suggests no graph edges. This rule reads only the scheduled ECB calendar (`macro-calendar` `ecb.ahead`), so it uses no graph edge and neither agrees nor disagrees with one.

## The exact rule

- **Ticker:** `6E` (CME Euro FX futures, Yahoo Finance `6E=F`, continuous front month back-adjusted by ratio at each quarterly roll).
- **Dataset:** `macro-calendar`, symbol `ecb.ahead`, field `days`. It gives weekdays to the next scheduled ECB Governing Council decision known at 00:00 Frankfurt time each weekday. It equals `1` on the eve and `0` on decision day, with no look-ahead.
- **Horizon:** `daily`.
- **Benchmark:** `cash` (three-month US Treasury bills, `DTB3`).
- **Parameter:** `lead: 1` (fixed from the calendar definition of the eve of a decision, not tuned).
- **Signal (`score`):** `price`.
- **Condition (`when`):** `series(macro-calendar.ecb.ahead, days) >= $lead and series(macro-calendar.ecb.ahead, days) <= $lead`.
- **Sizing:** `weights: equal`, `side: long` (100% long `6E` from the eve's close to the decision day's close, and 100% in three-month Treasury bills on all other days).

## The result expected, and what refutes it

**Expected:** A positive mean gross `6E` return on scheduled ECB decision days and low trading costs well inside Carver's one-third limit. Net excess return over `DTB3` after IBKR futures costs and UK tax should be positive. The rule should pass the deflated Sharpe ratio (`0.95` over 1 trial), `StepM`, the exposure null, and the `after the source` check after `2019-07-30`.

**Refuted if:** Net excess return over `DTB3` after costs and UK tax is zero or negative. The thesis also fails if the rule fails the deflated Sharpe ratio (`0.95`), `StepM`, or the exposure null. It also fails if the mean gross `6E` return on scheduled ECB decision days is zero or negative. That outcome would show that Brusa, Savor and Wilson's (2020) null result for ECB announcements extends to CME Euro FX futures.
