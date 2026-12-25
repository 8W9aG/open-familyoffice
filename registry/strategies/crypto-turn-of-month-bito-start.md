# Crypto at the start of the month, through BITO

Draw `draw-1217203345`: a revise draw for a daily strategy in the crypto market, on `crypto-turn-of-month-bito`. This unit is a new trial in the family `crypto-turn-of-month`, the family's third. This thesis was written before any test.

## In brief

- **Claim:** Bitcoin's turn-of-the-month gain comes on the month's first two trading days, so BITO held only then beats BITO held always.
- **Rule:** Hold BITO for the returns of each month's first two trading days, else bills.
- **Result:** Sharpe −0.57 against BITO held's −0.10 from 2021 to 2026, with a drawdown of 29% against 78%; rejected.

## The claim

Bitcoin's turn-of-the-month gain, where it still exists, comes at the start of the month and not on the month's last day. So hold BITO, the ProShares Bitcoin Strategy ETF, for the returns of the first two trading days of each month only, and hold bills on all other days. This rule earns more a unit of risk, after costs, than holding BITO all the time.

## What failed before, and what this changes

`crypto-turn-of-month-bito` held BITO for the returns of the trading days `t = −1`, `+1`, `+2` and `+3`. It was rejected, with a Sharpe ratio of −1.17 against BITO held's −0.04. Its write-up gives two causes:

1. **The window lost money before costs.** In its diagnostic, BITO's mean return was −0.98% on day −1 (t = −2.90), +0.19% on day +1, +0.37% on day +2 and −0.12% on day +3, against +0.07% on other days.
2. **Costs.** The harness charges about 1% for each round trip on BITO, from a spread estimated from each bar's range.

This unit changes the window. It keeps the days that the crypto mechanism names, and drops the days that only the equity literature names:

- **Day −1 is dropped.** In equities, the month's last day gains from institutional flows at the month end, such as window dressing and pension contributions (Lakonishok and Smidt 1988, McConnell and Xu 2008). Few of those flows buy bitcoin. The rule took day −1 from `equity-turn-of-month`, not from a crypto mechanism.
- **Day +3 is dropped.** The mechanism below puts the buying on the first days of the month. By day +3, those orders are done.
- **Days +1 and +2 are kept.** Retail recurring purchases and salaries paid at the month end put new money into bitcoin on the first days of the month.

**This change carries hindsight.** I chose the window after I read the parent's diagnostic, which shows these two days as the only positive days of the four. So this unit is a split found after a test. It is a trial in the family, the DSR counts three trials, and the result must be read with that bias. The diagnostic's numbers on days +1 and +2 are not significant (t = +0.51 and +1.00). So the hindsight selects days that may only be noise, and a refutation is the likelier result.

I checked one more fact in the cached Yahoo Finance bars before this thesis: BITO goes ex-dividend on the first trading day of almost every month, with distributions of up to 7% of the price in 2024. The harness pays the distribution to a holder on the ex-date, so day +1's total return is +0.21% on my count, and its price return is −1.70%. The record's series uses the total return. So the distribution doesn't bias the test, but a holder on day +1 gets each month's distribution and pays UK tax on it.

This unit does not change the costs. It makes the same number of round trips as the parent, about one a month, and it is in the market half as many days. BITO's issuer quotes a 30-day median spread of 0.10% (read on 2026-12-03, as the parent records), but `registry/tickers/BITO.yaml` has no `spread`. A `spread` would change `bito-vol-managed`'s records too, so it belongs in its own PR.

## The mechanism

Retail investors schedule recurring bitcoin purchases, and many of them are paid at the month end. So new money comes into bitcoin on the first days of each month. If no sellers time the calendar against these orders, the price rises in the days after them. The scheduled buyers lose to the rule, because they buy on a calendar day and not at a chosen price. BITO holds front-month CME bitcoin futures, which follow spot bitcoin closely over a few days. BITO trades only on weekdays, so its first bar of a month also carries the weekend's move when the month turns on a weekend.

## The sources

- Kumar, S. (2022). Turn-of-the-month effect in cryptocurrencies. *Managerial Finance* 48(5): 821–829. <https://doi.org/10.1108/MF-02-2022-0084>. This is the main source, as in the parent. Its abstract gives its sample as "from August 2015 to August 2021", which is a month and not a day, so the spec gives only its publication date, 2022-03-18.
- Lakonishok and Smidt (1988) and McConnell and Xu (2008), for the equity window and its month-end flows, as the parent cites them.
- The parent's write-up, `registry/strategies/crypto-turn-of-month-bito.md`, for the diagnostic of the window. This is the hindsight above.
- Literature issues #1313, #1314 and #1644 to #1647 cover these sources. This run is unattended, so I read no new source.

## What the dependency graph says

`BITO` has no ticker research report in `docs/tickers/`, so there is no section 4 to read. The rule reads only the calendar, so it uses no edge from the dependency graph.

## The exact rule

