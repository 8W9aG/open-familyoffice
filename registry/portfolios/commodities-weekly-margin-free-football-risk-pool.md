# Commodity futures, metal ETFs, high-yield bonds and three football rules, at equal past risk

Draw `draw-1227013058`: a revise draw for a weekly portfolio in the sports betting market, on `commodities-daily-four-drawn-rules-shared-pool`. This thesis was written before any test.

## In brief

- **Claim:** With three football rules at the best recorded price and equal past risk, the pool's Sharpe ratio over bills is above +0.50.
- **Rule:** Hold three price rules and three margin-free football rules in one shared pool, each at 2% a year over its past volatility.
- **Result:** Sharpe +0.58 and +5.4% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 12%; rejected.

## What failed in the parent

`commodities-daily-four-drawn-rules-shared-pool` has the verdict "paper trade", with a Sharpe ratio over bills of +0.83. [Its paper](../../papers/commodities-daily-four-drawn-rules-shared-pool/README.md) found three faults that the verdict does not show:

1. **One engine.** `football-odds-dispersion-named-books` carries 84% of the risk and gives 94% of the return over bills. A cap on capital is not a cap on risk, because a bet that loses costs its whole stake.
2. **Prices that may not have been on offer.** 553 of that rule's 856 bets are at a price above the market's maximum price in the same file. With each bet cut to the maximum, the pool's Sharpe ratio falls to about +0.50.
3. **An engine that is close to idle.** The rule placed almost no bets after 2023, because the files name fewer bookmakers.

The parent also acts daily, because that football rule does. This draw is weekly.

## The revision

Two parts change, one for each kind of fault:

- **The football member (faults 2 and 3).** The three margin-free favourite–longshot rules of `football-flb-margin-free-equal` replace it. They bet at the best price that the file records, and they don't need the name of the bookmaker. They bet on separate leagues, and they still bet in the 2025/26 season.
- **The sizes (fault 1).** Each member gets the same target volatility, read from its own past only, in place of the same cap on capital.

The three price members stay, although each is rejected alone. To drop them now would be a choice by their results, and the pool would then be `football-flb-margin-free-equal` at other sizes.

## The claim

With three football rules at the best recorded price, and with equal past risk for each of the six members, the pool has a Sharpe ratio over bills above +0.50 a year. No member carries more than a third of its risk.

The level of +0.50 is what is left of the parent when its bets are cut to the market's maximum price.

## The mechanism

- **The football rules.** Bettors overpay for longshots, so favourites are priced too long in some leagues (Angelini and De Angelis, 2019). A curve fitted on earlier matches finds the prices that are longer than the record supports. Bookmakers with generous prices lose, and so do bettors on longshots, who pay the margin.
- **The price members.** Producers pay to hedge commodities while policy is tight. Holders of HYG earn the credit premium. Sellers who must sell metals after a sharp fall pay the buyer.
- **The sizes.** The six results have almost no common cause. When the members have equal risk and no correlation, the pool's Sharpe ratio is the sum of theirs over the square root of six. Volatility persists, so a size from the past is close to the size that the later risk needs.

The counter-claim is strong. A size makes no edge. The three price members had a joint Sharpe ratio of about +0.15, and equal risk gives them half of the pool.

## The sources

