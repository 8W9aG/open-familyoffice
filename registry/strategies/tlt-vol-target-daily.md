# Long Treasuries at a 10% volatility target, daily

Draw `draw-1219134910`: an explore draw of a daily strategy on bonds. This thesis was written before any test.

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
