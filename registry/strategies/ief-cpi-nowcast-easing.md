## In brief

- **Claim:** Intermediate Treasuries earn more for their risk while the Cleveland Fed's nowcast of monthly CPI inflation is low.
- **Rule:** Each month, hold IEF while the 21-day mean of the headline CPI nowcast is below its 252-day mean, else bills.
- **Result:** Sharpe −0.06 against IEF's −0.17 from 2014 to 2026, with a drawdown of 17% against 25%, and a DSR of 0.416; rejected.

## The claim

At the start of each month, hold IEF (the iShares 7–10 Year Treasury Bond ETF) while the Cleveland Fed's nowcast of the month-on-month rise of the US CPI is low: its mean over the last 21 business days is below its mean over the last 252. Hold three-month bills otherwise. From 2014 to now, this earns a higher net Sharpe ratio than IEF bought and held, with a smaller largest loss.

## The mechanism

A rise of inflation makes the market expect a higher Fed rate, and intermediate yields rise, so IEF loses. The CPI for a month is published about two weeks after the month ends. The Cleveland Fed's nowcast of that month is public each business day before that. It reads daily oil prices and weekly retail gasoline prices, so it gives the headline CPI's news weeks before the print. The thesis is that Treasury prices take in this news slowly, because most holders wait for the print. The holders who stay in intermediate Treasuries while the nowcast points to faster inflation lose to the rule.

There is a strong reason to expect no edge: the nowcast's inputs, oil and gasoline prices, are public and trade every day, so a liquid Treasury market can price them at once.

## The sources

- Knotek and Zaman (2014), "Nowcasting U.S. Headline and Core Inflation", Federal Reserve Bank of Cleveland working paper 14-03, later in the Journal of Money, Credit and Banking (2017). It gives the nowcast's model and shows that it is more accurate than the surveys' forecasts of the headline CPI over the current quarter. It does not test a trading rule on bonds. Its review is open as #1991. The working paper's number, 14-03, dates it to 2014, so the spec gives `published: 2014`, a year only. I cannot read its sample end without the paper, so the spec gives no `sample_end`. The nowcasts start in August 2013, so almost all of the test is after the source.
- Knotek and Zaman (2023), on the real-time record of the nowcasts. Its review is open as #2296. The dataset's description says that the nowcasts from the third quarter of 2013 on are those published in real time, so the test uses no back-filled nowcast.
- `docs/tickers/CPIAUCSL.md`, section 4: monthly inflation has an autocorrelation of 0.585 at lag 1, so a month of fast inflation tends to be followed by more. This is a description, not a finding.
- The step from the nowcast to a rule on Treasuries is this thesis's own. No paper was searched for it, because this run is unattended (#1528).

## What the dependency graph says

No ticker report covers IEF or the nowcast. `docs/tickers/CPIAUCSL.md` says the latest build has no usable edge from CPIAUCSL. The draw suggested the edge `fred/CPIAUCSL -> yahoo-finance/VWEHX` (lag 3, sign −1, monthly, build of 2020-01-01). That edge is on high-yield bonds, not Treasuries, and `vwehx-cpi-easing` has tested it. The thesis agrees with its sign, faster inflation and then lower bond returns, but does not rest on it. The rule uses no graph edge, so the spec names no `edges`.

## The exact rule

- Ticker: IEF. Benchmark: IEF bought and held (the default).
- Rebalance: monthly, on daily bars.
- Data: `cleveland-fed-nowcast`, symbol `CPI`, the field `value`, which is the nowcast of the day's own calendar month, in percent. A back-filled day counts as known from 00:00 UTC on the next day.
- Signal: `mean(series(cleveland-fed-nowcast.CPI, value), short) < mean(series(cleveland-fed-nowcast.CPI, value), long)`, with `short: 21` and `long: 252`. At the start of a month, the last 21 business days are mostly the nowcast of the month just ended, whose CPI is not yet out.
- When the signal holds, hold IEF with the whole book. Else hold bills.
- No parameter was tuned. 21 and 252 days are one month and one year. Only the headline CPI nowcast is tried. The core nowcasts are not, because they read mostly past CPI prints and give less early news.

