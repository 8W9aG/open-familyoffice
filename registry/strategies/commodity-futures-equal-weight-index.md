# Commodity futures, equal-weighted, against bills

## In brief

- **Claim:** An equal-weighted long basket of commodity futures earns more than bills, as Gorton and Rouwenhorst (2006) found to 2004.
- **Rule:** At the start of each month, hold 15 commodity futures long in equal shares, at a gross of 1.
- **Result:** Return +3.5% a year against bills' +2.2% from 1997 to 2026, Sharpe +0.15, with a drawdown of 62%; rejected.

## The claim

An equal-weighted, fully collateralised long basket of commodity futures, rebalanced each month, earns a premium over Treasury bills. Gorton and Rouwenhorst (2006) report this for 1959 to 2004. This unit tests whether the premium is present after their sample, on the 15 commodity futures in the registry.

## The mechanism

Gorton and Rouwenhorst give two reasons for a premium:

- **Insurance to hedgers.** Producers sell futures to hedge their output. Speculators who take the other side require a price below the expected spot price. The long side earns that discount, which is Keynes's normal backwardation.
- **Diversification.** The paper's index is negatively correlated with stocks and bonds at long horizons and positively correlated with inflation. An equal-weighted basket gets a return from rebalancing among assets that are not correlated with each other. A single commodity does not get this return.

The hedgers pay for their insurance. When the curve is in contango, the long side pays the roll to storage holders instead.

## The sources

- **Main source:** Gorton, G. and Rouwenhorst, K. G. (2006), "Facts and fantasies about commodity futures", *Financial Analysts Journal* 62(2), 47–68 (`docs/literature/commodity-futures-facts.md`). Its data ends in 2004. It was published in 2006. The backtest is split at the end of 2004 for the after-the-source check.
- **The follow-up:** Bhardwaj, Gorton and Rouwenhorst (2015), NBER w21243, as the literature page reports it. Their decade after the sample gave 3.67% a year, with a t-statistic of 0.76. So the authors' own evidence after 2004 is weak.
- **The roll:** Mou (2010) (`docs/literature/goldman-roll.md`). An index that rolls on known days pays the price impact of its own roll. This harness rolls Yahoo's continuous series on the provider's day, back-adjusts by ratio, and charges each roll.

## What the dependency graph says

The rule uses no edge. The ticker reports for HO, PL, SB and ZC (data through 2026-12-07 to 2026-12-15) each say that the latest build has no usable edge for that contract. The draw suggested edges to DBE, USO, DBB and SLV. Other units already test each of those edges (`dbe-euro-inflation-month-turn`, `uso-euro-inflation-easing`, `dbb-danish-rate-easing`, `dbb-follows-eza-weekly`, `slv-follows-nasdaq-futures-weekly`). This unit is about the asset class, not about a signal.

## The rule

- **Universe:** the 15 commodity futures in the registry with a positive price over their history: GC, SI, PL, HG, HO, NG, ZC, ZW, ZS, LE, HE, KC, SB, CT and CC. CL is not in the universe, because its front contract closed below zero in April 2020 and a ratio adjustment cannot cross that price. MGC is not in the universe, because it is the same gold as GC.
- **Weights:** at the start of each month, hold each future that has a price, in equal shares, long, at a gross exposure of 1. The collateral earns the bill rate.
- **Benchmark:** cash (DTB3), because the claim is a premium over bills.
- **Parameters:** none. The paper fixes the rule.

## The result expected, and what refutes it

Because of the follow-up's weak decade, I expect a small premium: a Sharpe ratio over bills of about 0.1 to 0.3, and a verdict of rejected after the deflated Sharpe ratio. These results refute the claim:

- the basket's return a year is not above bills' over the full sample, or
- its return is not above bills' after 2004, in the after-the-source check.

If the premium is above bills but the verdict is rejected, the claim is not refuted. The evidence is too weak to trade on.

## The test

`uv run python scripts/backtest.py commodity-futures-equal-weight-index` ran the spec from 1997-11-04 to 2026-12-17, with 7,335 daily bars. The harness adds each future when its series starts, rolls each on Yahoo's day, back-adjusts the series by ratio, and charges each roll. This was one trial.

| Measure | Value |
| --- | ---: |
| Return a year, net | +3.5% |
| Bills' return a year | +2.2% |
| Volatility | 14.6% |
| Sharpe ratio, net | +0.15 |
| Maximum drawdown | 61.6% |
| Deflated Sharpe ratio | 0.80, against the level 0.95 |
| Beta to the market | +0.16 |
| Mean gross exposure | 99.9% |

The verdict is **rejected**. Three checks failed: the deflated Sharpe ratio (0.80 against 0.95), StepM, and the maximum drawdown (61.6%, over the cap of 50%). The excess after costs and tax passed.

**After the source.** The backtest is split at 2004-12-31, the end of the paper's data. Before the split, from 1997 to 2004, the Sharpe ratio was +0.49. After the split, over 5,532 bars, it was +0.23. The mean excess over bills fell from +0.019% to +0.006% a bar. The premium stayed above bills after the source, but it was about a third of its size before.

## Did the thesis hold?

The thesis is not refuted. Its return was above bills' over the full sample and after 2004. But the premium is too small and too noisy to trade. A deflated Sharpe ratio of 0.80 from one trial means that a premium of zero is still likely. A drawdown of 62% is more than this repo accepts. The result agrees with the authors' follow-up, which found 3.67% a year with a t-statistic of 0.76 in the decade after their sample. This unit does not separate the roll cost from the spot return, so it cannot say why the premium fell.

The beta to the market of +0.16 agrees with the paper's low correlation with stocks. So the basket can be useful as a part of a portfolio, but not as a strategy on its own. `futures-risk-parity-broad-commodities` tests that use, with weights inverse to volatility.

## What it had to do without

- **Yahoo's continuous front-month series.** These roll on the provider's day, near expiry, not on the index's days. The harness charges an estimate of the spread at each roll. The data-quality and bad-tick checks flagged many bars in these series. They gave warnings only, and the verdict did not change.
- **A short history before the split.** The series start in 1997 or later, so only seven years come before the paper's sample end. The paper's own sample starts in 1959.
- **No deferred contracts.** The paper's index holds the nearest contract. A basket that holds deferred contracts pays less roll in contango. With only the front month, the unit cannot test this.

## Literature issues

None. `docs/literature/commodity-futures-facts.md` reviews the main source, and `docs/literature/goldman-roll.md` reviews the source on the roll. This run was unattended, so it read no new sources.
