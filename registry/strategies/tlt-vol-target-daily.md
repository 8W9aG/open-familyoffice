# Long Treasuries at a 10% volatility target, daily

Draw `draw-1219134910`: an explore draw of a daily strategy on bonds. This thesis was written before any test.

## In brief

- **Claim:** TLT scaled each day to a 10% volatility cuts its largest loss but does not raise its Sharpe ratio by much.
- **Rule:** Each day, hold TLT at the share that gives 10% volatility on 60 days, at most 1, else bills.
- **Result:** Sharpe +0.19 against TLT's +0.14 from 2002 to 2026, with a drawdown of 32% against 49%; rejected.

## Claim

Hold `TLT` each day at the share that gives a 10% volatility a year on its last 60 daily returns, never above 1, and hold three-month Treasury bills with the rest. This cuts the fund's largest loss and its left tail, but it does not raise its Sharpe ratio by much. Harvey et al. (2018) found this for bonds: volatility scaling helps the Sharpe ratio of equities and credit, but not of government bonds.

## Mechanism

- **Why the tail should fall.** The volatility of `TLT` clusters strongly. The autocorrelation of its absolute daily returns is 0.225 at lag 1 and 0.135 at lag 21 (`docs/tickers/TLT.md`, section 4). So a high volatility over the last 60 days forecasts a high volatility in the next days. The rule holds less of the fund in those spells, so its losses there are smaller.
- **Why the Sharpe ratio should not rise.** The Sharpe gain from volatility scaling in equities comes from the leverage effect: volatility rises after losses, and the expected return does not rise with it. Government bonds do not show this asymmetry. In March 2020, `TLT` had 4 of its 10 best days and 4 of its 10 worst. In 2008, it rose 34% while volatility was high. The fund earned most of its return in turbulent conditions (section 4, market conditions). So the rule may hold less of the fund just when its return is highest.
- **Who loses.** If the tail falls, no one loses: the rule only gives up some return in exchange for less risk. The rule is a test of a claim about risk, not a source of profit.
- **The limit of the repo.** The interpreter only scales down (`registry/README.md`, `target_volatility`). With a 10% target and a fund volatility of about 14%, the rule holds about 70% of the fund on an average day, and more in calm spells. It never borrows to hold more than 100%. So the test checks the tail effect fully, and the Sharpe effect only in part.

## Sources

- **Harvey, Hoyle, Korgaonkar, Rattray, Sargaison and Van Hemert (2018), "The Impact of Volatility Targeting"** (`docs/literature/impact-of-volatility-targeting.md`). Their data end in 2017. The review gives no month for the sample end, so the spec gives only the year: `sample_end: 2017`. The article was published in *The Journal of Portfolio Management* 45(1), Fall 2018: `published: 2018`. Their results for bonds: on US bonds 1963–2017 the Sharpe ratio fell from 0.25 to 0.06, and on 10-year Treasury futures 1988–2017 it was 0.64 unscaled and 0.63 scaled. Their target is 10%. Their volatility estimate uses an exponential weight with a 20-day half-life. The repo's estimate is the plain standard deviation of the last `window` returns. A 60-day window has about the same effective length as a 20-day half-life.
- **The quarterly report on `TLT`** (`docs/tickers/TLT.md`, `data_through: 2026-12-16`). It gives the volatility clustering above. This report is a description and not the source of the rule, so the spec does not set its `sample_end`.

## What the dependency graph says

The latest build has no usable edge into `TLT` (`docs/tickers/TLT.md`, section 4). The draw's suggested edges point into `VWEHX` and `HYG`, not `TLT`. This rule reads only the fund's own returns, so it uses no edge.

## The rule

- **Universe:** `TLT`, with bills for the rest.
- **Horizon:** daily. The rule acts at the start of each day, reads the closes to the day before, and fills at the day's close.
- **Size:** min(1, 0.10 / σ₆₀), where σ₆₀ is the annualised standard deviation of the fund's last 60 daily returns (`sizing.target_volatility: 0.10`, `sizing.window: 60`).
- **Buffer:** 0.1. A held weight stays when its target differs from it by at most 10% of its size, so the rule doesn't trade each day for small changes in σ₆₀.
- **Benchmark:** `TLT` bought and held.
- **Parameters:** `window: 60`, `target: 0.10` and `buffer: 0.1`, chosen from the source and fixed before the test. No other value is tried.

