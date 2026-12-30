# From stocks into REITs for a week after REITs alone fall hard, hourly

Draw `draw-1228053552`: a revise draw for an hourly strategy in the real estate market. It revises `vnq-late-selloff-rebound-hourly`, and it is trial 4 in the family of `etf-rod-intraday-momentum`. This thesis was written before any test.

## In brief

- **Claim:** When REITs fall much more than stocks in a day, part of the gap is price pressure, and it closes over the next week.
- **Rule:** Hold SPY at half of the book, and VNQ in its place for five sessions after VNQ trails SPY by 1.5 points at 15:30.
- **Result:** Sharpe +0.28 against SPY's +0.40 from 2000 to 2026, with a drawdown of 40% against 56%; rejected.

## What failed in `vnq-late-selloff-rebound-hourly`

`vnq-late-selloff-rebound-hourly` bought `VNQ` for five sessions when it was down more than 2% on the day at 15:30, and held bills at other times. It was `rejected`, with a Sharpe ratio of +0.10 against +0.31 for `VNQ`. Three things failed:

- **It could not tell pressure on REITs from a fall in all stocks.** Most of its signals came in market crashes. It held `VNQ` through the worst of 2008 and of March 2020, and its largest drawdown was 63%.
- **It gave up the premium of stocks.** It was in bills for 79% of the hours, so the few held hours had to earn more than `VNQ` did in all of them.
- **It took the most volatile hours.** It had most of the volatility of `VNQ` in a fifth of the time, and the extra return did not pay for it.

Its write-up says that another trial needs a direct measure of the forced selling, and not another line or holding time. The registry has no series of the assets of `DRN` or `DRV`. So this revision changes what the fall is measured against, and what the book holds when there is no signal. That is a cleaner measure of selling in REITs alone, but it is still not the flow itself.

## The claim

When `VNQ` has lost more than 1.5 points more than `SPY` from the previous close to 15:30, part of that gap is price pressure on REITs alone. That part comes back over the next week. So a book in `SPY` that moves to `VNQ` for the five sessions after such a day has a higher Sharpe ratio after costs than `SPY` held always.

## The mechanism

- **Who sells.** Leveraged real estate funds, such as `DRN` and `DRV`, and dealers who are short options on REITs must sell into the close after a fall. So must holders who leave the sector through its funds. They trade for their hedge or for speed, and they pay for it.
- **Who buys.** A buyer who holds stocks anyway can take the other side with no new market risk: they sell `SPY` and buy `VNQ`. They earn the part of the gap that closes. This rule is that buyer.
- **Why against `SPY`.** A fall that all stocks share is mostly news about the market. Subtracting `SPY` takes out most of it, and leaves what is special to REITs.
- **Why it may fail.** What is special to REITs can also be news, about rates, credit or rents. Such news can continue for weeks, as in 2007 and 2022. Each signal also costs two round trips, one in each fund.

## The sources

- **Main source:** Baltussen, Da, Lammers and Martens (2021), "Hedging demand and market intraday momentum", *Journal of Financial Economics* 142(1), 377–403, the family's source. Issue #1070 asks for its review. This run was unattended and read no paper. The paper doesn't test this rule. The spec gives `published: 2021`, as the family does. I know no sample end, so I give none.
- **Lehmann (1990)**, `docs/literature/weekly-reversal-lehmann.md`: weekly reversal in single stocks, measured against the average stock, as the price of liquidity.
- **Gatev, Goetzmann and Rouwenhorst (2006)**, `docs/literature/pairs-trading.md`: two prices that move together and then part tend to meet again, with a profit that shrank late in their sample.

**What was known before the test.** The idea carries hindsight from these facts:

- The result of `vnq-late-selloff-rebound-hourly`, on the same bars. `VNQ` earned 1.10 bp an hour in its held hours against 0.40 bp in the others, but from 2022 the gap had the opposite sign.
- `docs/tickers/VNQ.md` (`data_through: 2026-12-24`) gives `VNQ` a daily autocorrelation of −0.157 and a beta of 1.10 to `SPY`. This thesis takes no rule from that report's section 8.
- `SPY` had a higher Sharpe ratio than `VNQ` since 2004. That works against the rule, whose benchmark is `SPY`.

## What the dependency graph says

The latest build has no usable edge for `VNQ` (`docs/tickers/VNQ.md`, section 4). The rule reads the prices of `VNQ` and `SPY` only, and uses no edge.

## The exact rule

- **Tickers:** `VNQ` and `SPY`, on the hourly bars of their registered source, Alpha Vantage.
- **Signal:** the total return of `VNQ` over 6 bars (`rod_bars: 6`), less the price return of `SPY` over the same bars, read at the 15:30 bar. The newest closed bar then ends at 15:30, and six bars before it is the previous 16:00 close. The dividend of `VNQ` is added back, so its ex-date is not a fall. That of `SPY` is not, so on four days a year the gap reads about 0.4 points too high, which makes a signal less likely.
- **Entry:** when that gap is below `gap: -0.015`, the orders fill at that day's 16:00 close: sell `SPY`, buy `VNQ`.
- **Hold:** `VNQ` for 35 bars (`hold: 35`), five sessions. A new signal in that time starts the count again.
- **Otherwise:** `SPY`.
- **Size:** half of the book (`cap: 0.5`), with the other half in three-month Treasury bills. `SPY` lost more than half of its value from 2007 to 2009. So a full book would break the harness's 50% cap on drawdown whether or not the claim is true. Half size changes the Sharpe ratio little.
- **Buffer:** a held share trades only when it is more than a tenth of its size from its target (`buffer: 0.1`), so drift doesn't cost a trade each hour.
- **Benchmark:** `SPY` bought and held, the harder of the two funds to beat.
- The line of 1.5 points is a round number, below the parent's 2% because a gap between two funds is smaller than a fall. The other values are the parent's. No other value was tried.

