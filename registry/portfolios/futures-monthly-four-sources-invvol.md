# Four monthly futures rules of four sources, inverse-volatility weights

Draw `draw-1213065207`: an explore draw for a monthly portfolio in the futures market, with `inverse_volatility` weighting suggested. The draw also suggested four strategies. Of these, only `commodity-open-interest-growth` (quarterly, commodity ETFs) and `metals-pre-announcement` (hourly) touch commodities, and neither is a monthly futures rule. An hourly member would make the whole portfolio hourly, on Yahoo's 730 days of hourly bars. So I use the suggested weighting and choose the members from the monthly futures rules, as the draw's market and horizon say. This thesis is committed before any test.

## The claim

Inverse-volatility weights over four monthly futures strategies, each of which earns from a different source, give a higher net Sharpe ratio over cash than the best of the four alone, on the days that they share:

- `time-series-momentum-futures-slots`: **trend.** Long-only twelve-month time-series momentum in eight CME futures (`ES`, `NQ`, `ZN`, `ZB`, `6E`, `GC`, `HG`, `ZC`), in fixed slots of 1/8, bills in an empty slot.
- `commodity-futures-same-season-broad`: **seasonality.** Long the four and short the four of sixteen commodity futures with the highest and lowest returns over the next three months in the past five years. It is market neutral in commodities.
- `volatility-managed-softs-metals`: **volatility timing.** A long basket of softs, platinum and micro gold, scaled to 15% volatility over the last 21 days, at a gross of at most 2.
- `es-gold-platinum`: **an equity risk gate.** `ES` long while the gold-to-platinum ratio is above its three-year mean, bills otherwise.

## The mechanism

- **Four sources, four sets of losers.** Trend earns from investors who under-react to news, then over-react (Moskowitz, Ooi and Pedersen 2012). Seasonality earns from the yearly cycle of hedging and storage demand in commodities (Keloharju, Linnainmaa and Nyberg 2016). Volatility timing earns because a month of high variance predicts more variance but not more return, so the holder of a fixed exposure through a shock takes risk at a low price (Moreira and Muir 2017). The gold-platinum gate holds stocks when crash risk is priced high, so that it is paid the larger premium (Huang and Kilic 2019). These are different trades, on mostly different contracts: only `GC` (with `MGC`) and `ES` appear in two members.
- **Low correlation lets the weights diversify.** When the four sleeves' returns have low correlation, a mix has less volatility than the mean of the sleeves' volatilities, but about their mean return. So its Sharpe ratio can pass the best sleeve's, if the sleeves' Sharpe ratios are not far apart.
- **Inverse volatility, not equal weights.** The sleeves' volatilities are far apart: the seasonal sleeve is market neutral, the slots sleeve is often in part bills, and the volatility-managed sleeve can run at a gross of 2. Equal weights would let the volatility-managed and `ES` sleeves set the risk of the mix. Inverse volatility gives each sleeve about the same risk. It reads no correlations, so it has fewer estimates to get wrong than minimum variance (DeMiguel, Garlappi and Uppal 2009). The window is 252 daily bars, one year, so that a short shock does not move the weights much.

## The sources

- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250 (`docs/literature/time-series-momentum.md`).
- Keloharju, M., Linnainmaa, J. T. and Nyberg, P. (2016). Return seasonalities. *Journal of Finance* 71(4) (#1651).
- Moreira, A. and Muir, T. (2017). Volatility-managed portfolios. *Journal of Finance* 72(4) (`docs/literature/volatility-managed-portfolios.md`).
- Huang, D. and Kilic, M. (2019). Gold, platinum, and expected stock returns. *Journal of Financial Economics* 132(3), 50–75 (#2216).
- DeMiguel, V., Garlappi, L. and Uppal, R. (2009). Optimal versus naive diversification (`docs/literature/optimal-versus-naive-diversification.md`). The reason for a weighting that reads no correlations.

Each source gives the rule of one member, and each member's spec splits its own backtest at its source's date. No source gives a rule for this mix, so the portfolio's spec has no `source`, and its backtest has no split.

## What the dependency graph says

No member names an edge in `edges`, and this portfolio rests on none. Its claim is about how the four sleeves' returns move together, not about one series that predicts a ticker. So the graph neither supports nor refutes it.

## A selection to declare

The registry has 12 monthly strategies that trade futures. Four are long-only trend books on the same eight contracts (`-long`, `-slots`, `-slow`, `-vote`), which hold almost one series, so I take one: `-slots`, the one with the fewest trades. Three are seasonal books, and I take the broadest, `-broad`, with equal weights; its inverse-volatility twin weights inside the book, which this portfolio does at the level above. `commodity-futures-same-month` is the other seasonal book. `volatility-managed-softs-platinum` is the same basket as `-softs-metals` without `MGC`, so I take one. `time-series-momentum` holds ETFs, a currency and Bitcoin as well as `GC` and `CL`, and an earlier portfolio (`futures-monthly-trend-sides-equal`) already tested it with the slots sleeve. That leaves `es-gold-platinum` as the only equity-timing rule.

I know each member's recorded result on its own sample: the slots sleeve is `rejected` (Sharpe over cash about +0.35 from 2001 to 2026), the seasonal sleeve `rejected` (Sharpe −0.01 over bills from 2005), the volatility-managed sleeve `rejected` (Sharpe +0.30 from 1998), and the gold-platinum gate `candidate` (Sharpe +0.33 from 2003). I chose the members by their source of return, not by these results, and I did not compute their correlations before this thesis. The test is not out of sample.

## The exact rule

- Holdings: `time-series-momentum-futures-slots`, `commodity-futures-same-season-broad`, `volatility-managed-softs-metals` and `es-gold-platinum`, each with the parameters of its registered spec.
- Weighting: `inverse_volatility`, each sleeve weighted by 1/σ of its last 252 daily book returns, read only from closes up to now. A sleeve with no spread yet, as before its first trade, gets weight 0.
- Horizon: `monthly`, the horizon of every holding.
- Venue and tax: the harness's default venue and the UK tax regime, with `DTB3` as the risk-free rate. Orders on a contract that two sleeves hold net out before costs.
- Benchmarks: the harness's buy-and-hold of the tickers, cash (`DTB3`), and each strategy alone.

## The result expected, and what refutes it

Expected: pairwise correlations of the sleeves' daily net returns between −0.2 and +0.4, with the highest between the slots sleeve and the gold-platinum gate, which both hold `ES`. Annual volatility between 4% and 8%, because the seasonal sleeve, with the lowest volatility, takes the largest weight. A net Sharpe ratio over cash between +0.30 and +0.50 from 2006, when every sleeve trades, and a maximum drawdown smaller than that of each long-only sleeve alone. I expect the verdict `rejected` or `candidate`, as the excess over buy-and-hold of the tickers is likely below 0.

Refuted if, from the first day on which all four sleeves trade, the portfolio's net Sharpe ratio over cash is not higher than that of the best sleeve alone on the same days. The mechanism is refuted if the mean pairwise correlation of the sleeves' daily net returns is above +0.5, because then the four sources do not earn at different times.
