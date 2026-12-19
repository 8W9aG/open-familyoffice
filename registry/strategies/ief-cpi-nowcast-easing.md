## The claim

At the start of each month, hold IEF (the iShares 7–10 Year Treasury Bond ETF) while the Cleveland Fed's nowcast of the month-on-month rise of the US CPI is low: its mean over the last 21 business days is below its mean over the last 252. Hold three-month bills otherwise. From 2014 to now, this earns a higher net Sharpe ratio than IEF bought and held, with a smaller largest loss.

## The mechanism

A rise of inflation makes the market expect a higher Fed rate, and intermediate yields rise, so IEF loses. The CPI for a month is published about two weeks after the month ends. The Cleveland Fed's nowcast of that month is public each business day before that. It reads daily oil prices and weekly retail gasoline prices, so it gives the headline CPI's news weeks before the print. The thesis is that Treasury prices take in this news slowly, because most holders wait for the print. The holders who stay in intermediate Treasuries while the nowcast points to faster inflation lose to the rule.

There is a strong reason to expect no edge: the nowcast's inputs, oil and gasoline prices, are public and trade every day, so a liquid Treasury market can price them at once.

## The sources

- Knotek and Zaman (2014), "Nowcasting U.S. Headline and Core Inflation", Federal Reserve Bank of Cleveland working paper 14-03, later in the Journal of Money, Credit and Banking (2017). It gives the nowcast's model and shows that it is more accurate than the surveys' forecasts of the headline CPI over the current quarter. It does not test a trading rule on bonds. Its review is open as #1991. It reports no sample end in a form that I can read without the paper, so the spec gives no `sample_end` and no `published`.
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
