# Leave the fund that is bought into the close, REITs or stocks, hourly

Draw `draw-1230052216`: a revise draw for an hourly strategy in the real estate market. It revises `equity-etf-closing-half-hour-periodicity`, as trial 3 of that family. This thesis was written before any test of the rule.

## In brief

- **Claim:** Steady buying of one fund into the close, REITs or stocks, pushes its price too high, and it lags the other until the buying ends.
- **Rule:** Hold VNQ and SPY in equal shares with half of the book, but leave the one that has clearly won the last 40 closing half-hours.
- **Result:** Sharpe +0.50 against buy and hold's +0.41 from 2004 to 2026, with a drawdown of 32% against 64%; rejected.

## What failed in `equity-etf-closing-half-hour-periodicity`

- **The first unit** held six equity ETFs, `VNQ` among them, from 15:30 to 16:00 each day, by the sign of each fund's closing half-hours of the last 20 days. It earned 0.52 bp a day before costs, less than one quoted spread. It was `rejected`.
- **The second trial,** `vnq-closing-half-hour-votes-hourly`, mended the cost. It held `VNQ` for weeks while more of its last 40 closing half-hours rose than fell. It was `rejected` too: `VNQ` earned less in the held hours than in the others, before any cost.

Two faults are left, and this revision addresses both:

- **Both units read a fund alone.** The source sorts stocks against each other. A fund's own closing half-hour holds the move of the whole market, which says nothing about buying in that fund. So this rule reads `VNQ`'s closing half-hour against that of `SPY`.
- **The second trial followed the buying.** Its own thesis named the reason not to: funds with large inflows do worse later. So this rule steps away from the fund that is bought.

## The claim

When `VNQ` has beaten `SPY` in clearly more than half of the last 40 closing half-hours, steady buying into the close has pushed REITs too high against stocks, and they lag `SPY` until the buying has passed. The mirror image holds for `SPY`. So a book that leaves the fund that is bought, and holds both when neither is, has a higher Sharpe ratio after costs than the two funds in equal shares.

## The mechanism

- **Who buys.** Index funds, allocators and funds that rebalance to the closing price trade at the close. When money moves into one sector for weeks, that sector beats the market in the closing half-hour for weeks.
- **Why it reverses.** Such buyers trade because they have money to place, not because they know something. Brown, Davies and Ringgenberg find that funds with large creations earn less in the months after than funds with large redemptions. The late buyers pay, and a holder who can wait earns it.
- **Why votes.** One closing half-hour in a crash can outweigh a month of ordinary ones. A count reads how steady the buying is.
- **Why it may fail.** The closing half-hour is a noisy sign of flow, and most of it is news. The two funds are close to each other, with a correlation near 0.74, so the gain from choosing between them is small. A flow can also last longer than the count.

## The sources

- **The idea:** the record and write-up of `vnq-closing-half-hour-votes-hourly`, which end on 2026-12-24. They found that `VNQ` earned 0.99 bp an hour less in the held hours than in the others, and named the opposite rule as a possible trial 3.
- **The mechanism:** Brown, Davies and Ringgenberg (2021), "ETF arbitrage, non-fundamental demand, and return predictability", *Review of Finance* 25(4), 937–972, `docs/literature/etf-arbitrage-non-fundamental-demand.md`. It sorts funds against each other by creations and redemptions, not by closing prices. The page gives no sample end.
- **The pattern:** Heston, Korajczyk and Sadka (2010), `docs/literature/intraday-periodicity.md`, the family's source. It finds that a stock's return in a half-hour, against other stocks, repeats for up to 40 trading days.

**What was known before the test.** This idea carries hindsight, and the test can't remove it. The sign was suggested by trial 2, on the same bars of `VNQ` that this test uses. So the spec gives `sample_end: 2026-12-24`, and no span after it exists yet. Two things are new: the reading against `SPY`, and the holding in `SPY`. `vnq-lags-spy-selloff-switch-hourly` also moved between the two funds, after one day's gap, and was `rejected`.

