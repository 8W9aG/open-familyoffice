## In brief

- **Claim:** Commodity futures earn more than bills while US monetary policy is restrictive.
- **Rule:** Each quarter, hold eight CME commodity futures in equal shares while the fed funds rate is more than 0.125 points above its value a year earlier, else bills.
- **Result:** Sharpe +0.15 against the eight futures' +0.25 from 2000 to 2026, with a drawdown of 14% against 55%; rejected.

## The claim

Commodity futures earn more than bills while US monetary policy is restrictive, and little or nothing more while it is expansive. At the start of each quarter, hold eight CME Group commodity futures (`CL`, `ZC`, `ZW`, `ZS`, `LE`, `GC`, `SI`, `HG`) in equal shares while the effective federal funds rate (`fred/FEDFUNDS`) is more than 0.125 percentage points above its value twelve months earlier. Hold bills in other quarters. This should give a higher Sharpe ratio and a smaller drawdown than holding the eight futures all the time.

## The mechanism

- The Fed increases its rate late in an expansion, when demand for raw materials is high, inventories are low and inflation is rising. Low inventories make spot prices rise and the futures curve backwardated, so a long futures position earns both a spot gain and a positive roll.
- The Fed cuts its rate when the economy slows or is in recession. Then demand for raw materials falls, inventories rise, spot prices fall and the curve moves to contango, so a long futures position loses on both.
- Who loses: producers who hedge by selling futures pay the risk premium when inventories are low and the premium is high. Investors who hold a commodity index through every cycle hold it also in the easing cycles, when it loses.
- The rule uses no forecast. It only follows a cycle that has started. So it can lose at a turn: it is in commodities after the last increase, when a slowdown starts, and it is in bills at the start of a new cycle of increases.

## The sources

- Jensen, G. R., Johnson, R. R. and Mercer, J. M. (2000). Efficient use of commodity futures in diversified portfolios. *Journal of Futures Markets* 20(5), 489–506. Crossref gives the issue as May 2000. The publisher's page refused automated reading (HTTP 403), so only the bibliographic record was read here, not the paper. The paper's rule and finding, as later work cites them, are these: it classifies each month as expansive or restrictive from the direction of the Fed's last discount-rate change, and commodity futures add much more to a stock and bond portfolio in restrictive months than in expansive months. This summary is not checked against the paper's text. Its sample end could not be read, so it is not given. The published date is given as the year 2000.
- Jensen, G. R., Mercer, J. M. and Johnson, R. R. (1996). Business conditions, monetary policy, and expected security returns. *Journal of Financial Economics* 40(2), 213–237. It defines the monetary environments. `agg-easing-cycle` tests the same classification on bonds.
- Gorton, G. and Rouwenhorst, K. G. (2006). Facts and fantasies about commodity futures ([review](../../docs/literature/commodity-futures-facts.md)). It gives the long-run premium of an equal-weighted commodity futures index and its positive correlation with inflation.
- The Fed's discount rate isn't a registered series. The effective federal funds rate (`FEDFUNDS`, monthly) is registered, and it moves with the policy rate. A rise of more than 0.125 points (half of a usual 0.25-point step) over twelve months stands in for the paper's "last change was an increase". The threshold keeps the small moves of the rate at the zero lower bound (2009 to 2015, 2020 to 2021) from counting as a tightening.

## The exact rule

- Tickers: `CL`, `ZC`, `ZW`, `ZS`, `LE`, `GC`, `SI`, `HG`, Yahoo Finance's continuous front months.
- Dataset: `fred` / `FEDFUNDS`, read as known at each bar.
- Horizon: `quarterly`.
- Parameters: `year: 12` (twelve monthly values), `step: 0.125` (percentage points).
- Condition: `difference(series(fred.FEDFUNDS), lag(series(fred.FEDFUNDS), year)) > $step`.
- Sizing: `weights: equal`, `side: long`. One eighth in each future when the condition holds, else bills.
- Benchmark: the default, 1/N of the eight futures bought and held.

This is one trial, with the parameters above set before any test.

## The result expected, and what refutes it

Expected: a higher net Sharpe ratio than the eight futures bought and held, and a smaller maximum drawdown, because the rule holds bills in the easing cycles of 2001, 2008 and 2020. Yahoo's futures start in about 2000, so the sample has about 100 quarters and about four rate cycles. The deflated Sharpe ratio may fail only because of that.

Refuted if the net Sharpe ratio is not above the benchmark's, or if the basket's mean quarterly return in the quarters that the rule holds it is not above its mean in the other quarters.

## The result

The harness ran the spec from October 2000 to December 2026 (`backtests/commodity-futures-restrictive-policy.json`), with costs taken off, before UK tax. The verdict is **rejected**.

| | The rule | The eight futures bought and held |
| --- | --- | --- |
| Return a year, net | +2.6% | +2.6% |
| Volatility | 8.0% | 18.5% |
| Sharpe ratio | +0.12 | +0.13 |
| Maximum drawdown | −16.6% | −63.9% |

- It held the futures 36% of the time. Costs took 59% of its Sharpe ratio before costs. Its beta to the benchmark is 0.20.
- The deflated Sharpe ratio is 0.735, against the level of 0.95, over 1 trial. StepM doesn't reject a zero alpha. Its mean excess over the benchmark after costs and tax is negative (−0.000023 a day). These checks make the verdict.

**Did the thesis hold?** No, on its first test, and yes on its second.

- Its net Sharpe ratio (+0.12) is not above the benchmark's (+0.13). So the first refutation test refutes it. It earned the same return a year with less than half of the volatility and a quarter of the drawdown, but the harness counts Sharpe and excess, not drawdown.
- From the record's daily series, the basket's mean quarterly return was +1.56% in the 38 quarters that the rule held it, and +0.74% in the 67 other quarters. So the second refutation test does not refute it. The difference is small against a quarterly standard deviation of about 9%.
- The rule is slow at turns. A twelve-month change in a monthly rate that is published after its month first counts an increase months after the first step. It held bills in the first half of 2022, when commodities rose most, because the latest `FEDFUNDS` known on 1 April 2022 (February's) was not yet 0.125 points above its value a year before. It held the futures to the end of 2019 and of 2024, after the cuts had started.

**After the source.** The source's date is the year 2000, so only 62 days of the test are before the split. After it, the rule's Sharpe ratio is +0.38 against the benchmark's +0.24, but its mean excess is negative (−0.000056 a day). The higher Sharpe ratio comes from lower volatility, not from a higher return.

## What it did without

- **A proxy for the policy rate.** The paper reads the direction of the Fed's last discount-rate change. The rule reads a twelve-month change in the monthly effective funds rate. That change is late at each turn, and a threshold was needed to ignore the zero lower bound. The Fed's daily target range would date each change exactly. It is recorded under `wanted`.
- **Unadjusted front months.** Yahoo's continuous series join one contract to the next with no adjustment, so each roll is a price jump that no one could trade (#464). For the grains and live cattle these jumps are large, and they add noise to both the rule and the benchmark.
- **A short sample.** Yahoo's futures start in 2000, so the test has about 105 quarters and four tightening cycles (2004 to 2006, 2015 to 2018, 2022 to 2023, and the end of the 2000 cycle).

## Literature issues opened

- Jensen, Johnson and Mercer (2000), the source of this unit, #1957.
