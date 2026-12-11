# Bitcoin, and each coin that beat bitcoin over the last quarter

Draw `draw-1211125732`: an explore draw for a quarterly strategy in the crypto market. This thesis was written before any test.

## The claim

Among the 14 coins that Coinbase listed against the US dollar by 2019, a coin that rose more than bitcoin over the last quarter keeps beating bitcoin over the next quarter. So a book that holds bitcoin and each coin that beat bitcoin over the last 91 days, in equal shares and reset each quarter, beats bitcoin held alone and beats 1/N of the coins, after costs.

## The mechanism

Traders call a time when the smaller coins rise faster than bitcoin an "altcoin season". The idea here is that such a time lasts longer than a quarter. Money comes into crypto through bitcoin first. Then it moves out along the list of coins, to the coins that already rose, as buyers chase the coins in the news. When the flow turns, it goes back to bitcoin, and the smaller coins fall more. If the flow moves slowly, the coins that led last quarter lead again in the next quarter. In a quarter when no coin beat bitcoin, the book holds only bitcoin, and it does not hold the coins that fall most in a crypto bear market.

The ones who lose are the holders who sell a coin that leads bitcoin too early, and the holders who keep the smaller coins after the flow has turned to bitcoin.

The evidence in the repo before this test does not agree on the horizon. Liu, Tsyvinski and Wu find cross-sectional momentum among the larger coins at one to four weeks. Dobrynskaya finds that it reverses after one month. In this universe, `crypto-reversal-quarterly` held the four losers of each quarter and did not beat 1/N (a mean excess below zero), and `crypto-momentum-cross-section-3w` was rejected at three weeks. Those two results were known before this rule was written. This rule is not a ranking: it compares each coin with bitcoin only, and bitcoin is always in the book. No other horizon, lookback or count is tried.

## The sources

- **Liu, Tsyvinski and Wu (2022)**, "Common risk factors in cryptocurrency", *Journal of Finance* 77(2), read in `docs/literature/crypto-risk-factors.md`. Weekly momentum works among the coins above the median size (4.2% a week), and not among the smaller coins. Its sample is 2014 to 2018. This unit does not take its rule, its horizon or its weights from the paper. So it is a related source, not the main source, and the spec sets no `source`.
- **Dobrynskaya (2023)**, "Cryptocurrency momentum and reversal", the main source of `crypto-reversal-quarterly`. Its abstract states a reversal beyond one month. It is the evidence against this thesis. Issue #2655 will review it.
- The "altcoin season" is a practitioners' term. No source in `docs/literature/` tests it, and this unattended run reads no web page. So there is no main source with a sample end or a publication date, and the backtest has no out-of-sample split.

## What the dependency graph says

The graph's latest build (2026-12-08) has BTC-USD, ETH-USD and BITO among its members, and no other coin. The build as of 2020-01-01 (`registry/graphs/suggested-edges.json`) has no edge onto a crypto ticker. No ticker report in `docs/tickers/` covers a coin. So the thesis uses no edge of the graph, and sets no `edges`.

## The exact rule

- **Universe:** `crypto-momentum-cross-section-3w`'s 14 coins: each Coinbase Exchange `*-USD` coin with volume in the 300 days to 2019-12-31, delisted ones too, less stablecoins and XRP. XRP is left out because Coinbase suspended it from January 2021 to July 2023, which gave 904 days of frozen prices. The coins are BTC, ETH, LTC, BCH, ETC, ZRX, XLM, EOS, REP, LINK, XTZ, ALGO, DASH and OXT. EOS and REP were later delisted.
- **Signal:** each coin's return over the last 91 daily bars (one quarter; the coins trade every day), less BTC-USD's return over the same 91 bars.
- **Book:** at the start of each quarter, hold each coin whose signal is at or above 0, in equal shares, long only. Bitcoin's signal is always 0, so bitcoin is always held. A coin with fewer than 92 bars is not held.
- **No short leg.** A regulated venue doesn't lend most of these coins.
- **Costs:** Coinbase Advanced's fees, with the harness's spread estimate for each coin.
- **Benchmark:** the harness's benchmark for the universe, 1/N of the listed coins. Bitcoin held alone is the second comparison.
- One lookback (91) and one threshold (0) are tried; no other is.

## The result expected, and what refutes it

- **Expected:** a Sharpe ratio above both 1/N's and BTC-USD's after costs, with a mean excess over the benchmark above zero, and a drawdown below 1/N's.
- **Refuted:** a Sharpe ratio at or below 1/N's or at or below BTC-USD's, or a mean excess over the benchmark at or below zero. A Sharpe ratio between the two would show only that the rule holds more bitcoin than 1/N does, not that the leaders keep leading.
