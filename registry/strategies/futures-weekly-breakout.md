# Weekly Bollinger breakout across agricultural and Treasury futures

Draw `draw-1202093839`: an explore draw for a weekly strategy in the futures market. This thesis is committed before any test.

## The claim

At the start of each week, evaluate the standardized 63-day price breakout `zscore(price, 63)` across the five drawn regulated CME/CBOT futures: 10-year US Treasury notes (`ZN`), soybeans (`ZS`), Chicago SRW wheat (`ZW`), live cattle (`LE`), and corn (`ZC`). Hold long every contract whose front-month close stands more than one trailing-quarter standard deviation above its 63-day simple moving average (`zscore(price, 63) > 1.0`), weighted inversely by trailing 63-day daily volatility and capped at 25% of capital per contract so unallocated slots earn three-month Treasury bills (`DTB3`).

The claim is that requiring a full one-standard-deviation breakout filters out range-bound sideways whipsaws and captures sustained medium-term supply, weather, and interest-rate trends at a lower turnover than daily moving-average crossovers, beating three-month Treasury bills after costs and tax on a risk-adjusted basis.

## The mechanism

Commodity and sovereign bond futures often consolidate inside fundamental supply-and-demand ranges before repricing persistently when a structural shock hits—a drought, a USDA crop-inventory surprise, a cattle-herd cycle shift, or a Federal Reserve rate cycle. Behavioural underreaction, gradual commercial-hedger repricing, and slow institutional rebalancing cause prices to drift after breaking out of their recent trading envelope (Szakmary, Shen & Sharma 2010; Hurst, Ooi & Pedersen 2017; Carver 2023).

A volatility-normalized channel breakout (`(P_t − mean_63(P)) / std_63(P) > 1.0`) differs from the two futures mechanisms already tested in this repository:

- Unlike 252-day monthly time-series momentum (`time-series-momentum-futures-long`) and daily 50/200 moving-average crossovers (`futures-dual-ma-trend`), it operates on a medium 63-day (one-quarter) horizon and requires a statistically meaningful one-standard-deviation break above the trailing range rather than any sign flip around a slow moving average.
- Unlike five-day weekly reversal (`metals-weekly-reversal`), it bets with medium-horizon trend persistence rather than against short-horizon liquidity shocks.
- Inverse-volatility weighting prevents the 20%–35%-volatility agricultural contracts from swamping the ~5%–6%-volatility 10-year Treasury note (`ZN`), while the 25% per-contract cap leaves idle cash in three-month Treasury bills whenever fewer than four contracts are breaking out.

There is a well-documented counter-hypothesis in the literature: Marshall, Cahan and Cahan (2008) argue across more than 7,000 technical and channel-breakout rules on 15 commodity futures that quantitative market-timing rules do not reliably outperform buy-and-hold once data-snooping controls and costs are applied, whereas Szakmary, Shen and Sharma (2010) find positive commodity trend returns on dual moving-average and channel-breakout rules across 28 markets. In addition, two implementation hazards are known before testing: (1) a stateless weekly threshold (`z > 1.0`) can churn in and out when a contract oscillates around `+1.0`, paying Yahoo's range-estimated futures spreads on every exit and re-entry; and (2) Yahoo's continuous front-month agricultural series are unadjusted across seasonal contract rolls (#464), so roll jumps can trigger false breakouts or distort forward returns.

## The sources

- Marshall, B. R., Cahan, R. H. and Cahan, J. M. (2008). Can commodity futures be profitably traded with quantitative market timing strategies? *Journal of Banking & Finance* 32(9), 1810–1819. <https://doi.org/10.1016/j.jbankfin.2007.12.011>. Only its citation, journal details, and summary findings were read here; a literature issue will be opened for a full review.
- Szakmary, A. C., Shen, Q. and Sharma, S. C. (2010). Trend-following trading strategies in commodity futures: A re-examination. *Journal of Banking & Finance* 34(2), 409–426. <https://doi.org/10.1016/j.jbankfin.2009.08.004>. Already queued for full review in literature issue #1268.
- Carver, R. (2023). *Advanced Futures Trading Strategies: 30 fully tested strategies for multiple trading styles and time frames* (`docs/literature/advanced-futures-trading-strategies.md`, already reviewed), which tests breakout rules (Strategy 16), volatility-scaled sizing, and the trading speed limit (costs at most one-third of gross Sharpe).
- Hurst, B., Ooi, Y. H. and Pedersen, L. H. (2017). A century of evidence on trend-following investing (`docs/literature/century-of-trend-following.md`, already reviewed), which documents medium- and long-horizon trend premia across bonds and agricultural commodities.
- Gorton, G. and Rouwenhorst, K. G. (2006). Facts and fantasies about commodity futures (`docs/literature/commodity-futures-facts.md`, already reviewed), which documents low correlation between commodity futures and fixed income.
- The 63-day (one-quarter) breakout and volatility window, 1.0-standard-deviation upper-band threshold, and 25% per-contract cap are standard, un-tuned choices fixed before testing.

## The exact rule

- Tickers: `ZN` (10-year US Treasury note, CBOT), `ZS` (soybeans, CBOT), `ZW` (Chicago SRW wheat, CBOT), `LE` (live cattle, CME), and `ZC` (corn, CBOT), all regulated CME Group continuous front-month series from Yahoo Finance.
- Horizon: `weekly` (rebalanced at the start of each week).
- Parameters: `lookback: 63`, `entry: 1.0`, `vol_window: 63`, `cap: 0.25`.
- Signal (`score`): `zscore(price, lookback)` (standard deviations of the current front-month close above or below its trailing 63-day simple moving average).
- Condition (`when`): `zscore(price, lookback) > $entry` (hold only contracts strictly above their upper one-standard-deviation 63-day Bollinger band).
- Sizing: `weights: inverse_volatility`, `side: long`, `window: vol_window`, `cap: cap`. Unallocated capital earns FRED's three-month US Treasury bill rate (`DTB3`).
- Benchmark: `cash` (three-month US Treasury bills, `DTB3`), matching the repo's other partially-invested futures trend rules (`futures-dual-ma-trend`, `time-series-momentum-futures-long`, `commodity-momentum-long-broad`); 1/N buy-and-hold of the five contracts will also be reported for context.

## The result expected, and what refutes it

Expected: a positive gross breakout spread (weekly forward returns while `zscore(price, 63) > 1.0` exceeding both cash and non-breakout weeks), with lower drawdown and volatility than 1/N buy-and-hold across the five contracts. Because agricultural futures experience sharp harvest reversals and Yahoo's continuous front-month bars carry unadjusted roll jumps (#464) plus range-estimated bid-ask spreads, net performance after costs and UK tax is genuinely uncertain: weekly threshold chatter around `z = 1.0` could erode gross gains into a rejected verdict, as Marshall, Cahan and Cahan (2008) warn.

Refuted as a tradable strategy if mean excess return over cash (`DTB3`) after costs and UK tax is at or below zero, if the deflated Sharpe ratio fails 0.95, or if transaction costs exceed Carver's one-third limit of gross Sharpe. Refuted as an empirical signal if contracts above their upper one-standard-deviation 63-day band underperform cash or non-breakout periods even before costs.
