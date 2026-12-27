# High-yield bonds while the VIX is above realised volatility

Draw `draw-1223225217`: an explore draw for a quarterly strategy in the bonds market. This thesis is committed before any test.

## In brief

- **Claim:** High-yield bonds pay best while options price in more volatility than stocks have just had.
- **Rule:** Each quarter, hold VWEHX while the VIX is above SPY's realised volatility over 21 days, else bills.
- **Result:** Sharpe +0.41 against VWEHX's +0.37 from 1993 to 2026, with a drawdown of 20% against 31%, but a lower return; candidate.

## The claim

At the start of each quarter, hold `VWEHX` (Vanguard High-Yield Corporate Fund) while the VIX is above the volatility that `SPY` realised over the last 21 trading days, and three-month Treasury bills otherwise. From 1993, this earns a higher Sharpe ratio than `VWEHX` bought and held, with a smaller maximum drawdown.

## The mechanism

The variance risk premium is the variance that options on the S&P 500 price in, less the variance that the index then has. Investors who fear a fall pay for options, so the premium is positive on average. Bollerslev, Tauchen and Zhou measure it with what is known on the day: the VIX squared less the variance realised over the last month. They report that a high premium comes before high stock returns, and that the link is strongest over a quarter.

A high-yield bond carries the same risk. Its holder has in effect sold a put on the issuer's assets. So when investors pay well for protection, the holder of high yield should be paid well too:

- **When the premium is positive,** the market pays its sellers of insurance. Those who shed credit risk for fear of a fall lose to the holder.
- **When the premium is negative,** the market has just moved more than options now price in. The seller of insurance is paid too little for the turbulence at hand, and more losses and forced sales may follow. The rule leaves then.

The registry's other `VWEHX` and `HYG` rules read credit spreads, bank lending, the yield curve, inflation, the level of volatility or past returns. None reads the gap between implied and realised volatility.

## The sources

- Bollerslev, T., Tauchen, G. and Zhou, H. (2009). Expected Stock Returns and Variance Risk Premia. *Review of Financial Studies* 22(11). I cite it from memory, because this unattended run reads no web page. The spec's `source` gives its year, 2009. Its sample end was not read, so it isn't stated.
- `docs/literature/variance-risk-premiums.md`, the review of Carr and Wu (2009). It supports the sign of the premium on the S&P 500, from 1996 to 2003. It doesn't test whether the premium predicts returns.

The first source fits a regression on stock returns. The step to high-yield bonds is my extension, and so is the switch at zero. Zero is the natural line, where insurance is fairly priced, and it leaves no threshold to tune.

**Hindsight.** I chose this rule after I read the summaries of the registry's `VWEHX` and `HYG` units, whose results run to December 2026. I also know that realised volatility was extreme in autumn 2008 and March 2020, and that high yield fell on after the first and rebounded after the second. So no span is fully out of sample.

## What the dependency graph says

`VWEHX` has no report in `docs/tickers/`. In the build as of 2020-01-01, `SPY` predicts `VWEHX` at a lag of 2 days with a positive sign. That edge is about returns over days, and this rule reads volatility over a month and acts for a quarter. So the thesis neither agrees nor disagrees with it, and the spec sets no `edges`.

## The exact rule

- Ticker: `VWEHX`, from Yahoo Finance, with its distributions reinvested. Benchmark: `VWEHX` bought and held.
- Read without trading: `SPY`, under `reads`, and FRED's `VIXCLS`, as known then.
- Rebalance: quarterly, on daily bars.
- Condition (`when`): `ratio(series(fred.VIXCLS), volatility(ticker(SPY), window)) > $annual`.
- Parameters: `window: 21` bars, about the month that the VIX covers. `annual: 1587.45` is 100 × √252. It turns a daily standard deviation into the VIX's units, percent a year, so it is a unit and not a threshold. Neither is tuned, and no other value will be tried in this draw.
- Sizing: `weights: equal`, `side: long`: all in `VWEHX` when the condition holds, all in bills otherwise.

The sign of a difference of variances is the sign of the difference of volatilities. So the rule compares volatilities, which needs no squares.

## The result expected, and what refutes it

Expected: the rule holds `VWEHX` for 80% to 95% of the time, with 5 to 25 quarters in bills. It leaves for the last quarter of 2008, which should cut the largest loss. It also leaves for the second quarter of 2020 and misses that rebound. With so few exits, the test has little power, and a modest gain in the Sharpe ratio may not pass the deflated Sharpe ratio.

Refuted if any of these is true:

- The net Sharpe ratio is at or below `VWEHX`'s.
- The maximum drawdown is not smaller than `VWEHX`'s.
- The mean excess return over `VWEHX` after costs is at or below zero.
- The deflated Sharpe ratio is below the harness's 0.95 level.

## The test

