---
ticker: SHEL
written: 2026-12-24T09:30:00Z
quarter: 2026Q4
data_through: 2026-12-23
driver: ""
summary: >-
  The NYSE American Depositary Share representing two ordinary shares of Shell plc, the
  London-domiciled integrated oil, refining, and liquefied natural gas major. Across 42.8
  years of Yahoo Finance bars (1984 to 2026), dividends drove most total wealth, while
  pre-1994 vendor splice artifacts inflate full-sample volatility to 47.58% versus 28.13%
  over the clean 1995 to 2026 record.
sources:
  - "Registry dataset yahoo-finance, series SHEL (daily bars, 1984-03-12 to 2026-12-23), and series XOM, CVX, COP, OXY, EWU, LNG, USO, SPY, TLT, AGG, GLD, and BTC-USD"
  - "Registry dataset fred, series DCOILWTICO, GASREGW, DEXUSUK, DTWEXBGS, VIXCLS, and T10Y2Y"
  - "Registry dataset macro-calendar, series wpsr.crude (EIA Weekly Petroleum Status Report)"
  - https://www.sec.gov/edgar/browse/?CIK=0001306965
  - https://www.shell.com/investors.html
  - "Froot, K. A., & Dabora, E. M. (1999). How are stock prices affected by the location of trade? Journal of Financial Economics, 53(2), 189-216."
  - "Bolton, P., & Kacperczyk, M. (2023). Global Pricing of Carbon-Transition Risk. Journal of Finance, 78(6), 3677-3754."
  - "Gagnon, L., & Karolyi, G. A. (2010). Multi-market trading and arbitrage. Journal of Financial Economics, 97(1), 53-80."
  - "Ilhan, E., Sautner, Z., & Vilkov, G. (2021). Carbon Tail Risk. Review of Financial Studies, 34(3), 1540-1571."
  - "Driesprong, G., Jacobsen, B., & Maat, B. (2008). Striking oil: Another puzzle? Journal of Financial Economics, 89(2), 307-327."
  - "Gorton, G. B., Hayashi, F., & Rouwenhorst, K. G. (2013). The fundamentals of commodity futures returns. Review of Finance, 17(1), 35-105."
  - "Moskowitz, T. J., & Grinblatt, M. (1999). Do industries explain momentum? Journal of Finance, 54(4), 1249-1290."
  - "Moskowitz, T. J., Ooi, Y. H., & Pedersen, L. H. (2012). Time series momentum. Journal of Financial Economics, 104(2), 228-250."
  - "Moreira, A., & Muir, T. (2017). Volatility-managed portfolios. Journal of Finance, 72(4), 1611-1644."
  - "Lehmann, B. N. (1990). Fads, martingales, and market efficiency. Quarterly Journal of Economics, 105(1), 1-28."
---

## 1. What it is

`SHEL` is the NYSE-listed American Depositary Share representing two ordinary shares of Shell plc (`registry/tickers/SHEL.yaml`). JPMorgan Chase Bank, N.A. administers the depositary facility (Shell investor disclosures, 2022–2026). Shell plc operates from London as a global integrated energy company across Upstream, Integrated Gas, Marketing, and Chemicals and Products.

**Corporate simplification and dividend structure.** In January 2022, Royal Dutch Shell plc unified its legacy Class A and Class B shares into a single line of ordinary shares. The company renamed itself Shell plc and moved its tax residence from the Netherlands to the United Kingdom (Shell plc releases, 2022). Moving tax residence to the United Kingdom removed the 15% Dutch dividend withholding tax on former Class A shares. Under UK law, Shell dividends carry zero UK withholding tax for ADR holders.

**Business mix and capital allocation.** Shell is the world's largest liquefied natural gas trader and runs major deepwater upstream and refining operations. In September 2026, Shell completed its $16.5 billion enterprise-value acquisition of Canadian Montney producer ARC Resources (Shell plc, 2026). That deal added roughly 370,000 barrels of oil equivalent per day to supply LNG Canada. Management targets returning 40% to 50% of operating cash flow through progressive dividends and quarterly share buybacks. Dividends drive most long-run wealth: from 1984-03-12 to 2026-12-23, `Close` rose 32.16-fold while dividend-adjusted `Adj Close` rose 266.26-fold.

**Trading, costs, and tax.** `SHEL` trades on the NYSE from 09:30 to 16:00 Eastern with typical daily volume of 3 to 9 million shares. `registry/tickers/SHEL.yaml` uses the backtester's default equity cost model. UK and US investors face capital gains and dividend income rules modeled in `open_familyoffice/costs/tax.py`.

## 2. Who runs it

