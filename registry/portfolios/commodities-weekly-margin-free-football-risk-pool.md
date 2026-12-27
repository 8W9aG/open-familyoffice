# Commodity futures, metal ETFs, high-yield bonds and three football rules, at equal past risk

Draw `draw-1227013058`: a revise draw for a weekly portfolio in the sports betting market, on `commodities-daily-four-drawn-rules-shared-pool`. This thesis was written before any test.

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