- Ticker: `BITO`, daily bars from Yahoo Finance.
- Condition (`when`): `month_end(weekdays) <= $end_days`, with `end_days: 2`. The harness holds the return of the second bar after a signal. In the parent, the signals on the days −3, −2, −1 and +1 held the returns of the days −1, +1, +2 and +3. So the signals on the days −2 and −1 hold the returns of the days +1 and +2.
- Sizing: long only, the whole book in BITO in the window. Bills (DTB3) on all other days.
- Parameters: `end_days: 2`. One trial, the family's third. No other window is tried.
- Benchmark: the default, BITO held long.

## The result expected, and what refutes it

- **Expected:** a mean daily return on the two held days above the mean on other days, and a Sharpe ratio above BITO held long's. The rule is in the market about 2 days in 21 (10% of days).
- **Refuted:** a Sharpe ratio at or below BITO held long after costs, or a mean excess over the benchmark after 2022-03-18 that isn't above 0 (the harness's `after the source` check). With about 1% of costs for each round trip and a gross gain of about 0.5% a month in the parent's diagnostic, a refutation after costs is the likelier result. The return before costs, in the `trading speed` check, tells whether the window has a gain at all.

## The test

`uv run python scripts/backtest.py crypto-turn-of-month-bito-start --family`, on Yahoo Finance daily bars for `BITO`, from 2021-10-22 to 2026-12-16 (1,293 trading days). Idle cash earns FRED's three-month bill rate (`DTB3`). Fills pay half of a spread estimated from each bar's range. UK tax applies. The benchmark is BITO held long, and BTC-USD held is the competitor. The `--family` run reran the two earlier members with three trials counted. `crypto-turn-of-month` went from a Sharpe ratio of −0.73 to −0.74, and `crypto-turn-of-month-bito` from −1.17 to −1.18, because the sample now ends on 2026-12-16. Both stay rejected.

## The result

**Rejected.** The record is `backtests/crypto-turn-of-month-bito-start.json`.

| | Strategy, net | BITO held |
|---|---|---|
| Return a year | −4.2% | −14.7% |
| Sharpe ratio | −0.51 | −0.10 |
| Max drawdown | −27.9% | −77.9% |

- The rule was in the market on 120 days, 9.3% of days, in 62 windows. Its deflated Sharpe ratio is 0.002 over 3 trials, against the level 0.95. StepM doesn't reject a zero alpha. Its mean excess over the benchmark is −0.110% a day.
- **After the source** (`after the source` check, split at the publication, 2022-03-18). Before it, 102 days: Sharpe −0.15 against the benchmark's −1.28, with a mean excess of +0.341% a day. After it, 1,191 days: Sharpe −0.24 against +0.12, with a mean excess of −0.038% a day.
- **Before costs, the window gained.** On the 120 held days, BITO's mean total return was +0.31% a day, against a net return of +0.001% for the rule. Over the 62 windows, BITO gained +0.63% a window on my count from the record's series (day +1: +0.20%, t = +0.54; day +2: +0.46%, t = +1.24). The window's t-statistic is +1.15, so the gain isn't significant.
- **The costs took all of it.** The `trading speed` check says that costs take 130% of the Sharpe ratio before costs. The harness charges about 0.6% for each round trip on BITO, about as much as the window's gross gain.

**Did the thesis hold? No.** The new window removed the parent's loss before costs: the gross gain moved from about −0.5% a month to about +0.6% a month. But the gain is not significant, and I chose these days after the parent's diagnostic, so part of the gain is the hindsight in that choice. After costs at the harness's estimate, the rule earned about bills less tax, and its Sharpe ratio is below BITO held's. The low drawdown comes from being in bills on 91% of days, not from the rule's timing.

## What it did without

- **BITO's quoted spread.** The harness estimates BITO's spread from its daily range, at about 0.3% a side. BITO's issuer gives a 30-day median of 0.10% (read on 2026-12-03, as the parent records). At the quoted spread, a round trip would cost about 0.1% plus fees, and the rule would keep most of its +0.6% a month before costs. This is the most important gap, but that gain is not significant and carries hindsight, so a lower cost would not make the rule a candidate. A `spread` for BITO in `registry/tickers/BITO.yaml` changes the records of `bito-vol-managed` and `bito-vol-managed-monthly` too, so it belongs in its own PR.
- **An untouched sample for the window.** The window was chosen on BITO's full sample, so no span of this test is out of sample for the choice. Only new months after 2026-12-16 can test it fairly.
- **A short sample.** BITO started on 2021-10-18, so the test has 102 days before the source's publication and no crisis window.
- **The futures roll and the distributions.** BITO goes ex-dividend on day +1 of almost every month. The harness pays the distribution to the holder, but UK tax on it falls on the rule in each window.

## Datasets wanted

None new. The parent family's `crypto-quoted-spreads` covers the spot coins. BITO's quoted spread is a ticker field, not a dataset.

## Literature issues opened

None. Every source has an issue already (#1313, #1314, #1644 to #1647). This run is unattended, so I read no new source.
