# Quarterly inverse-volatility risk parity across 14 Coinbase coins

Draw `draw-1215002721`: an explore draw for a quarterly strategy in the crypto market. This thesis was written before any test.

## In brief

- **Claim:** Weighting 14 Coinbase coins inversely by trailing one-year volatility beats equal-weighted 1/N over the next quarter.
- **Rule:** At the start of each quarter, hold every ready coin long only in shares proportional to inverse 365-day daily return volatility.
- **Result:** Sharpe +0.73 against the benchmark's +0.75 from 2016 to 2026, with a drawdown of 89% against 93%; candidate.

## The claim

Among the 14 coins that Coinbase listed against the US dollar by 2019, weighting every ready coin inversely to its trailing one-year daily volatility at the start of each quarter earns a higher Sharpe ratio and a positive mean excess return over equal-weighted 1/N of the listed coins after costs.

## The mechanism

Equal-weighted 1/N gives the same dollar share to Bitcoin as to smaller altcoins whose daily volatility is two to three times higher. Because crypto coins move strongly together with the crypto market factor, 1/N concentrates most of its portfolio variance and crash exposure in its most volatile coins, including coins that later collapse or delist.

Two mechanisms predict that inverse-volatility weighting improves on 1/N here:

- **Equal risk contribution.** Maillard, Roncalli and Teïletche (2010) prove that when pairwise correlations are equal, the Equal Risk Contribution (ERC) portfolio reduces in closed form to inverse-volatility weighting, $w_i \propto 1/\sigma_i$. Its volatility lies between minimum variance and 1/N, and it cuts risk concentration without the estimation error or turnover of a full covariance inversion.
- **Leverage aversion.** Asness, Frazzini and Pedersen (2012) show that investors who cannot or will not use leverage buy high-volatility assets as a substitute, bidding up their prices and lowering their risk-adjusted returns relative to calmer assets. On regulated US crypto exchanges, spot investors face leverage limits and disproportionately chase volatile altcoins for lottery-like upside. The ones who lose are the buyers who overpay for high-volatility altcoins instead of holding calmer coins.

This unit knows these facts from before its test, all on the same 14 Coinbase coins or on crypto volatility:

- `crypto-low-volatility-monthly` (Kaya and Mostowfi 2022, holding only the 4 calmest coins in equal shares each month) beat 1/N on Sharpe ratio (+1.16 vs 1/N) and held after June 2021, whereas its 12-month revision (`crypto-low-volatility-12m`) had negative mean excess over 1/N and was rejected.
- `crypto-vol-managed` (quarterly, BTC-USD and ETH-USD only) scales gross exposure down into Treasury bills at a 40% volatility target.
- Three quarterly return-path sorts on these 14 coins (`crypto-reversal-quarterly`, `crypto-beat-bitcoin-quarterly` and `crypto-frog-in-the-pan-quarterly`) all trailed 1/N on Sharpe ratio, while `crypto-low-skewness-quarterly` beat 1/N.

This rule differs from both `crypto-low-volatility-monthly` and `crypto-vol-managed`: it drops no ready coin from the 14-coin universe, holds no cash when coins are ready, and tests pure cross-sectional inverse-volatility weighting at a quarterly rebalance against 1/N.

## The sources