- Angelini and De Angelis (2019), reviewed in `docs/literature/football-betting-efficiency.md`. Its data end in February 2017. The three football members' specs split their own records there.
- Maillard, Roncalli and Teïletche (2010), reviewed in `docs/literature/equal-risk-contribution.md`: with equal correlations, equal risk is the inverse of volatility.
- The rule for sizes from the past is that of `eight-sources-past-risk` (#3668), with its target of 2% a year and its warm-up of 365 days. No other value is run.
- The price members' sources are in their own specs: Jensen, Johnson and Mercer (2000) (#1957), Kang, Rouwenhorst and Tang (2020) (#1107) and Kwan (1996) (#1483).

No source tests this combination. A portfolio spec has no `source`, so there is no `after the source` split.

## What the dependency graph says

Nothing that the rule uses. Section 4 of `docs/tickers/GLD.md` reports no usable edge into `GLD`. `HYG` has no ticker report. The football leagues have match rows and no daily bars, so the graph has no edge into them. The thesis uses no edge.

## The exact rule

- **Members:** `commodity-futures-restrictive-policy` (quarterly), `football-flb-calibration-margin-free` (quarterly), `football-flb-calibration-margin-free-england` (quarterly), `football-flb-calibration-portugal` (quarterly), `hyg-equity-stale-exit` (weekly) and `metals-etf-weekly-shock-uptrend` (weekly). The finest is weekly.
- **Weighting:** `shared_pool`, with a budget of 1 and no gates.
- **Sizes:** 2% a year over the volatility of the member's daily returns over bills so far. The size is 0 until 365 days after the first position. A new size takes effect when it is more than 5% away from the size in use.
- **Benchmark:** cash, the three-month bill rate.

## Hindsight

- **The members were chosen with their results known.** The price members' and football rules' records were read before this thesis. So the spec sets `chosen_by_results: 2026-12-27`, and the verdict can't be better than "candidate" today (#4253).
- **The trials.** A portfolio can't name its family (#1554). The spec's `search` states four trials instead: `commodities-daily-four-drawn-rules-minvar`, its shared pool, `football-flb-margin-free-equal` and this one. Its variance is that of the three earlier Sharpe ratios.

## The result expected, and what refutes it

Expected: a Sharpe ratio over bills near +0.55, a volatility near 5% a year, and a drawdown near 10%. The members' own ratios are +0.15, +0.15, +0.25, +0.81, +0.17 and −0.12, and their sum over the square root of six is +0.58. With four trials, I expect the deflated Sharpe ratio to be under 0.95, and the verdict to be "rejected".

Refuted if the Sharpe ratio over bills is at or below +0.50, or if one member has more than a third of the risk. I also compare the pool with `football-flb-calibration-portugal` alone on the same calendar, and I expect the pool to be behind it. That comparison is a reading and not part of the claim. The rules don't change after the test, whatever the result.

## The result

The test: `scripts/backtest_portfolios.py --betting commodities-weekly-margin-free-football-risk-pool`, one run, through the mixed-portfolio harness. The store was a private folder, with the price series refreshed from the Modal Volume and the football match tables staged on 6 and 13 December 2026. The calendar has 11,836 periods from 2000-10-03 to 2026-12-24, about 451 a year. The pool placed 7,806 bets and 838 trades.

**Verdict label: rejected. The claim held all the same.** The Sharpe ratio over bills is +0.58, above the level of +0.50. The largest share of the risk is 26.6%, under a third. The pool fails the verdict on the deflated Sharpe ratio, which is 0.910 against the level 0.95 over four trials.

The returns, Sharpe ratios and drawdowns are net of costs and before UK tax. The parent's figures are from its own record, which ends on 2026-12-18.

| Metric | This pool | The parent | Bills |
| --- | ---: | ---: | ---: |
| Return a year | +5.4% | +9.5% | +1.9% |
| Volatility a year | 6.0% | 8.9% | 0.1% |
| Sharpe ratio over bills | +0.58 | +0.83 | |
| Maximum drawdown | 12.4% | 17.8% | 0.0% |
| Largest share of the risk | 26.6% | 84% | |
| Deflated Sharpe ratio | 0.910, over 4 trials | 1.000, over 1 trial | |

Each member's sleeve alone, on the pool's calendar:

| Member | A year | Volatility | Sharpe over bills | Max drawdown | Share of the pool's risk |
| --- | ---: | ---: | ---: | ---: | ---: |
| `football-flb-calibration-portugal` | +5.6% | 5.1% | +0.74 | 12.1% | 26.6% |
| `football-flb-calibration-margin-free` | +2.9% | 10.7% | +0.14 | 34.5% | 26.1% |
| `football-flb-calibration-margin-free-england` | +3.2% | 5.9% | +0.25 | 32.4% | 18.9% |
| `commodity-futures-restrictive-policy` | +2.8% | 7.7% | +0.15 | 14.0% | 13.3% |
| `metals-etf-weekly-shock-uptrend` | +0.9% | 7.1% | −0.10 | 37.3% | 10.1% |
| `hyg-equity-stale-exit` | +2.8% | 8.9% | +0.15 | 38.7% | 5.4% |

- **Equal risk removed the single engine.** No member has more than 27% of the risk. The shares are not equal, because a member's risk starts only after its warm-up and depends on when it is in the market. The daily excess returns of the sleeves are almost uncorrelated: no pair is above 0.07.
- **The pool never ran out of capital.** It scaled down no request, and its mean gross exposure is 22.7%.
- **The price members still add nothing.** I rebuilt the sizes from the record's daily returns, as an approximation whose correlation with the pool is 0.97. In it, the three price members together have a Sharpe ratio of +0.13 over the full run and −0.02 from March 2017. The three football rules at the same sizes have +0.62 without them.
- **The pool is behind its best member.** The Portuguese rule alone has +0.74 on this calendar. By day, the pool's ratio is lower by 0.15. The 95% interval is −0.51 to +0.24, from a paired block bootstrap with blocks of 63 days, so the test can't tell the two apart.
- **It is behind the parent too,** by 0.26 by day, with an interval of −0.72 to +0.23. The parent's figure rests on prices that may not have been on offer.
- **It held after the football source's data end.** The Sharpe ratio is +0.59 to February 2017 and +0.60 after it. From August 2019 it is +0.48.
- **The worst fall** ran from August 2008 to May 2009.

**Other checks.** The look-ahead oracle, StepM, the drawdown and the position checks pass. After UK tax, the monthly Sharpe ratio beats that of bills by 0.154, with a one-sided p-value of 0.003. The member selection check fails, as the thesis said, because no period ends after the choice. Each football rule forecasts worse than the closing odds. Only the English rule beats the closing line, by 1.5% on average.

**The expectations.** I expected a ratio near +0.55, a drawdown near 10%, a deflated Sharpe ratio under 0.95 and the verdict "rejected". Each was close. The volatility is 6.0% and not 5%.

**How much the trial count matters.** With one trial, the probability that the Sharpe ratio is above 0 is 0.998. So the rejection comes from the four trials, and their count is my statement and not the harness's. I set the count before the test. The search that made the members is longer still: `football-flb-calibration` is a family with many trials of its own.

## What it did without

- **Portfolio families (#1554).** The `search` block carries the trials here, with the three earlier Sharpe ratios typed by hand.
- **Offered prices.** The best recorded price has no time and no size. It can be a stale quote, and bookmakers limit accounts that win. The football members' `wanted` entries ask for Betfair Exchange's executable odds.
- **A pool that can go live.** A pool with `risks` can't be paper traded yet (#3754).
- **Free moves of money.** The harness moves capital between a broker and a bookmaker at once and at no cost.

## Literature

No new literature issue was opened. Angelini and De Angelis (2019) and Maillard, Roncalli and Teïletche (2010) are reviewed in `docs/literature/`. The price members' sources are #1957, #1107 and #1483.

## Rerun with a registered spread (2026-12-27, #4485)

This portfolio holds, through its members, `DBB`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 5 bp. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +5.39% | +5.41% |
| Sharpe ratio, net | +0.577 | +0.581 |
| Maximum drawdown | -12.4% | -12.4% |
| Deflated Sharpe ratio | 0.910 | 0.913 |

The verdict does not change.
