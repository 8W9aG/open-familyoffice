# Out-of-the-money buy-writing on the S&P 500 into FOMC statements when VIX is above its 20-day mean

Draw `draw-1225033001`: a revise draw for `buy-write-pre-fomc-high-vix` (daily, options). It is the tenth trial in the `pre-fomc-drift` family, and `buy-write-pre-fomc-high-vix` stays published unchanged. I commit this thesis before any test.

## The claim

Hold `CBOE-BXMD` from the close on the eve of a scheduled FOMC statement to the close on its day, only when the last known VIX close is above its 20-trading-day mean. (`CBOE-BXMD` holds the S&P 500 and sells a one-month 30-delta call each month.) Hold three-month Treasury bills at all other times. From 1994, this earns more than bills after costs and UK tax. On the same days it also earns more per statement than the parent, which sells the call at the money.

The parent passed its gates as a `paper trade`, but it left two faults:

- **It never saw 1994 to March 2002.** `CBOE-BXM`'s spread record starts on 2002-03-22, so the harness left out about 65 scheduled statements. `CBOE-BXMD`'s spread record starts in 1986, so this test can start with the first statement that the Fed announced on the day, in February 1994.
- **Five statements carry much of the gain.** Without its five best, the parent's mean fell from +30.2 to +12.8 bps, with a standard error of 7.6 bps. An at-the-money call also cuts the gain on exactly the days when stocks jump. A 30-delta call leaves more of that gain, and the added years dilute the five days.

I change one thing only: the strike of the call. The entry, the exit and the VIX filter are the parent's.

## The mechanism

- **The premium for uncertainty.** Hu, Pan, Wang and Zhu (2022) argue that stocks earn a premium before scheduled news, when uncertainty has built up, and use the VIX to gauge it. A 30-delta covered call has a delta of about 0.7 when it is sold, against about 0.5 for one at the money. So it holds more of that premium.
- **The fall in implied volatility.** Once the statement is out, implied volatility should fall, and the seller of the call keeps the difference. This part is smaller for a 30-delta call than for one at the money, because its vega is smaller.

The loser is the investor who cuts stock exposure, or buys options, before a scheduled statement.

The case against has four parts. The rule is closer to `SPY` than the parent is, so it is even less a test of option selling. The bear market of 2000 to 2002 has high-VIX statements that fell. The added years are inside Lucca and Moench's sample, so they are out of sample for the parent's rule but not for the pre-FOMC drift. And the 10th trial raises the bar of the deflated Sharpe ratio.

## The sources

- Hu, G. X., Pan, J., Wang, J., and Zhu, H. (2022). Premium for heightened uncertainty: Explaining pre-announcement market returns. *Journal of Financial Economics* 145(3), 909–936. Working paper: NBER Working Paper 25817, May 2019. Issue #2633 tracks its review. Only its abstract has been read in this project, so I give no sample end. The spec sets `published: 2019`, as the parent does.
- Lucca, D. O. and Moench, E. (2015). The Pre-FOMC Announcement Drift. *Journal of Finance* 70(1), 329–371. Its review is `docs/literature/pre-fomc-drift.md`. Its intraday sample runs from September 1994 to March 2011. It finds no such drift before other macroeconomic news.
- Carr, P. and Wu, L. (2009). Variance Risk Premiums. Its review is `docs/literature/variance-risk-premiums.md`.

**Hindsight.** I read the parent's full write-up first, with its results by period and its best days. I also know from `covered-call-otm-when-options-dear` that `CBOE-BXMD` beat `CBOE-BXM` when held all the time. So the span from 2002 is not new evidence. The new evidence is 1994 to March 2002, and I have computed nothing on it.

## What the dependency graph says

`CBOE-BXMD` has no report in `docs/tickers/`, and `registry/graphs/suggested-edges.json` (the build as of 2020-01-01) names no edge onto it. This thesis uses no edge.

## The exact rule

- **Ticker:** `CBOE-BXMD`. **Benchmark:** cash (three-month Treasury bills, `fred.DTB3`).
- **Datasets:** `macro-calendar` (`fomc.statement`, `field: statement`) and `fred` (`VIXCLS`).
- **Condition:** hold `CBOE-BXMD` when all three are true at the time the rule acts:
  1. A scheduled statement falls within the next `lead_hours` (48).
  2. No scheduled statement falls within the next `near_hours` (24).
  3. The last known `VIXCLS` close is above its mean over `vix_window` (20) closes.
- **Otherwise:** three-month Treasury bills.
- **Parameters:** `lead_hours: 48`, `near_hours: 24`, `vix_window: 20`, all from the parent. I tune none of them.

## The result expected, and what refutes it

I expect about 260 statements from 1994, with 100 to 120 held, a mean net excess of +25 to +40 bps on a held day, and a Sharpe ratio of +0.4 to +0.6.

The thesis is refuted if any of these is true:

- The mean net excess over bills on the held days from February 1994 to 2002-03-25, which the parent could not see, is at or below 0.
- On the days that both rules hold from 2002-03-26, the mean net excess is at or below the parent's.
- Over the whole span, the mean gross excess on held days is at or below that on the skipped, low-VIX statement days.
- The mean net excess on the held days after 2019 is at or below 0.

I will also report the mean without the five best days, and the return that `SPY`'s beta does not explain. Neither one refutes the claim alone.