- **Main source:** Sébastien Maillard, Thierry Roncalli and Jérôme Teïletche, "The Properties of Equally Weighted Risk Contribution Portfolios", *The Journal of Portfolio Management* 36(4), 2010, pp. 60–70 (working paper May 2009), reviewed in `docs/literature/equal-risk-contribution.md`. Its three backtests (US sectors 1973–2008, agricultural commodities 1979–March 2008, global asset classes 1995–2008) all estimate risk from one year of daily returns and end in 2008 (`sample_end: 2008`, `published: 2010`).
- **Supporting source:** Clifford S. Asness, Andrea Frazzini and Lasse H. Pedersen, "Leverage Aversion and Risk Parity", *Financial Analysts Journal* 68(1), January/February 2012, pp. 47–59, reviewed in `docs/literature/leverage-aversion-risk-parity.md` (samples end June 2010, published 2012).
- **Crypto universe and volatility context:** `docs/literature/crypto-survivorship-bias.md` and `docs/literature/kaya-mostowfi-low-volatility-crypto.md`.
- **What this rule changes.** Maillard, Roncalli and Teïletche rebalance monthly and solve full ERC on sectors, commodities and global asset classes. This rule rebalances quarterly (the draw's horizon) on 14 Coinbase crypto coins, and uses the equal-correlation closed form ($w_i \propto 1/\sigma_i$) with no covariance matrix and no leverage. So it tests the risk-parity principle in crypto rather than replicating the paper's asset classes.

## What the dependency graph says

The graph's latest build (`registry/graphs/all.json`, as of 2026-12-08) includes `yahoo-finance/BTC-USD`, `yahoo-finance/ETH-USD` and `yahoo-finance/BITO` among its members, and none of the other 12 Coinbase coins. No ticker report in `docs/tickers/` covers a crypto coin, and `registry/graphs/suggested-edges.json` has no edge targeting any crypto coin. So the dependency graph has nothing to say about cross-sectional risk weights across these 14 coins. The thesis uses no edge of the graph and sets no `edges`.

## The exact rule

- **Universe:** the 14 coins of `crypto-reversal-quarterly` and `crypto-low-volatility-monthly`: every Coinbase Exchange `*-USD` coin with volume in the 300 days to 2019-12-31, delisted coins included, less stablecoins and XRP (whose 2021–2023 suspension left 904 days of frozen prices). They are `BTC-USD`, `ETH-USD`, `LTC-USD`, `BCH-USD`, `ETC-USD`, `ZRX-USD`, `XLM-USD`, `EOS-USD`, `REP-USD`, `LINK-USD`, `XTZ-USD`, `ALGO-USD`, `DASH-USD` and `OXT-USD`. This includes two of the draw's suggested tickers (`DASH-USD` and `EOS-USD`).
- **Volatility window:** one year of daily returns (`window: 365`, matching Maillard, Roncalli and Teïletche's one-year daily window for 24/7 crypto bars). Each coin enters the book once it has 366 daily closes.
- **Book:** at the start of each quarter, hold every ready coin long only with weight proportional to $1 / \sigma_i$, where $\sigma_i$ is the standard deviation of its last 365 daily simple returns, normalised so weights sum to 1 (unlevered, gross exposure 1).
- **No short leg and no leverage.** Regulated US spot venues do not lend most of these coins, and the crypto venue margin cap is 1.
- **Costs:** Coinbase Advanced US fees, with the harness's spread estimate for each coin.
- **Benchmark:** 1/N of the listed coins (default when `benchmark` is omitted).
- One window (`365`) and one weighting rule are tried; no other is.

## The result expected, and what refutes it

- **Expected:** a net Sharpe ratio above 1/N's after costs, lower annualised volatility than 1/N, and a mean excess over 1/N above zero — both over the full run and after 2008, the main source's sample end (which spans the whole run).
- **Refuted:** a net Sharpe ratio at or below 1/N's, or a mean excess over 1/N at or below zero.

## The result

The test: `scripts/backtest.py crypto-risk-parity-quarterly`, on Coinbase Exchange's daily bars of the 14 coins from 2016-10-02 to 2026-12-14 (3,726 periods). The run starts when the first coins have 366 daily closes. Each coin enters the book once it has 366 daily closes. Idle cash earns the three-month bill rate (`DTB3`). Fills pay the harness's costs. The returns are before UK tax.

| | The strategy, net | 1/N, reset each quarter | 1/N, reset each day |
| --- | --- | --- | --- |
| A year | +28.7% | +31.6% | +17.3% |
| Volatility | 80.5% | 82.9% | — |
| Sharpe ratio | +0.73 | +0.75 | +0.61 |
| Sortino ratio | +1.05 | +1.08 | — |
| Largest drawdown | 89% | 93% | 94% |

**The verdict is candidate, and the test refuted the thesis.** The verdict reads the harder benchmark, 1/N reset each quarter. The DSR is 0.990 over one trial, above the level of 0.95 (reflecting the coin market's return over bills), and the look-ahead oracle and position checks passed. However, StepM does not reject a zero alpha at a family-wise error of 10%, and the strategy fails the excess-after-costs-and-tax check: its net Sharpe ratio (+0.73) is below quarterly 1/N's (+0.75), and its mean excess over the benchmark after costs and tax is −0.011% a period (−0.000105 a period; −0.000114 in-market, standard error 0.024%).

- **Statistically indistinguishable from quarterly 1/N.** The strategy is in the market 100% of periods (mean gross exposure 99.53%), earning +0.152% a day against the benchmark's +0.163%. The daily Sharpe difference is −0.0016 with a standard error of 0.0054 (about 0.3 standard errors from zero). Annualised volatility fell by only 2.4 percentage points (80.5% vs 82.9%) and maximum drawdown fell by 4 percentage points (89% vs 93%).
- **Why inverse-volatility weighting barely moves the needle here.** Across stocks and bonds, risk parity pairs assets whose volatilities differ by three- to fourfold with low or negative correlation. Across these 14 coins, every coin loads heavily on the same crypto market factor, and inverse-volatility weighting still leaves most of the book in high-beta altcoins: beta to quarterly 1/N is 0.92, and beta to BTC-USD is 1.17 (1.28 in falls and 1.06 in rises). Mean excess over BTC-USD is −0.029% a period.
- **After the source.** Maillard, Roncalli and Teïletche (2010)'s sample ends on 2008-12-31, before any coin traded, so all 3,726 periods lie after the source. The `after the source` check reports a Sharpe ratio of +0.77 against the benchmark's +0.78, with a mean excess of −0.011% a period. The edge did not hold after the source.
- **Turnover and costs.** Daily turnover is 0.31%, and costs take only 3% of the gross Sharpe ratio, well within Carver's one-third limit. Costs did not kill the strategy; the weights simply stayed too close to quarterly 1/N.
- **Factors and tails.** Against Fama and French's five factors and momentum (2,516 overlapping trading days), the market loading is 1.14 (±0.16) and profitability (RMW) is −0.66 (±0.19), with an $R^2$ of 9.6%. The lower tail exponent is 2.83 ± 0.21, more than two standard errors below 4, so kurtosis-based errors such as the DSR's may not hold.
- **Comparison with sibling rules.** Unlike `crypto-low-volatility-monthly` (Sharpe +1.16, which drops 10 of the 14 coins to hold only the 4 calmest), soft inverse-volatility weighting across all 14 coins does not concentrate enough in the calmest coins to beat quarterly 1/N. It does beat daily-rebalanced 1/N (+0.73 vs +0.61), mostly because quarterly rebalancing avoids daily turnover into falling altcoins.

## What it did without

- **Full covariance ERC.** The grammar supports inverse-volatility weighting (`weights: inverse_volatility`), which equals ERC only under equal pairwise correlations. True ERC requires solving for equal marginal risk contributions using the trailing covariance matrix.
- **Market values.** Without daily market values (`wanted`), the test cannot compare inverse-volatility weights against market-cap weights or restrict the universe to large liquid coins.
- **Quoted spreads.** The smaller altcoins use range-based spread estimates rather than historical exchange order-book spreads (`wanted`).
- **Warm-up alignment.** Newly listed coins enter the inverse-volatility book only after 366 daily closes, whereas buy-and-hold adds each coin at listing.
- **XRP**, excluded for its 2021–2023 trading suspension and frozen prices.

## Literature issues opened

None. All cited sources are already reviewed in `docs/literature/`: `equal-risk-contribution.md` (Maillard, Roncalli and Teïletche 2010), `leverage-aversion-risk-parity.md` (Asness, Frazzini and Pedersen 2012), `kaya-mostowfi-low-volatility-crypto.md` (Kaya and Mostowfi 2022) and `crypto-survivorship-bias.md`.