## The result expected, and what refutes it

Expected: a Sharpe ratio above IEF's from about 2014, the first month with 252 days of nowcasts, with a smaller largest loss. The test window holds the inflation of 2021–2022, and I know that it came, so a rule that steps out of Treasuries when inflation rises can look good from hindsight alone. The 2022 drawdown of IEF is the obvious place for such a rule to win, and the result must be read with that in mind.

Refuted if the net Sharpe ratio is not above IEF's over the same span, or if the largest loss is not smaller, or if the deflated Sharpe ratio fails.

## The test

`uv run python scripts/backtest.py ief-cpi-nowcast-easing`, on 2026-12-19. It ran on daily bars from 2014-09-03 to 2026-12-18 (3,093 bars), as the first trial of its family. The first 252 business days of nowcasts, from August 2013, fill the long mean, so the test starts in September 2014, as the thesis expected.

## The result

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.416 over 1 trial, against the level of 0.95. StepM does not reject a zero alpha, and the rule's Sharpe ratio over bills does not beat IEF's by enough after costs and tax. The drawdown, look-ahead oracle and position checks passed.

| | The rule, net | IEF bought and held |
| --- | --- | --- |
| Return a year | +1.7% | +0.8% |
| Volatility | 4.9% | 6.5% |
| Sharpe ratio over bills | −0.06 | −0.17 |
| Max drawdown | −17.5% | −24.5% |

The rule was in IEF for 51% of the time, with a beta of 0.56 to it. Its costs were 5.3% in total over the span.

**The thesis is refuted.** The net Sharpe ratio is above IEF's and the largest loss is smaller, but the deflated Sharpe ratio fails, which the thesis named as a refutation. The gain over IEF comes from holding bills half of the time in a span when IEF earned less than bills, not from timing:

- On the days that the rule held IEF, IEF earned a little less than its own mean. The in-market excess over IEF is −0.0015% a day, and the in-market PSR is 0.475.
- A random rule with the same exposure does as well or better 39% of the time (exposure null p-value 0.393).
- The nowcast did not step out of the loss of 2022. The rule lost 9.2% in 2022, against IEF's 15.4%, which is close to what half the exposure gives. The headline nowcast was high in 2021 and early 2022, but it fell with oil prices in the second half of 2022 while the Fed still raised its rate, so the rule went back into IEF while yields still rose.

Each calendar year, net, from the record's daily series (my own computation, not a harness check):

| Year | The rule | IEF |
| --- | ---: | ---: |
| 2014 (from September) | +1.6% | +2.4% |
| 2015 | +1.4% | +1.2% |
| 2016 | +4.0% | +0.7% |
| 2017 | +3.8% | +2.3% |
| 2018 | +0.3% | +0.6% |
| 2019 | +2.9% | +7.7% |
| 2020 | +4.5% | +9.8% |
| 2021 | +1.1% | −3.4% |
| 2022 | −9.2% | −15.4% |
| 2023 | +1.6% | +3.2% |
| 2024 | +0.7% | −1.2% |
| 2025 | +7.6% | +7.4% |
| 2026 (to 18 December) | +1.8% | −2.7% |

**After the source.** The source is dated 2014, so the harness splits at 2014-12-31. Only 84 days fall before it, and 3,009 after. After the split, the rule's Sharpe ratio is +0.38 against IEF's +0.13 in the harness's own units, and its mean excess over IEF is +0.0034% a day. That is the same small gain from lower exposure as above, not evidence of an edge.

## What the unit did without

- **The nowcast's own error.** The rule reads the level of the nowcast, not its surprise against the consensus forecast of the CPI. The market prices the consensus, so the news is the gap between the two, which the registry does not have.
- **A short sample.** The real-time nowcasts start in August 2013, so the test has about twelve years and one inflation cycle.
- **Headline, not core.** The headline nowcast moves with oil, which the Fed looks through. A rule on the core nowcast is a separate trial, and it was not run.

## Literature

The two sources already have open review issues: #1991 (Knotek and Zaman, 2014) and #2296 (Knotek and Zaman, 2023). No new literature issue was opened.