**Chief Executive Officer: Wael Sawan.** Sawan took office on January 1, 2023, succeeding Ben van Beurden after an internal promotion (Shell plc, 2023). He joined Shell in 1997 as an engineer in Oman and led Shell Qatar, Deep Water, Upstream, and Integrated Gas before becoming CEO. Under Sawan, Shell prioritized capital discipline, share buybacks, LNG expansion, and divestment of lower-return renewable assets.

**Chief Financial Officer: Sinead Gorman.** Gorman took office on April 1, 2022, succeeding Jessica Uhl after an internal promotion (Shell plc, 2022). She joined Shell in 1999 and previously served as Executive Vice President of Finance for Global Upstream. She oversees Shell's 40% to 50% operating cash-flow distribution framework and $23 billion to $25 billion annual cash capital budget.

**Chair of the Board: Sir Andrew Mackenzie.** Mackenzie joined the board on October 1, 2020, and became Chair on May 18, 2021, succeeding Chad Holliday (Shell plc, 2021). He previously spent 22 years at BP, led industrial minerals at Rio Tinto, and served as CEO of BHP from 2013 to 2019. At Shell's May 2026 Annual General Meeting, shareholders re-appointed Mackenzie, Sawan, and Gorman.

**Insider trades and governance.** Shell plc is a UK foreign private issuer (SEC CIK `1306965`) that files Form 20-F and Form 6-K reports rather than domestic 10-K filings. Directors report share dealings under UK Market Abuse Regulation PDMR notices rather than Section 16 Form 4 filings. Consequently, `sec-insiders` holds no historical Form 4 record for these officers. **Hindsight.** Past restructuring, acquisitions, and leadership records describe history and never establish a trading edge.

## 3. The data

`registry/tickers/SHEL.yaml` registers `SHEL` across four datasets:

- `yahoo-finance` (`SHEL`): 10,781 daily OHLCV and dividend-adjusted bars from 1984-03-12 to 2026-12-23, with zero gaps above 7 days (longest 7 days, 2001-09-10 to 2001-09-17).
- `sec-edgar` (`1306965`), `sec-xbrl` (`1306965`), and `sec-insiders` (`1306965`): registered under Shell plc's SEC CIK, though IFRS foreign private issuer filings limit US-GAAP XBRL and Form 4 coverage.

**Data faults and gaps.**

- **Pre-1994 Yahoo Finance splice defect:** Between 1984-03-12 and 1993-12-01, Yahoo Finance's legacy `SHEL` series contains 74 sessions with daily moves above 15%. Those outliers include an exact +100.00% jump on 1989-01-18 and repeated −15% to −33% drops on the first business day of the month. That defect inflates 1984–1994 annualized volatility to 81.24% (versus 28.13% over 1995–2026), kurtosis to 141.83 (versus 14.11), and lag-21 autocorrelation to +0.119 (versus −0.001).
- **Dividend adjustment assumption:** Yahoo Finance `Adj Close` assumes immediate dividend reinvestment at zero withholding tax, which omits pre-2022 Dutch withholding on former Class A shares.
- **Missing data (`wanted`):** Point-in-time IFRS Form 20-F financials, Brent crude (`BZ=F`), and European TTF gas prices are absent. London ordinary closes (`SHEL.L`) and single-name option skew (`SlopeD`) are also absent.

## 4. How it behaves

From `scripts/ticker_profile.py SHEL` (`1984-03-12` to `2026-12-23`, 10,781 bars, 10,780 returns):

- **Return and risk:** Full-sample annual total return is 13.90% at 47.58% annual volatility (Sharpe over DTB3 of 0.43 ± 0.15). Over the clean 1995–2026 era (8,048 returns), `SHEL` compounded at +8.84%/yr with 28.13% annual volatility.
- **Drawdown and regimes:** The largest loss was 67.23% from 2018-05-21 to 2020-03-18 during the pandemic oil collapse, recovering in 811 trading days. Across modern eras, `SHEL` returned +11.51%/yr in 1995–2004 (26.62% vol) and +6.83%/yr in 2005–2014 (27.59% vol). It returned −0.29%/yr in 2015–2021 (32.89% vol) and +21.46%/yr in 2022–2026 (24.70% vol).
- **Distribution and tails:** Full-sample skew is +3.17 and kurtosis is 141.83 because of pre-1994 vendor artifacts. Hill tail exponents sit at 1.61 ± 0.07 lower and 1.73 ± 0.07 upper. Over clean 1995–2026 data, skew is −0.06 and kurtosis is 14.11. Genuine crisis moves hit on 2020-03-09 (−17.2%), 2020-03-16 (−15.8%), 2020-03-18 (−15.7%), 2008-10-13 (+17.0%), and 2020-03-24 (+19.7%).
- **Autocorrelation:** Full-sample lag-1 raw autocorrelation is −0.080 and lag-21 is +0.119 (Bartlett SE 0.010). Over 1995–2026, lag-21 disappears (−0.001) while lag-1 stays significantly negative at −0.043 alongside volatility clustering (lag-1 absolute 0.160, lag-21 absolute 0.239).
- **Calendar and macro regimes:** Tuesdays led by weekday (+0.256%, SE 0.066%) and April led by month (+0.185%), while August lagged (−0.012%). Under `VIXCLS` and `T10Y2Y`, calm Condition 1 averaged +0.072% per day (1.479% std, 32.1% of days). High-VIX Condition 3 averaged +0.021% per day (3.052% std, 12.9% of days).
- **Benchmarks and peers:** Against `SPY`, `SHEL` has full-sample correlation 0.519 and Newey-West beta 0.85 ± 0.03 (`AGG` 0.002, `GLD` 0.172, `BTC-USD` 0.142). Over 1995–2026, daily correlation is +0.727 with `CVX`, +0.723 with `XOM`, +0.695 with `COP`, +0.629 with `OXY`, +0.574 with `SPY`, and +0.544 with `USO`. Macro correlations are −0.413 with `VIXCLS`, −0.292 with `DTWEXBGS`, −0.252 with `TLT`, +0.243 with `DCOILWTICO`, and +0.201 with `DEXUSUK`. In 2026, `SPY` correlation fell to −0.070 while `CVX` (+0.697), `XOM` (+0.695), `USO` (+0.539), and `DCOILWTICO` (+0.486) dominated.
- **Dependency graph:** `scripts/ticker_profile.py SHEL` reports no usable edge in the latest build.

