# Long-term Treasuries for a month after equity fear rises

Draw `draw-1203004748`: an explore draw for a monthly strategy in the bond market. This thesis was written before any test.

## In brief

- **Claim:** Long-term Treasuries rise for a month after equity fear rises.
- **Rule:** At the start of each month, hold TLT while the VIX is above its 252-day mean, else bills.
- **Result:** Sharpe +0.12 against TLT's +0.14 from 2002 to 2026, with a drawdown of 39% against 49%; rejected.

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
- Hold TLT when the latest VIX is above that mean. Otherwise: bills. The score is TLT's price, which only marks it as held: with one ticker, it doesn't rank anything.
- The parameters are `window: 252`. It was chosen as one year before the test, and not searched. The comparison is the plain level against its mean, with no threshold, so there is no second parameter.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above TLT's, because TLT's large gains come in stress (2008, early 2020) when VIX is high, and its losses in calm rising-rate years (2013, 2021–2022 before the fear) when VIX is low. The rule holds TLT about 40% of months, because VIX is skewed: it spikes above its mean and spends longer below it.

Refuted if the net Sharpe ratio is at or below TLT's, or the deflated Sharpe ratio is below the harness's level. 2022 is the hard case: VIX was high and Treasuries fell, because inflation, not fear, drove yields. A rule that loses most of its edge there shows that the stock-bond hedge works only when inflation is low.

## The result

**Rejected.** Run on 2002-08-02 to 2026-12-02, 6,123 daily periods with a monthly rebalance, from TLT's first bar. One trial.

| Metric | Strategy, net | TLT bought and held |
| --- | --- | --- |
| Return a year | +2.5% | +2.8% |
| Volatility | 9.9% | 14.2% |
| Sharpe ratio | 0.12 | 0.14 |
| Max drawdown | −38.9% | −48.9% |

- It held TLT 37.6% of the time, close to the 40% expected. Its beta to TLT is 0.48.
- Deflated Sharpe ratio 0.929, below the level of 0.95. StepM doesn't reject zero alpha. Its mean excess over TLT after costs and tax is −0.002% a period. So three of the gating checks fail.
- After the source (split at 2005-12-31, the publication year, 5,262 periods): Sharpe 0.25 against TLT's 0.21, but the mean excess is still below 0. Before it, 861 periods: 0.83 against 0.71. The edge on a risk basis is small on both sides, and there is none on the mean.

**The thesis did not hold.** The rule cut TLT's volatility and its drawdown, as a part-time holding does, but it did not earn more per unit of risk. Year by year it lost TLT's best years when the calm came first: 2014 (+5.2% against +26.7%), 2019 (−1.3% against +13.7%) and 2010 (−3.0% against +8.4%). Those were years of falling yields with low VIX, when the bond rally came from growth and inflation news, not from fear. It gained in some years of rising yields: 2024 (+6.4% against −8.6%), 2018 and 2006. In 2022, the hard case, it lost 18.8% against TLT's 31.5%: high VIX did not protect it when inflation drove yields, as the refutation expected. So VIX above its mean doesn't sort the months of good Treasury returns from the bad: the stock-bond hedge works on the day of the shock, as the source found, but not for the month after it.

## What it did without

- The source's full text: only its abstract could be read, so the rule is an extension of the paper's same-day finding, and its sample end isn't known. The split is at the end of the publication year, 2005.
- Bond implied volatility: the MOVE index, Treasury options' implied volatility, would show fear in the bond market itself, not only in stocks. It is recorded under `wanted`.

## Literature issues opened

- Issue #1508: Connolly, Stivers and Sun (2005).