## The result expected, and what refutes it

Expected: `VNQ` held on 10% to 30% of the hours. A mean return of `VNQ` less `SPY` in those hours above zero and above that in the other hours. A Sharpe ratio a little above that of `SPY`.

Refuted if the Sharpe ratio after costs is at or below that of `SPY`, or if `VNQ` earned no more than `SPY` in the hours that the rule held it.

## The result

The test: `scripts/backtest.py vnq-lags-spy-selloff-switch-hourly --family`, on 47,411 hourly bars from 2000-01-11 to 2026-12-24. Idle cash earned FRED's three-month bill rate. `VNQ` started in 2004, so before then the book held only `SPY` and bills.

**Verdict label: rejected.** Three checks failed that decide it, besides the pool check:

- The deflated Sharpe ratio is 0.000 against the level 0.95, over 4 trials. Counting this trial alone gave 0.888, so the rule fails with or without its family.
- StepM does not reject a zero alpha at a family-wise error of 10%.
- After costs and UK tax, the monthly Sharpe ratio over the bills is 0.137 below that of `SPY` (one-sided p = 0.9999).

The returns, Sharpe ratios and drawdowns in this table are net of costs and before UK tax. Dividends are net of the tax withheld at source.

| Metric | Strategy | SPY bought and held |
| --- | ---: | ---: |
| Total | +192.5% | +656.1% |
| A year | +4.1% | +7.8% |
| Volatility | 11.0% | 17.8% |
| Sharpe ratio | +0.23 | +0.40 |
| Max drawdown | −41.8% | −56.2% |

- **Drawdown:** it is under the cap of 50% only because the book is half in bills. It ran from June 2007 to March 2009.
- **Costs:** they summed to 31.7% of capital over the run, and took 15% of the Sharpe ratio before costs. So costs are not the main fault.
- **Factors:** the alpha against the five factors and momentum is −1.9% a year, with a standard error of 1.0%.

The other three members of the family were rerun with 4 trials. Each is still `rejected`.

## What the held hours earned

I computed this section after the test, with a separate script on the same hourly bars. It rebuilt the rule from the text above, and its hourly returns have a correlation of 0.999 with the record's from October 2004. The figures are total returns before costs, in basis points an hour, from October 2004. `VNQ` was held on 22.5% of those hours, inside the 10% to 30% expected, in 178 spells after 320 signals.

| Period | VNQ less SPY, held hours | VNQ less SPY, other hours |
| --- | ---: | ---: |
| All | −0.13 | −0.08 |
| To 2021 | −0.08 | 0.08 |
| From 2022 | −0.31 | −0.59 |
| 2008, 2009 and 2020 | 0.67 | −0.55 |
| All other years | −0.48 | −0.03 |

`VNQ` earned a little less than `SPY` in the held hours. A spell gave −0.06% on average, with a standard error of 0.21%, and 84 of the 178 gained. I moved the pattern of held hours to 4,000 random start points, and 55% of them gave a gap as high. So the signal did not choose better hours for REITs than chance does.

**The first session alone looks different, but only in the crises.** Over the 7 bars after the entry, `VNQ` beat `SPY` by 34 bp on average, with a standard error of 12 bp. In 2008, 2009 and 2020 the figure is 89 bp (30 bp), from 123 signals. In all other years it is 0 bp (7 bp), from 197 signals, and from 2022 it is −8 bp (15 bp). I looked at this split after the result, so it is hindsight. It does not support a rule with a shorter hold, because the effect is absent in ordinary years.

## Did the thesis hold?

**No.** Both refutations that the thesis stated came true. The Sharpe ratio after costs is below that of `SPY`, and `VNQ` earned no more than `SPY` in the hours that the rule held it.

Subtracting `SPY` did not isolate price pressure. The two large spells of 2008 show both sides. From 2 to 31 October 2008, `VNQ` lost 17 points against `SPY`. From December 2008 to June 2009, one spell of new signals gained 10 points. Falls in REITs alone were often news about credit, and the news went on.

**After the source.** From 2022, the Sharpe ratio is +0.72 against +0.68 for `SPY`. That small lead is not from the signal. In those years `VNQ` trailed `SPY` in the held hours too, by 0.31 bp an hour, and the mean excess over `SPY` is negative.

**For the family.** Four trials now use the day's return to 15:30: with the move for half an hour, against it for a week, and against it relative to `SPY`. None passes. The price alone does not show forced selling in REITs. I would not try another price rule here before the funds' own flows are registered.

## What it did without

- **The forced flow itself.** The spec lists the daily assets of `DRN` and `DRV` under `wanted`. They would give the size of the trade that the funds must do at the close.
- **The spread of VNQ.** `registry/tickers/VNQ.yaml` has no quoted spread, so the harness estimates it from hourly ranges, which is probably too high. A smaller cost can't change the verdict, because `VNQ` earned less than `SPY` in the held hours before any cost.
- **The paper.** The main source is cited from memory. Issue #1070 asks for its review.

## Literature issues

None opened. The main source has an open issue, #1070, and the other two have their pages.

## Rerun with a registered spread (2026-12-30, #4951)

This strategy holds `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +4.06% | +4.62% |
| Sharpe ratio, net | +0.234 | +0.281 |
| Maximum drawdown | -41.8% | -40.0% |
| Costs, of capital | 31.7% | 11.7% |
| Deflated Sharpe ratio | 0.000 | 0.000 |

The verdict does not change.