## 5. What drives it

- **Location of trade and investor clienteles:** Froot and Dabora (1999) (`../literature/location-of-trade-twin-stocks.md`) show Royal Dutch and Shell twin shares broke 60:40 parity. Those shares moved with local indices instead. Even after Shell unified its shares in 2022, FTSE 100 membership and S&P 500 exclusion maintain distinct UK and US clienteles.
- **Carbon-transition risk pricing:** Bolton and Kacperczyk (2023) (`../literature/global-carbon-transition-risk.md`) document a global carbon return premium that intensifies under stricter climate policy. Stricter European transition rules create recurring valuation and momentum divergences between `SHEL` and US peer `XOM`.
- **ADR arbitrage and currency transmission:** Gagnon and Karolyi (2010) (`../literature/adr-multi-market-arbitrage.md`) show that ADR parity gaps widen with holding costs and FX stress. That channel motivates sterling (`DEXUSUK`) and short-horizon ADR reversal tests.
- **Carbon tail risk and volatility management:** Ilhan, Sautner, and Vilkov (2021) (`../literature/carbon-tail-risk.md`) and Moreira and Muir (2017) (`../literature/volatility-managed-portfolios.md`) link carbon-intensive equities to left-tail crash risk.
- **Crude oil, refining, and physical inventories:** Driesprong, Jacobsen, and Maat (2008) (`../literature/striking-oil-equity-predictability.md`), Gorton, Hayashi, and Rouwenhorst (2013) (`../literature/commodity-futures-fundamentals.md`), and `../literature/vertical-integration-oil-valuation.md` model oil shocks, refining cracks, and storage.

## 6. What the project knows

We registered `SHEL` alongside ten pre-registered strategies tested through `2026-12-23`. Only one rule earned a `candidate` verdict, while nine were `rejected`. Dividends drive over 88% of `SHEL`'s long-run wealth, so weekly single-stock filters forfeited too much carry in Treasury bills. By contrast, monthly transatlantic rotation stayed invested 73.4% of days:

- `shel-xom-transatlantic-rotation` (`candidate`, DSR 0.993): +8.51%/yr, Sharpe +0.309, max drawdown −35.99% vs. −62.57% (`1/N` of `SHEL` and `XOM`, 1962–2026), post-2018 OOS Sharpe +0.550.
- `shel-equity-bond-risk-parity` (`rejected`, DSR 0.950): +6.11%/yr, Sharpe +0.253, max drawdown −37.32% vs. −36.04% (`1/N` of `SHEL` and `TLT`, 1984–2026).
- `shel-vix-carbon-tail-vol-target` (`rejected`, DSR 0.682): +2.86%/yr, Sharpe +0.078, max drawdown −45.56% vs. −67.76% (1990–2026).
- `shel-dollar-headwind-regime` (`rejected`, DSR 0.588): +1.68%/yr, Sharpe +0.049, max drawdown −40.19% vs. −67.76% (2006–2026).
- `shel-gbp-adr-fx-regime` (`rejected`, DSR 0.487): +2.51%/yr, Sharpe −0.005, max drawdown −44.48% vs. −67.76% (1984–2026).
- `shel-eia-inventory-tightness` (`rejected`, DSR 0.425): +0.70%/yr, Sharpe −0.049, max drawdown −28.01% vs. −67.76% (2011–2026).
- `shel-ewu-location-momentum` (`rejected`, DSR 0.281): +0.25%/yr, Sharpe −0.105, max drawdown −35.81% vs. −67.76% (1996–2026).
- `shel-lng-integrated-gas-lead` (`rejected`, DSR 0.133): −0.63%/yr, Sharpe −0.196, max drawdown −66.39% vs. −67.76% (1994–2026).
- `shel-oil-crack-refining-proxy` (`rejected`, DSR 0.086): −0.19%/yr, Sharpe −0.227, max drawdown −47.43% vs. −67.76% (1990–2026).
- `shel-lag1-adr-reversion` (`rejected`, DSR 0.014): −0.75%/yr, Sharpe −0.337, max drawdown −85.27% vs. −67.76% (1984–2026), with a phantom +2.362 Sharpe in 1985–1986 from pre-1994 vendor data artifacts.

