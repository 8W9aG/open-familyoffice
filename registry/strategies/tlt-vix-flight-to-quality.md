# Long-term Treasuries for a month after equity fear rises

Draw `draw-1203004748`: an explore draw for a monthly strategy in the bond market. This thesis was written before any test.

## The claim

When the stock market's implied volatility is high against its own past year, long-term Treasuries earn more over the next month than in calm months. So at the start of each month, hold TLT, the iShares 20+ year Treasury bond ETF, when the Cboe VIX close (FRED `VIXCLS`) is above its trailing 252-day mean, and three-month bills otherwise. The rule earns more per unit of risk than TLT bought and held.

## The mechanism

High equity uncertainty starts a flight to quality: investors sell risky assets and buy Treasuries, and the stock-bond correlation turns negative. These episodes last for weeks, not for one day, because investors cut risk gradually and margin calls and redemptions come over time. They also bring the central bank closer to cutting rates, which pushes long yields down. So Treasury returns after a rise in fear should be higher than after calm. The ones who lose are investors who hold long bonds through calm months, when the hedge demand fades and yields drift up, and those who sell Treasuries to the hedgers late.

In calm months, by the same mechanism, the hedge demand for Treasuries falls, and the rule holds bills. It does not short TLT.

## The sources

- Connolly, Stivers and Sun (2005), "Stock Market Uncertainty and the Stock-Bond Return Relation", Journal of Financial and Quantitative Analysis 40(1), 161–194, March 2005 (RePEc's citation). Its abstract states that "bond returns tend to be high (low) relative to stock returns during days when implied volatility increases (decreases) substantially", and that there is "a negative relation between the uncertainty measures and the future correlation of stock and bond returns". The data are daily stock and Treasury bond returns. The paper's full text could not be read (Cambridge's page, SSRN, the Atlanta Fed working paper and the NBER copy all refused or were missing). So its sample end isn't stated here, and `published` is the year 2005 only. The paper's findings are on the same day's returns and on the future correlation, not on the future level of bond returns. A month-long hold after high VIX is my extension of them, and it is what this test checks.
- `gold-vix-safe-haven`: an earlier rule that holds gold on a VIX z-score, daily. `tlt-cross-asset-momentum` and `hyg-equity-lead`: other rules that time bonds on the stock market.

## The exact rule

- Ticker traded: TLT. Benchmark: TLT bought and held (`benchmark: TLT`).
- Horizon: monthly. At the start of each month the rule reads the daily bars closed by then.
- Signal: `mean(series(fred.VIXCLS), window)`, the mean of the last `window` VIX values visible, with `window: 252`, about one year of trading days.
- Hold TLT, with `dividends: reinvested` for its price, when the latest VIX is above that mean. Otherwise: bills.
- The parameters are `window: 252`. It was chosen as one year before the test, and not searched. The comparison is the plain level against its mean, with no threshold, so there is no second parameter.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above TLT's, because TLT's large gains come in stress (2008, early 2020) when VIX is high, and its losses in calm rising-rate years (2013, 2021–2022 before the fear) when VIX is low. The rule holds TLT about 40% of months, because VIX is skewed: it spikes above its mean and spends longer below it.

Refuted if the net Sharpe ratio is at or below TLT's, or the deflated Sharpe ratio is below the harness's level. 2022 is the hard case: VIX was high and Treasuries fell, because inflation, not fear, drove yields. A rule that loses most of its edge there shows that the stock-bond hedge works only when inflation is low.
