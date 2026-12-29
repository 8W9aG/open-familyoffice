# Bitcoin, and each coin that beat bitcoin over the last quarter

Draw `draw-1211125732`: an explore draw for a quarterly strategy in the crypto market. This thesis was written before any test.

## In brief

- **Claim:** A Coinbase coin that beat bitcoin over the last quarter keeps beating it over the next quarter (an "altcoin season").
- **Rule:** At the start of each quarter, hold in equal shares bitcoin and each of 13 coins whose 91-day return was at least bitcoin's, long only.
- **Result:** Sharpe +0.65 against the benchmark's +0.74 from 2016 to 2026, with a drawdown of 91% against 93%; candidate.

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

## The result

The test: `scripts/backtest.py crypto-beat-bitcoin-quarterly`, on Coinbase Exchange's daily bars of the 14 coins from 2016-01-02 to 2026-12-10 (3,996 periods). Each coin enters on its first bar. Idle cash earns the three-month bill rate (`DTB3`). Fills pay the harness's costs. The returns are before UK tax.

| | The strategy, net | 1/N, reset each quarter | 1/N, reset each day | BTC-USD held |
| --- | --- | --- | --- | --- |
| A year | +23.7% | +31.6% | +18.4% | +53.3% |
| Sharpe ratio | +0.64 | +0.72 | +0.59 | +0.94 |
| Largest drawdown | 91% | 93% | 94% | 84% |

The BTC-USD column is my own count from the same bars and the record's bill rates, with no costs or tax. The harness doesn't record it.

**The verdict is candidate, but the thesis didn't hold.** The verdict reads the harder benchmark, 1/N reset each quarter. The DSR is 0.983 over one trial, against the level of 0.95, so the label is candidate. That DSR is over the bills: it measures the coins' own return, not an edge. The mean excess over the benchmark after costs and tax is −0.019% a period, below zero, and StepM doesn't reject a zero alpha. So it isn't a paper trade. The thesis set two tests before the run, and the rule fails both. Its Sharpe ratio is below 1/N's (+0.64 against +0.72), and it is far below bitcoin's (+0.94). It beats only 1/N reset each day, which isn't the benchmark that the thesis named.

- **What the book held.** By my count from the same bars, the rule held bitcoin alone in 10 of the 44 quarters, and up to 11 other coins in a quarter. Most quarters with no other coin are from 2016 to 2019, when few of the 14 coins traded. So the bear-market quarters, when the rule was meant to hold only bitcoin, gave little protection: its drawdown of 91% is near 1/N's 93%, and above bitcoin's 84%.
- **Did the leaders keep leading?** No. If a coin that beat bitcoin kept beating it, the book would have beaten both bitcoin and 1/N. It beat neither. The result agrees with Dobrynskaya's reversal beyond one month, and with `crypto-reversal-quarterly`, which also didn't beat 1/N. In this universe, neither the leaders nor the losers of a quarter carry an edge into the next quarter.
- **Beta.** Its beta to the benchmark is 0.89, and its beta to BTC-USD is 1.12, 1.21 in falls and 1.03 in rises. A book that holds bitcoin and the coins that rose most has more of bitcoin's falls than of its rises.
- **Costs.** It turns over 1.2% of itself a day. Costs take 12% of its Sharpe ratio before costs, within Carver's limit of a third. So costs don't explain the miss.
- **Factors.** Against the five Fama-French factors and momentum, its alpha is +0.41 with a standard error of 0.24 (2,723 periods), and it loads 1.10 on the stock market. This is the coins' own return, as the DSR is, not an edge over the coins.
- **No out-of-sample split.** No source with a sample end or a publication date gave the rule, so the harness has no "after the source" check.

## What it had to do without

- **Bitcoin's share of the coin market.** Traders measure an altcoin season by bitcoin's share of the total value of all coins. The registry has no market values for coins, so the rule compares each coin's return with bitcoin's. The spec records CoinGecko's market values under `wanted`.
- **A wider universe.** The 14 coins are the ones that Coinbase listed by 2019. Most altcoin seasons are led by newer coins, which this fixed universe can't hold. A universe that adds each coin when Coinbase lists it would need each coin's listing date as known then.
- **A short sample of quarters.** The rule decides 44 times, and the coins move together, so the test has little power. A few quarters with many coins held, such as April 2021 with 10, can move the result a lot.

## Literature issues

- None opened. Liu, Tsyvinski and Wu is in `docs/literature/crypto-risk-factors.md`, and #2655 already covers Dobrynskaya (2023). The "altcoin season" is a practitioners' term with no single source to review.

## Note, 2026-12-30: a purchase spends only the cash that the bar has

When the volume cap cut a sale, the purchase beside it still filled in full. So the run held up to 138% of its capital. Now the purchase waits for the sale (#4243). The reruns of #4271 missed this record, and #4883 found it. The rerun at the record's time also uses the units that remain after each cost (#4000). The Sharpe ratio goes from +0.640 to +0.649, and the largest drawdown goes from 91.4% to 90.8%. The verdict stays *candidate*. The text above keeps the figures of the earlier run.