`uv run python scripts/backtest.py vwehx-variance-premium`, on 2026-12-24. It ran on daily bars from 1993-04-02 to 2026-12-21 (8,488 periods). Idle cash earns FRED's three-month bill rate (`DTB3`). It is one trial, and the only one of its family.

## The result

**Verdict: `candidate`.** The deflated Sharpe ratio passes, at 0.992 over 1 trial against the level of 0.95. Two checks fail, and they keep it from `paper trade`:

- StepM does not reject a zero alpha at a family-wise error of 10%.
- The mean excess over `VWEHX`, after costs and tax, is −0.000018 a period. The rule's monthly Sharpe ratio is also 0.014 below the fund's (one-sided p = 0.64).

| | The rule, net | VWEHX bought and held |
| --- | --- | --- |
| Total | +361.6% | +398.2% |
| Return a year | +4.6% | +4.9% |
| Volatility | 3.9% | 4.6% |
| Sharpe ratio | +0.41 | +0.37 |
| Max drawdown | −19.7% | −31.4% |

- **Exposure:** it held `VWEHX` for 84% of the time, inside the expected 80% to 95%. It left 17 times, for 22 quarters in all.
- **Timing:** the exposure null puts it at the 60th percentile of random timings with the same exposure (p = 0.40). So its choice of quarters was not clearly better than chance. It doesn't qualify for the shared pool.
- **Costs:** 2% of its Sharpe ratio before costs.
- **Factors:** the alpha after the Fama–French five factors and momentum is +1.5% a year (standard error 0.9%), which is less than two standard errors from zero.
- **After the source:** from 2010, after Bollerslev, Tauchen and Zhou (2009), the harness gives a Sharpe ratio of +0.77 against the fund's +0.74. Before it, +1.10 against +0.79. These split figures don't subtract the bill rate. After the source, the mean excess is below zero.

**By span.** These are my own computations from the record's daily returns, over bills. Their Sharpe ratios are daily ones times √252, so their level differs from the table above. They chose nothing in the rule.

| Span | Sharpe, the rule | Sharpe, VWEHX | Drawdown, the rule | Drawdown, VWEHX |
| --- | --- | --- | --- | --- |
| 1993 to 2005 | +0.49 | +0.41 | −9% | −11% |
| 2006 to 2009 | +0.18 | +0.18 | −14% | −31% |
| 2010 to 2019 | +1.03 | +1.42 | −7% | −9% |
| 2020 to 2026 | +0.28 | 0.00 | −20% | −20% |
| All | +0.54 | +0.51 | −20% | −31% |
| All, without the last quarter of 2008 | +0.55 | +0.64 | | |

**The exits.** The rule beat the fund in 8 of its 17 exits.

- Two exits made most of the gain. In the last quarter of 2008 the fund lost 13.4%, and from January to September 2022 it lost 13.2%. The rule held bills in both.
- The rebounds cost much of it back. The rule missed 14.3% in the second quarter of 2009, 9.2% in the second quarter of 2020 and 7.3% in the first quarter of 2019.
- In February and March 2020 it held the fund through the whole fall, because it acts only once a quarter. That is its 20% drawdown.

**Did the thesis hold?** No. One of the four refutation clauses is met: the mean excess return over `VWEHX` is below zero. The Sharpe ratio, the drawdown and the deflated Sharpe ratio pass, but they are weak support:

- **The higher Sharpe ratio rests on one quarter.** Without the last quarter of 2008, the rule's ratio is below the fund's. I knew before the test that this quarter was turbulent.
- **The deflated Sharpe ratio tests against zero, not against the fund.** A fund that earns a steady credit premium can pass it, and the rule holds that fund for 84% of the time.
- **Realised volatility looks back.** In 2008 and 2022 the fund went on falling after the rule left. In 2009, 2019 and 2020 it recovered. So a negative premium didn't reliably mark the quarters in which credit risk was underpaid.

**This doesn't contradict the source.** The source predicts stock returns from the size of the premium. This test switches one high-yield fund at a premium of zero.

## What it had to do without

- **A total-return bond index.** `VWEHX` is priced at a net asset value that is rounded to the cent and partly stale. The harness warns of runs of equal closes and of 28 suspect moves over the fund's whole history. I did not check each one. `wanted` records the ICE BofA high-yield total-return index.
- **Realised variance from intraday prices.** The rule uses 21 daily closes of `SPY`, without its dividends. An intraday measure would be less noisy, so some exits may come from noise.
- **A fund's real costs.** The harness charges `VWEHX` as a US stock. Vanguard also limits a purchase soon after a redemption, which the harness doesn't model.

## Literature

Issue #4008 asks for a review of Bollerslev, Tauchen and Zhou (2009).

## Note, 2026-12-27: a second trial in the family

`hyg-variance-premium-hourly` revises this rule on `HYG` with hourly bars, and it was rejected. This unit's rerun to 2026-12-24 counts two trials. Its deflated Sharpe ratio is now 0.960, where it was 0.992 over one trial. Its verdict is still `candidate`, and its other figures barely moved.
