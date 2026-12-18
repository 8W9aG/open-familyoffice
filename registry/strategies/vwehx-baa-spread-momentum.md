# High-yield bonds while the Baa spread is not widening, checked monthly

Draw `draw-1218022143`: an explore draw for a monthly strategy in the bonds market. This thesis was written before any test.

## In brief

- **Claim:** High-yield bonds do better in the months after the Baa credit spread stopped widening than after it widened.
- **Rule:** Each month, hold VWEHX while the Baa spread is at or below its level 21 days earlier, else bills.
- **Result:** Sharpe +0.14 against VWEHX's +0.36 from 1986 to 2026, with a drawdown of 13% against 31%; rejected.

## The claim

At the start of each month, hold the Vanguard High-Yield Corporate Fund (VWEHX) when Moody's Baa corporate bond yield less the 10-year Treasury yield (FRED `BAA10Y`) is at or below its level 21 daily values earlier. Hold three-month Treasury bills otherwise. From 1986 to now, this earns a higher Sharpe ratio than VWEHX bought and held, with a smaller drawdown.

## The mechanism

A credit spread that widens is a fall in the risk-bearing capacity of the investors who hold credit. Gârleanu and Pedersen ([margin-based asset pricing](../../docs/literature/margin-based-asset-pricing.md)) model this: when the shadow cost of capital rises, assets with high margins, such as high-yield bonds, must offer a higher return, so their prices fall first. That cost does not jump back in one day. Funding crises such as 1990, 1998, 2001–2002, 2008, 2020 and 2022 widened spreads for months. So a spread that widened over the last month is a sign that the selling is not finished.

High-yield funds also price their bonds slowly. Their holdings trade rarely, and the net asset value of a fund such as VWEHX follows the market with a lag. So a widening that is already in the Baa spread may not yet be all in the fund's price.

Ilmanen ([Expected Returns](../../docs/literature/expected-returns-ilmanen.md)) says that credit earns its premium by losing in bad times. The rule tries to keep the premium in calm months and to step out while a bad time continues. The investors who lose to it are the holders who must sell high yield late in a widening, such as funds that meet redemptions.

## The sources

- Gârleanu and Pedersen (2011), reviewed in `docs/literature/margin-based-asset-pricing.md`, for the mechanism only. It tests the CDS-bond basis from 2005 to 2009, not a rule on fund returns.
- Ilmanen, *Expected Returns* (2011), reviewed in `docs/literature/expected-returns-ilmanen.md`, for the credit premium as a crash-risk premium.
- `crypto-baa-calm` uses the same gate, weekly, on BTC-USD and ETH-USD. `hyg-baa-wide-easing` uses a one-quarter change of `BAA10Y` with a level test, quarterly, on HYG. No source tests this exact rule on a high-yield fund, so the gate and its 21-day window are the unit's own. No source gives a sample end or a publication date for this rule, so the spec sets no `source`, and the harness has no after-the-source split.

## What the dependency graph says

VWEHX has no ticker report. In the build as of 2020-01-01, the usable edges onto VWEHX are from SPY and IVV (lag 2 days, positive), and from `CPIAUCSL` (lag 3 months, negative). The graph has no usable edge from `BAA10Y` to VWEHX or to HYG. So the thesis uses none of the graph's edges. It does not disagree with them: the SPY edge says that equity falls lead the fund, and spreads widen when equities fall.

## The exact rule

- Ticker: VWEHX. Benchmark: VWEHX bought and held (the default).
- Rebalance: monthly, on daily bars.
- Signal: `series(fred.BAA10Y) <= lag(series(fred.BAA10Y), month)`, with `month: 21`, about one month of daily values. The spread is read as it was known then.
- When the signal holds, hold VWEHX with the whole book. Else hold bills.
- Not tuned: the window is one month, the rebalance period of the rule, and the same as `crypto-baa-calm`'s 20 values within one.

## The result expected, and what refutes it

Expected: a Sharpe ratio above VWEHX's own, and a smaller largest loss, over 1986 to now. The rule should be out of the fund for much of late 1998, 2000–2002, late 2007 to early 2009, March 2020 and 2022.