## What the dependency graph says

The latest build has no usable edge for `VNQ` (`docs/tickers/VNQ.md`, section 4). `SPY` has no report. The rule reads the prices of the two funds only, and uses no edge.

## The exact rule

- **Tickers:** `VNQ` and `SPY`, on the hourly bars of their registered source, Alpha Vantage.
- **Closing bar:** a bar whose next bar starts before 10:00 New York time (`open_end: 10`), as in trial 2. That is the last bar of each session, also on an early close.
- **Votes for a fund:** over the last 280 bars (`month: 280`, 40 sessions), the closing bars in which it beat the other fund, less those in which it trailed it. The votes of `SPY` are those of `VNQ` with the sign changed.
- **Bought:** a fund counts as bought once its votes are above 5 (`open: 5`), until they are at or below 0 (`close: 0`). The state also ends when the votes were last above 5 more than 280 bars ago (`hold: 280`).
- **Hold:** each fund that isn't bought, in equal shares. So the book holds both funds in ordinary times, and one of them while the other is bought. Both can't be bought at once.
- **Size:** half of the book (`gross: 0.5`), with the rest in three-month Treasury bills. Both funds lost more than half of their value from 2007 to 2009. So a full book would break the harness's 50% cap on drawdown whether or not the claim is true. Half size changes the Sharpe ratio little.
- **Buffer:** a held share trades only when it is more than a tenth of its size from its target (`buffer: 0.1`), so drift doesn't cost a trade each hour.
- **Benchmark:** the default, the two funds in equal shares.
- The window, both lines and the hold are those of trial 2. No other value was tried.

## The result expected, and what refutes it

Expected: one of the funds is bought in 40% to 80% of the hours, in fewer than 10 spells a year. The fund that is held beats the one that is left, by about 0.5 bp an hour before costs. A Sharpe ratio a little above that of the two funds in equal shares.

Refuted if the Sharpe ratio after costs is at or below that of the two funds in equal shares, or if the fund that was left earned as much as the one that was held.

## The result