No prior explore draws targeted `SHEL`, and no portfolio currently holds `SHEL`.

## 7. This quarter

### The quarter's news

From `2026-10-01` to `2026-12-23` (59 trading sessions), `SHEL` gained +3.37% on a total-return basis, closing at $97.47 after peaking above $107 in late October.

- **2026-10-29 (Q3 2026 earnings and buyback):** Before the NYSE open, Shell reported Q3 2026 adjusted earnings of $10.81 billion (Shell plc, 2026-10-29). Operating cash flow reached $21.04 billion. Chemicals and Products earned $3.86 billion on $42/bbl indicative refining margins. Shell announced a $5 billion quarterly buyback, maintained its $0.3906 per ordinary share dividend, and took FID on LNG Canada Phase 2. On `2026-10-29`, `SHEL` rose **+2.36%** (**+2.74%** less `SPY` per `scripts/ticker_news.py SHEL`).
- **2026-11-11 (Q3 ex-dividend date):** Shares traded ex-dividend for the Q3 interim payout (paid 2026-12-21). On `2026-11-11`, `SHEL` returned **+0.61%** (**−0.71%** less `SPY`).
- **2026-12-11 (Crude oil geopolitical unwind):** Brent fell 6.29% to $84.51/bbl and WTI fell 6.14% to $76.88/bbl. Easing Middle East conflict fears and a 2.4-million-barrel US crude inventory build drove the drop. On `2026-12-11`, `SHEL` dropped **−5.44%** (**−5.69%** less `SPY`), its worst session of Q4 2026.
- **GDELT news coverage:** `scripts/ticker_news.py SHEL` reports no `gdelt` mention series for `SHEL` yet. `SHEL` was newly registered with aliases `shell plc` and `royal dutch shell`.

### Ahead

From `2026-12-23` through `2027-03-31`:

- **Q4 2026 results and Capital Markets Update (2027-02-04):** Shell scheduled full-year 2026 earnings for February 4, 2027 (Shell plc, 2026). A virtual Capital Markets Update follows from London. Investors will assess Q4 guidance (1.08–1.18 million boe/d Integrated Gas and 1.70–1.90 million boe/d Upstream) and 2027 buybacks.
- **ARC Resources and LNG Canada integration:** Early 2027 quarters will show the first full-quarter financial contribution from the September 2026 ARC Resources acquisition.
- **Crude and refining margin normalization:** With 2026 correlations of +0.539 to `USO` and +0.486 to `DCOILWTICO`, crude geopolitics and refining-margin mean reversion remain the main near-term drivers.

## 8. Ideas

- **Clean pre-1994 `SHEL` splice filter:** Add a post-1994 data-quality guard for `SHEL` in `open_familyoffice/storage/false_bars.py` after checking corporate actions. Refuted if CRSP or London ordinary prices match the 1985–1993 monthly swings (`data_through: 2026-12-23`).
- **Transatlantic integrated-majors basket (`SHEL`, `XOM`, `CVX`, `TTE`, `BP`):** Extend `shel-xom-transatlantic-rotation` (Bolton and Kacperczyk, 2023) to five majors once we register `TTE` and `BP`. Refuted if five-stock rotation trails `1/N` or `shel-xom-transatlantic-rotation` on net Sharpe and DSR (`data_through: 2026-12-23`).
- **European TTF gas and Brent crack spread:** Test `SHEL` on Brent crude (`BZ=F`) and European TTF gas spreads once available (Driesprong, Jacobsen, and Maat, 2008). Refuted if net Sharpe and exposure-null `p` fail against `SHEL` buy-and-hold (`data_through: 2026-12-23`).
- **Single-name carbon tail-risk skew (`SlopeD`):** Test whether `SHEL` OTM put skew predicts left-tail crashes better than `VIXCLS` (Ilhan, Sautner, and Vilkov, 2021). Refuted if option-skew gating fails DSR and StepM (`data_through: 2026-12-23`).
