# Quarterly inverse-volatility risk parity across 14 Coinbase coins

Draw `draw-1215002721`: an explore draw for a quarterly strategy in the crypto market. This thesis was written before any test.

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