## The result expected, and what refutes it

- **Expected:** a Sharpe ratio within about 0.1 of the benchmark's (the harness's records put `TLT` at about +0.12 to +0.15), and a largest loss well below the benchmark's 48%, about 35%. The deflated Sharpe ratio will probably fail, because the Sharpe ratio stays near that of bills. So the expected verdict label is "rejected".
- **Refuted if** the largest loss is not smaller than that of `TLT`, which would show that the volatility clustering doesn't protect the fund. The source's claim on bonds is also refuted if the Sharpe ratio rises by more than 0.1 over that of `TLT`.

## The test

`uv run python scripts/backtest.py tlt-vol-target-daily`, one trial, from 2002-10-25 to 2026-12-18 (6,076 daily bars). The record is `backtests/tlt-vol-target-daily.json`.

| | The rule, net | `TLT` bought and held |
| --- | --- | --- |
| Return a year | +3.1% | +2.7% |
| Volatility | 10.0% | 14.2% |
| Sharpe ratio | +0.19 | +0.14 |
| Sortino ratio | +0.27 | +0.20 |
| Largest loss | 32.5% | 48.9% |

- **Exposure:** the mean share in `TLT` was 78%. The turnover was low: costs took 0.29% of capital over the whole 24 years.
- **Verdict: rejected.** The deflated Sharpe ratio is 0.823 against the level of 0.95, over one trial. StepM doesn't reject a zero alpha. After costs and UK tax, its Sharpe ratio over bills doesn't beat the benchmark's. The look-ahead oracle, the drawdown cap and the position check passed.
- **After the source.** Harvey et al.'s data end in 2017, so the harness splits at 2017-12-31. Before it, the rule scored a Sharpe ratio of +0.60 against +0.52 for `TLT`. After it, +0.01 against −0.10. So the small gain in the Sharpe ratio is the same on both sides of the split, and the rule did not lose more after 2017 than before it.

## Did the thesis hold?

Yes, on both parts.

- **The tail fell.** The largest loss fell from 48.9% to 32.5%, by about a third, as expected. The rule's mean share in `TLT` was 53% in 2022 and 55% in 2023, the years of the loss, against 99% to 100% in the calm years 2005 to 2007. It was also small in 2009 (52%), the fund's other bad year.
- **The Sharpe ratio rose only a little.** It rose by 0.05, less than the 0.1 that would refute Harvey et al.'s finding on bonds. The deflated Sharpe ratio fails, so the gain can't be told from noise. This agrees with their result for 10-year Treasury futures (0.64 against 0.63), not with their result for US bonds from 1963 (0.25 against 0.06). Their fall came mostly from before 1980, which this sample doesn't cover.

So for long Treasuries, a volatility target is a way to cut the tail, not a source of return. That is the paper's advice for assets that are not equities or credit. The rule can be a member of a pool that wants a smaller drawdown from its bond sleeve, but alone it doesn't pass.

## What it did without

- **A plain standard deviation, not an exponential weight.** The interpreter's `target_volatility` reads the standard deviation of the last `window` returns. Harvey et al. used an exponentially weighted estimate with a 20-day half-life. A 60-day window has about the same effective length, but it reacts later to a sudden rise and drops a shock all at once after 60 days.
- **No leverage.** The rule only scales down. Harvey et al. let the position rise above 1 in calm spells. With the repo's cap, the rule held bills with 22% of its capital on average, and could not hold more of `TLT` when its volatility was low.
- **A short sample for bonds.** The fund's data start in 2002, so the test has none of the rising yields of the 1960s and 1970s, where Harvey et al. found the loss in the Sharpe ratio.

No dataset is recorded under `wanted`. A longer daily series of long Treasury returns would test the years before 2002, but the registry's FRED yields (`DGS10`) already give that history, and they price a par bond, not a fund.

## Literature issues

None opened. The rule rests on one source, Harvey et al. (2018), which `docs/literature/impact-of-volatility-targeting.md` already reviews. This was an unattended run, so no new source was searched.
