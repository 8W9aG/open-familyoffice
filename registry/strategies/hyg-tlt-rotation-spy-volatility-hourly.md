## In brief

- **Claim:** High-yield bonds earn their premium while US stocks are calm, and long Treasuries earn the flight to quality while stocks are turbulent and bonds still hedge them.
- **Rule:** Each hour, hold HYG while SPY's volatility over a week is not well above its volatility over a year, else TLT if it moved against SPY over the month, else bills.
- **Result:** Sharpe +0.55 against buy and hold's +0.22 from 2007 to 2026, with a drawdown of 25% against 32%; candidate.

## The claim

High-yield bonds earn their credit premium while US stocks are calm. Long-term Treasuries earn the flight to quality while stocks are turbulent, but only while bonds move against stocks. So a book that holds HYG in calm hours, TLT in turbulent hours with a negative stock-bond correlation, and bills in other turbulent hours earns a higher Sharpe ratio than HYG and TLT bought and held. Its largest drawdown is also smaller.

## Why this test

The draw (`draw-1225174322`) is an explore draw for bonds at the hourly horizon. Its suggested tickers include HYG and TLT. The hourly bond units so far trade an event, an hour of the day, the last move or the fund's own volatility. None of them rotates between credit and duration on the stock market's volatility.

I knew these results before I wrote this thesis, and they make success unlikely:

- `hyg-small-cap-calm` holds HYG while small-company shares are calm, else bills. Its Sharpe ratio was +0.06 against HYG's +0.25.
- `tlt-vix-flight-to-quality` holds TLT while the VIX is high, else bills. Its Sharpe ratio was +0.32 against TLT's +0.15.
- `ief-stock-bond-hedge` holds IEF while its one-year correlation with SPY is negative. Its Sharpe ratio was +0.22 against IEF's +0.18. The one-year window turned about a year late in 2022.
- `commodity-gold-rotation-spy-volatility-hourly` uses the same volatility state on silver, crude oil and gold. Its Sharpe ratio was +0.33 against +0.30.
- `tlt-hyg-risk-parity-hourly` always holds both funds, at equal risk. Its Sharpe ratio was +0.33 against +0.22.

All five are rejected. This unit joins the two halves, so that it seldom waits in bills. It revises none of them, so it names no `family`.

**Hindsight.** I also knew that Treasuries fell with stocks in 2022. The correlation condition has a reason of its own, below, but that year is why I thought of it. `docs/tickers/TLT.md` (`data_through: 2026-12-16`) lists two related ideas: hold TLT only in turbulent conditions, and hold it only while it hedges stocks. The spec's `source` names that report. So no bar of this backtest is out of sample.

## The mechanism

- **Calm.** A high-yield bond pays a spread for the risk of default. The holder is short a put on the company's assets. In calm markets few of these puts are used, and the holder keeps the spread.
- **Turbulent.** When stocks turn volatile, funds with risk limits and funds with redemptions sell credit and buy Treasuries. Volatility clusters, so the selling can last longer than the week that starts it. The rule sells HYG to the holders who still want yield, and buys TLT before the later buyers. The ones who lose are the traders who cut their risk late.
- **The correlation.** Treasuries gain from the flight only when the shock is about growth. When the shock is about inflation or the central bank's rate, stocks and bonds fall together, and TLT is a second risky holding. The sign of the correlation tells which shock is in charge.
- **Hourly bars.** A month holds 147 hourly returns. A daily rule needs about seven months for as many. So hourly bars can show both changes of state much sooner.

## The sources

No paper states this rule. These sources bear on it:

- **Campbell, Sunderam and Viceira (2017)**, `docs/literature/campbell-sunderam-viceira-bonds.md`: the stock-bond covariance moves over time and changes sign. This is also evidence against the thesis: in their model, bonds that hedge stocks earn a lower premium.
- **Harvey et al. (2018)**, `docs/literature/impact-of-volatility-targeting.md`: less exposure in volatile times raises the Sharpe ratio of stocks and credit, but not of bonds.
- **Connolly, Stivers and Sun (2005)**, as `tlt-vix-flight-to-quality` cites its abstract: bond returns are high relative to stock returns on days when implied volatility rises. Issue #1508 asks for its review.

## What the dependency graph says

`docs/tickers/TLT.md` (section 4) says that the latest build has no usable edge into TLT. HYG has no report. The report on its spread, `docs/tickers/BAMLH0A0HYM2.md`, says the same of the spread. This rule uses no edge.

## The exact rule

- **Tickers:** HYG and TLT, on hourly bars from `alpha-vantage-intraday`. The rule reads SPY and never holds it.
- **The volatility signal:** the standard deviation of SPY's last 35 hourly returns (five sessions of 7 bars), over that of its last 1,764 (252 sessions), less 1.
- **Turbulent:** the state starts when the signal is above 0.25. It ends when the signal is at or below 0, or when the last bar above 0.25 is 147 bars (21 sessions) old.
- **The correlation signal:** the correlation of the hourly returns of TLT and SPY over the last 147 bars is negative when the volatility of SPY ÷ TLT is above that of SPY × TLT. `ief-stock-bond-hedge` uses this form, because the grammar has no correlation operator.
- **The book:** HYG at 100% while the state is calm. TLT at 100% while it is turbulent and the correlation is negative. Bills otherwise.
- **Parameters:** `short: 35`, `long: 1764`, `open: 0.25`, `close: 0` and `hold: 147` are those of `commodity-gold-rotation-spy-volatility-hourly`, unchanged. The correlation window is the same month as `hold`. None is fitted, and no other value was tried.
- **Benchmark:** HYG and TLT bought and held.

