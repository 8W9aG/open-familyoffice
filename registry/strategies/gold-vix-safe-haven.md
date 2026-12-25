# Gold safe-haven timing on VIX spikes

Draw `draw-1201223101`: an explore draw for a daily strategy in the commodities market. This thesis is committed before any test.

## In brief

- **Claim:** Gold is a safe haven for a short time when equity fear spikes.
- **Rule:** Each day, hold GLD when the VIX is more than one standard deviation above its 252-day mean, else bills.
- **Result:** Sharpe -0.08 against GLD's +0.50 from 2004 to 2026, with a drawdown of 32% against 46%; rejected.

## The claim

Each trading day, hold `GLD` when the Cboe Volatility Index (`VIXCLS`) is more than one standard deviation above its trailing 252-day mean. Hold three-month Treasury bills otherwise. This rule captures gold's short-lived safe-haven bid during equity stress episodes while sitting in bills during calm markets, producing a higher Sharpe ratio and smaller drawdown than buying and holding `GLD`.

## The mechanism

Baur and Lucey (2010) distinguish a hedge (uncorrelated with stocks on average) from a safe haven (uncorrelated or negatively correlated with stocks during extreme market stress). Across US, UK and German markets they find that gold acts as a safe haven after extreme negative stock shocks, but only for a short window of about 15 trading days.

During sudden equity sell-offs, leveraged investors and risk-constrained funds liquidate equities and rotate capital into perceived stores of value such as gold and Treasury bills. That flight-to-safety flow bids gold up while implied equity volatility spikes. Once volatility normalises, the safe-haven bid fades and investors who buy gold late in the panic or hold through long flat cycles lose to those who step back into bills.

## The sources

- Baur, D. G. and Lucey, B. M. (2010). Is gold a hedge or a safe haven? An analysis of stocks, bonds and gold. *The Financial Review* 45(2), 217–229. <https://doi.org/10.1111/j.1540-6288.2010.00244.x>. Only its citation, RePEc abstract and published summary findings (including the ~15-trading-day safe-haven horizon) were read here. A literature issue will be opened for a full review.
- The 252-day trailing z-score window (one trading year) and the 1-standard-deviation threshold are this thesis's own un-tuned choices. They define equity stress relative to the recent volatility regime so the rule fires during sharp spikes rather than staying permanently on or off across decades.

## The exact rule

- Tickers: `GLD` (SPDR Gold Shares), from Yahoo Finance.
- Datasets: `fred` / `VIXCLS` (Cboe Volatility Index close).
- Horizon: `daily`. The rule acts on each daily bar.
- Parameters: `window: 252`, `threshold: 1`.
- Signal (`score`): `price` (positive constant selection whenever `when` holds).
- Condition (`when`): `zscore(series(fred.VIXCLS), window) > $threshold`.
- Sizing: `weights: equal`, `side: long` (100% `GLD` when the condition holds, 100% three-month Treasury bills otherwise).
- Benchmark: the default, `GLD` bought and held.

## The result expected, and what refutes it

Expected: positive net excess return over Treasury bills on active days, a net Sharpe ratio above `GLD` buy-and-hold, a smaller maximum drawdown than `GLD`, and a mean gross exposure near 10% to 20%.

Refuted if the strategy's net Sharpe ratio is below `GLD` buy-and-hold, if its deflated Sharpe ratio fails the harness's 0.95 threshold, if its mean excess return over the benchmark after costs and tax is at or below zero, or if `GLD` falls rather than rises during VIX spikes (for example, during forced cash liquidations such as 2008 and March 2020).

## The result

The test: `scripts/backtest.py gold-vix-safe-haven`, on Yahoo Finance daily `GLD` bars and FRED `VIXCLS` from 2004-11-19 to 2026-12-01 (5,542 periods). Idle cash earns FRED's three-month bill rate (`DTB3`). Fills pay IBKR US stock costs. The returns are before UK tax.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.822 against the level 0.95, over 1 trial. StepM does not reject zero alpha at a 10% family-wise error rate. The mean excess return over `GLD` buy-and-hold after costs and tax is −0.000378 a period.

| Metric | Strategy, net | Buy and hold (`GLD`) |
| --- | --- | --- |
| Total | +27.9% | +644.9% |
| A year | +1.1% | +9.5% |
| Volatility | 6.9% | 18.3% |
| Sharpe ratio | +0.20 | +0.59 |
| Max drawdown | −27.0% | −45.6% |

Mean gross exposure was 10.6%, and turnover was 3.6% a rebalance. Costs, summed over the 22-year run as a share of capital, were 46.2%. Costs take 61% of the Sharpe ratio before costs, well above Carver's limit of a third.

**The signal before costs.** Across the 5,542-day span, `GLD` averaged +5.36 bps a day on VIX-spike days (n = 906, standard deviation 154.57 bps, t = +1.04, hit rate 52.65%, t = +1.59) versus +4.09 bps a day on calm days (n = 4,636, standard deviation 106.37 bps, t = +2.62, hit rate 53.17%, t = +4.32). Across 141 distinct stress spells (mean length 6.4 days), gross return averaged +30.61 bps a spell (t = +1.31, hit rate 51.77%, t = +0.42).

**The thesis did not hold.** Maximum drawdown fell from −45.6% to −27.0% as expected, and mean exposure sat at 10.6%. Every return expectation failed. Although `GLD` rose slightly faster per day during VIX spikes (+5.36 vs +4.09 bps), its daily volatility jumped by 45% (154.57 vs 106.37 bps), so risk-adjusted return on stress days was weaker than on calm days. Staying in bills almost 90% of the time gave up gold's +9.5%/yr secular drift, while threshold crossings burned 61% of the gross Sharpe in costs and left net Sharpe over bills near zero.

## What it did without

- **The full paper.** We read only the citation, RePEc record and summary findings of Baur and Lucey (2010) before testing. #1079 asks for a full review.
- **Equity return triggers.** Baur and Lucey (2010) test extreme negative equity return quantiles directly rather than a trailing VIX z-score.
- **Hysteresis or holding window.** Rebalancing daily on a single z-score boundary causes repeated entries and exits around 1σ. A fixed 15-day hold or an exit band would cut turnover, and would be a new trial in this family.
- **Portfolio context.** A standalone `GLD`-or-cash rule judges gold against holding gold permanently. Baur and Lucey's safe-haven role mainly matters as a temporary hedge paired with an equity book.

## Literature issues opened

- #1079: Baur & Lucey (2010), *The Financial Review*.
