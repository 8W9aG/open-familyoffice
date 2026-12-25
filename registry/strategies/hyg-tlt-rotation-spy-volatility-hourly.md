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