Refuted: if the net Sharpe ratio is not above VWEHX bought and held, if the largest loss is not smaller, or if the harness gives a `rejected` verdict.

A note on the venue: Vanguard does not let an investor buy a fund within 30 days of a redemption. A monthly rule can come back after 28 to 31 days, so a few re-entries could break that rule. The harness does not model it. The write-up will count them.

## The test

`uv run python scripts/backtest.py vwehx-baa-spread-momentum`, on 2026-12-18. It ran on daily bars from 1986-03-04 to 2026-12-16 (10,277 bars). It is the first trial of its own family. `BAA10Y` starts in 1986, so the test starts there, though VWEHX starts in 1980.

## The result

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.806 over 1 trial, below the level of 0.95. StepM does not reject a zero alpha, and the mean excess over VWEHX after costs and tax is below 0 (−0.000073 a period).

| | The rule, net | VWEHX bought and held |
| --- | --- | --- |
| Return a year | +3.7% | +5.4% |
| Volatility | 2.9% | 4.5% |
| Sharpe ratio | +0.14 | +0.36 |
| Max drawdown | −12.7% | −31.4% |

The rule was in VWEHX for 54% of the time, with a beta of 0.41 to it. It made 105 entries, and a spell in the fund lasted 52 bars on average. Costs took 43% of its Sharpe ratio before costs. Its in-market return was below the fund's on the same bars, and the exposure null puts it at the 11th percentile of random timings with the same exposure (p = 0.89). So the months that it chose to hold were, if anything, worse than random months.

**By span and by cycle.** These are my own computations from the record's daily series and bill rates, not harness checks. They use a simpler Sharpe ratio than the harness, so the full-span values differ from the table above.

| Span | Sharpe, the rule | Sharpe, VWEHX | Drawdown, the rule | Drawdown, VWEHX |
| --- | --- | --- | --- | --- |
| 1986–2026 | +0.17 | +0.48 | −13% | −31% |
| 1986–2006 | −0.03 | +0.40 | −10% | −15% |
| 2010–2026 | +0.32 | +0.67 | −8% | −20% |
| 1989-06 to 1991 | −0.30 | −0.30 | −8% | −15% |
| 1998–2002 | −0.27 | −0.66 | −4% | −11% |
| 2007–2009 | +0.47 | +0.10 | −13% | −31% |
| 2020 | +3.32 | +0.43 | −3% | −20% |
| 2022–2023 | −0.07 | −0.52 | −6% | −14% |

The rule cut the drawdown in every credit cycle, and beat the fund in 1998–2002, 2008, 2020 and 2022. With the bars from 2007-07 to 2009-12 left out, its Sharpe ratio is +0.12 against the fund's +0.52. But in calm years it lost almost all of the premium: from 1986 to 2006 its Sharpe ratio was about zero against the fund's +0.40. A one-month change of the Baa spread is mostly noise. In about half of calm months the spread widens a little, and the rule then misses a month of carry. It often misses the rebound too, because the spread is still above its level a month before.

**Did the thesis hold?** No. The largest loss is smaller, as expected, but the Sharpe ratio is below the fund's and the verdict is `rejected`. A widening spread does mark the bad months in a crisis, but a one-month gate also leaves the fund in too many calm months. The rule pays more for the protection than the protection is worth.

**The 30-day rule.** Of the 104 re-entries, 7 came 28 or 29 days after the exit, inside Vanguard's 30 days, so a real investor could not have made them. The harness does not model this. It would not change the verdict.

## What it had to do without

- **The high-yield spread itself.** `BAMLH0A0HYM2` on FRED has only three years, so the gate reads the Baa spread, which is investment grade. It moves with high yield in a crisis, but more slowly, and it holds more of the level of Treasury yields.
- **A fill on the signal.** VWEHX is an open-end mutual fund that trades once a day at its net asset value, and the harness charges no redemption fee and ignores the 30-day rule.
- **No source.** No source tests this rule, so the harness has no span after a source's date.

## Literature

The thesis cites two sources, Gârleanu and Pedersen (2011) and Ilmanen (2011). `docs/literature/` already reviews both, so no literature issue was opened.