## The result expected, and what refutes it

Expected: a Sharpe ratio a little above the benchmark's, and a much smaller drawdown, because the rule leaves HYG in 2008 and 2020 and holds little TLT in 2022.

The thesis is refuted if the net Sharpe ratio is at or below the benchmark's, or if the largest drawdown is not smaller. A `rejected` verdict from the harness means that the evidence is too weak to use, even if both hold.

## The result

I ran the spec with `scripts/backtest.py hyg-tlt-rotation-spy-volatility-hourly`, on 34,656 hourly bars from 2007-04-11 to 2026-12-24. The figures come from `backtests/hyg-tlt-rotation-spy-volatility-hourly.json`. The returns are net of costs and before UK tax.

| | This unit | The two bought and held | 1/N, reset each hour |
| --- | ---: | ---: | ---: |
| Return a year | +6.9% | +3.1% | +2.0% |
| Volatility a year | 10.2% | 8.6% | — |
| Sharpe ratio | +0.55 | +0.22 | +0.09 |
| Largest drawdown | 25.2% | 31.7% | 32.2% |

- **Verdict label: candidate.** The deflated Sharpe ratio is 0.993 against the level 0.95, over 1 trial. StepM rejects a zero alpha.
- **It fails the check after costs and tax, so it is not a paper trade.** Its monthly Sharpe ratio over bills is 0.02 below buy and hold's (p = 0.62). Before tax, I measure that gap as 0.08 above. HYG and TLT are not on HMRC's list of reporting funds (`open_familyoffice/offshore_funds/`). So a gain that a switch realises is taxed as income, and a loss does not offset it. Buy and hold makes no such switches.
- **Costs.** They take 6% of the Sharpe ratio before costs.
- **The timing.** In the exposure null, 0.1% of random exposures did at least as well (p = 0.001).
- **After the source.** Only 39 bars follow 2026-12-16. They lost money, but they are too few to mean anything.

**Did the thesis hold?** Yes, by the test that I set: the net Sharpe ratio is higher and the largest drawdown is smaller. That test is before tax. After UK tax, the advantage is gone.

## Checks on the result

The result was better than I expected, so I rebuilt the rule from the raw bars, outside the harness and before costs. These checks came after the result.

- **The rebuild agrees.** Its hourly returns have a correlation of 0.986 with the record's. Its state changed 192 times.
- **The hour of the trade does not matter.** The rebuild returned 8.2% a year when it acted one bar after the signal, 8.3% after two bars and 8.0% after eight. So the result does not rest on a fast fill or a bad bar at the switch. It may also mean that a daily rule would do as well.
- **HYG was out of reach until 2008-04-22.** The rule counts SPY's year of volatility on HYG's own bars, which start in April 2007. Until it had 1,764 of them, the unit held TLT or bills only. So it did not choose to leave HYG in the first year of the credit crisis.

The simple mean returns a year of each fund, by the rebuild's state, show where the result came from. One standard error is in brackets.

| State | Bars | HYG | TLT |
| --- | ---: | ---: | ---: |
| Calm | 26,567 | +7.4% (1.9) | +1.3% (3.4) |
| Turbulent | 8,017 | −1.8% (7.7) | +12.1% (8.3) |
| Turbulent, negative correlation | 6,899 | −2.4% (8.8) | +13.4% (9.0) |
| Turbulent, positive correlation | 1,118 | +1.5% (12.4) | +3.7% (21.6) |

- **The calm half has support.** HYG's mean is almost four standard errors above zero.
- **The turbulent half has little.** TLT's mean is about 1.5 standard errors above zero. Four years, 2008, 2011, 2016 and 2020, gave more than all of the TLT part's net gain.
- **The correlation condition decided little.** It kept the unit in bills for only 3% of bars. In 2022 the correlation was still negative in some turbulent weeks, so the unit held TLT and lost about 8% there. With the loss on HYG, the year cost about 19% before tax.
- **The edge faded.** The Sharpe ratio was +1.14 from 2007 to 2012, against +0.71 for buy and hold. It was +0.65 against +0.50 from 2013 to 2019, and −0.10 against −0.37 from 2020 to 2026. So over the last seven years, the unit earned less than bills.

I would not hold this unit alone. A rule built on this table, such as HYG in calm and bills in turbulence, is a new trial in this unit's family.

## What it had to do without

- **Funds that a UK holder can own without the income charge.** The `wanted` entry in the spec asks for London-listed funds.
- **HYG before 2007.** The sample has one credit crisis, and the rule could not yet hold HYG when it began.
- **Bars at night.** The ETFs trade in the US session only, so the rule sees a shock from the night at the first bar of the day.
- **A correlation operator.** The rule can read the sign of the correlation, not its size.

## Literature issues opened

None. Two of the sources have pages in `docs/literature/`, and #1508 already asks for the third.