The test: `scripts/backtest.py vnq-spy-closing-buying-fade-hourly`, on 38,877 hourly bars from 2004-11-29 to 2026-12-29. Idle cash earned FRED's three-month bill rate. The rule needed a faster read of another ticker's closes in a `band`, which landed first in its own pull request (#4946). That change gives the same values as before.

**Verdict label: rejected.** Three checks failed that decide it, besides the pool check:

- The deflated Sharpe ratio is 0.000 against the level 0.95, over 3 trials.
- StepM does not reject a zero alpha at a family-wise error of 10%.
- After costs and UK tax, the monthly Sharpe ratio over the bills is 0.041 below that of buy and hold (one-sided p = 0.856).

The returns, Sharpe ratios and drawdowns in this table are net of costs and before UK tax. Dividends are net of the tax withheld at source. *Buy and hold* starts with equal shares and lets them drift. *1/N* goes back to equal shares each hour.

| Metric | Strategy | Buy and hold | 1/N |
| --- | ---: | ---: | ---: |
| Total | +272.1% | +454.5% | |
| A year | +6.1% | +8.1% | +7.2% |
| Volatility | 9.5% | 18.4% | |
| Sharpe ratio | +0.48 | +0.41 | +0.36 |
| Max drawdown | −32.0% | −63.9% | −66.3% |

- **Drawdown:** it is half that of the benchmark because the book is half in bills. That is the size, not the signal.
- **Costs:** they summed to 10.5% of capital over 22 years, and took 4% of the Sharpe ratio before costs. The first failure of the family stays mended.
- **Chance:** the harness's exposure null gives p = 0.406.
- **Factors:** the alpha against the five factors and momentum is −0.5% a year, with a standard error of 0.8%.

The other two members of the family were rerun with 3 trials. Both are still `rejected`.

## Where the higher Sharpe ratio came from

I computed this section after the test, with a separate script on the same hourly bars to 2026-12-24. It rebuilt the rule from the text above, and its hourly returns have a correlation of 0.999 with the record's. The figures are total returns before costs. `VNQ` counted as bought in 46% of the hours, and `SPY` in 19%. That is 65% of the hours in 100 spells, or 4.5 a year, all inside what the thesis expected.

The gap is the return of the fund that was held less that of the fund that was left, in basis points an hour:

| Period | Gap | Standard error |
| --- | ---: | ---: |
| All | 0.17 | 0.25 |
| To 2010 | −0.03 | 0.66 |
| 2011 to 2018 | 0.47 | 0.31 |
| From 2019 | −0.02 | 0.38 |
| Without 2008, 2009 and 2020 | 0.03 | 0.22 |

The thesis expected about 0.5. Three things show that the gap is not evidence of the claim:

- **One spell made it.** The 100 spells gained 42 bp each on average, with a standard error of 61 bp, and 51 of them won. The spell from 2008-09-03 to 2008-11-21, in `SPY`, gave 3,947 bp. All the others together gave about 230 bp.
- **Part of the Sharpe ratio is a tilt.** `VNQ` was bought more often than `SPY`, so the rule held less of it: 37% of the invested half on average. `SPY` had the higher Sharpe ratio in these years. Before costs, the rule has a Sharpe ratio of 0.52, equal shares have 0.46, and a fixed 37% and 63% has 0.50. So more than half of the gain needs no signal.
- **Chance does it often.** I moved the pattern of held hours to 2,000 random start points, and 22% of them gave a Sharpe ratio as high.

**The mirror image failed.** While `SPY` counted as bought, `VNQ` trailed it by 0.09 bp an hour, where the claim needs it to lead. Those 41 spells lost 17 bp each on average, with a standard error of 68 bp.

**The closing half-hour itself went the other way.** In the closing bars alone, the fund that was held trailed the one that was left by 0.77 bp (0.55 bp). That is the sign that the family's source would expect, because it finds that the closing pattern repeats. It is far too small to trade.

## Did the thesis hold?

**No, although neither refutation that it stated came true to the letter.** The Sharpe ratio before tax is above that of equal shares, and the fund that was held earned a little more than the one that was left. But the lead is within what chance gives, and it rests on one spell in 2008. In the harness's own test, on monthly returns after UK tax, the rule is behind buy and hold. The stated tests were too weak: they asked only for the sign of the gap, and not for its error. A better thesis would have named the size that chance gives.

**After the source.** The sign came from trial 2, on bars to 2026-12-24. Only 14 bars come after that date, too few to judge. So this result has no out-of-sample part at all.

**For the family.** Three trials now read the closing half-hours of earlier days: with the pattern for half an hour, with it for weeks, and against it for weeks relative to another fund. None passes. The second trial found that `VNQ` earned 0.99 bp an hour less while it was bought, which suggested this trial. Read against `SPY`, `VNQ` trailed by only 0.27 bp an hour while it was bought. I would not try another rule on closing prices here before the funds' own flows are registered.

## What it did without

- **The flow itself.** The source of the mechanism sorts funds by creations and redemptions. The spec lists the daily shares outstanding of both funds under `wanted`.
- **The spread of VNQ.** `registry/tickers/VNQ.yaml` has no quoted spread, so the harness estimates it from hourly ranges, which is probably too high. Costs took only 4% of the Sharpe ratio, so this can't change the verdict.
- **The closing auction.** The last bar's close is the last trade, not always the official close.

## Literature issues

None opened. Both papers have their pages in `docs/literature/`.

## Rerun with a registered spread (2026-12-30, #4951)

This strategy holds `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +6.13% | +6.32% |
| Sharpe ratio, net | +0.485 | +0.503 |
| Maximum drawdown | -32.0% | -31.6% |
| Costs, of capital | 10.5% | 3.3% |
| Deflated Sharpe ratio | 0.000 | 0.000 |

The verdict does not change.
