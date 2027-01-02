# Buy the favourite side of Polymarket's monthly Bitcoin hit-price markets

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

Draw `draw-1203235635`: an explore draw for a monthly strategy in the prediction markets market. Its suggestions put Polymarket first, because no strategy trades it yet. The only Polymarket ticker was its daily Bitcoin up-or-down series, whose markets last a day. Polymarket also lists a monthly series, "What price will Bitcoin hit in March?" and the like, whose markets last a month. So this unit registers that series as a ticker, `POLYMARKET-BTC-MONTHLY`, and trades it. The strategy decides once a day, but each market it buys is one month's question. This thesis was written before any test, and before the series' data was read.

## In brief

- **Claim:** Favourites in Polymarket's monthly Bitcoin hit-price markets win more often than their price says, so the favourite side earns more than its cost and fee.
- **Rule:** Each day, buy the side of each strike priced 85c to 97c with 2% of the bankroll, as a taker, and hold it to resolution.
- **Result:** Sharpe -0.27 and -1.9% a year, against bills' +4.1% a year, from 2024 to 2026, with a drawdown of 27%; rejected.

## The claim

On Polymarket's monthly Bitcoin hit-price markets, the cheap side wins less often than its price says, and the dear side wins a little more often: the favourite–longshot bias. So buy the favourite side of each strike, at 85c to 97c, as a taker who pays Polymarket's fee, and hold it to resolution. The return on the money staked, after fees, is above 0, and the bankroll earns more than bills.

## The mechanism

Each market is one strike of a ladder: "Will Bitcoin reach $150,000 in March?" or "Will Bitcoin dip to $70,000 in March?". It resolves yes when Binance's BTC/USDT one-minute candle touches the strike in the month. So each one is a one-touch barrier option on Bitcoin, sold as a binary contract.

- **Who loses.** The buyers of far strikes pay a few cents for a large payout if Bitcoin makes a big move. Bettors overpay for such long shots (Snowberg and Wolfers, 2010), and crypto traders are a population that likes lottery-like payoffs. Each strike's buyer of the cheap side loses to the seller of it, who holds the favourite.
- **Why the price isn't arbitraged away.** A trader who sells the long shot ties up 85c to 97c to earn 3c to 15c over up to a month, and Polymarket pays no interest on it. So few traders sell it. Page and Clemen (2013) find that this cost of capital pulls prices toward 50c far from expiry, so the favourite is underpriced, and more so the longer the market has left. A monthly market is far from expiry for most of its life.
- **Why it might fail.** Bitcoin's moves come in bursts. In a month when it rises 30%, every upside long shot wins at once. So the favourites' losses are correlated across strikes, and a few months can take years of gains. Takers also lose to makers (Bürgi, Deng and Whelan, 2025), and this rule takes.

## The sources

- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19, reviewed in `docs/literature/kalshi-makers-takers.md`. On Kalshi's contracts from 2021 to April 2025, the return falls with the price: contracts at 10c or less lost over 60%, and makers who bought at 50c and over earned 1.9% after fees. The source states its sample end as April 2025 and its text as dated September 2025, with no day for either. So the spec gives no `source` dates. The Polymarket series starts in October 2024, so most of its months are after the source's sample end. The write-up reports the span after April 2025 by hand.
- Page and Clemen (2013), `docs/literature/prediction-market-calibration.md`: prices are pulled toward 50c far from expiry, so favourites are underpriced there.
- Snowberg and Wolfers (2010), `docs/literature/favourite-longshot-bias.md`: the bias in betting markets, and the warning that it isn't an edge once the take is paid.
- The repo's Kalshi favourite rules (`kalshi-macro-favourites`, `kalshi-fed-far-favourites`, `kalshi-gdp-favourites`) were all rejected. Those markets are macro releases, with a consensus forecast that most traders read. This market is a crypto barrier with retail buyers, where the source's mechanism should be stronger. So this is a test of the bias on another venue and another crowd, not a revision of those units.

## The exact rule

- Series: Polymarket's `bitcoin-hit-price-monthly` (Gamma series 10016), each market one strike of one month's "What price will Bitcoin hit" event. The series also holds one yearly event, "What price will Bitcoin hit in 2025?", which the rule reaches only in its last 31 days.
- Decision: once a day at 00:00 UTC, for each market that is open and closes within `days_to_close` = 31 days. Each market is bought at most once.
- Favourite: the first outcome is yes. The last traded yes price before the decision. If it is from `low` = 0.85 to `high` = 0.97, buy yes. If the no price, rounded to the cent, is from 0.85 to 0.97, buy no. Else buy nothing. These are the parameters of `kalshi-macro-favourites`, fixed in advance and not tuned here.
- Stake: `stake` = 2% of the bankroll per market, at the time of the decision.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size less the on-chain revert haircut, within one day. Polymarket's taker fee for crypto markets, 0.01 × C × p × (1 − p), is paid on each fill (`polymarket-economics` in `costs.py`). Polymarket charged no fee on most markets for much of the sample, so this cost is conservative.
- Exit: none. Each contract is held to its resolution, and pays 1 or 0 at the first 00:00 UTC after UMA's resolution.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: favourites win more often than their mean cost, so the return on each dollar staked is a few percent above 0 after fees, and the bankroll beats bills, with losses bunched in the months of Bitcoin's big moves.

The claim is refuted if the return on the money staked is at or below 0, if the mean excess return over bills is at or below 0, or if the harness rejects it.

## The test

The series was not on the Volume, so this unit registered it and pulled it first (the `add-dataset` skill). The pull stopped on HTTP 400: Gamma lists one market of the 2025 event with no condition id, and the fetcher asked the Data API for none. #1836 fixed the fetcher, with a test, and landed first. Polymarket's API then failed with HTTP 500 and timeouts several times, and the pull resumed each time from the markets already stored. The finished pull holds 644 markets and 3.4 million trades, from 1 October 2024 to 4 December 2026. It was uploaded to the Volume's `observations/polymarket/` on 2026-12-04 at 01:10 UTC, with no file replaced.

`scripts/backtest.py polymarket-btc-monthly-favourites` ran the rule once through the contract replay (`open_familyoffice/betting/event_replay.py`), with the parameters in the thesis. No parameter was tried twice.

## The result

**Rejected.** The bankroll earned +0.5% a year from October 2024 to December 2026, against bills' +4.1% a year, with a Sharpe ratio of -0.18 and a drawdown of 20% (`backtests/polymarket-btc-monthly-favourites.json`). The deflated Sharpe ratio is 0.39 against the level of 0.95, StepM doesn't reject, and the mean excess over bills is below 0. Of 2,849 orders, 370 filled at later trades. Fees were 0.75% of the starting capital, and the mean gross exposure was 15.9%.

**The thesis did not hold.** A replay of the same fills gives 354 positions that resolved. Their favourites won 89.5% of the time, at a mean cost of 90.8c a contract with the fee. So the rule paid about what its wins were worth, and lost 0.4% on each dollar staked. That small loss hides a lucky trade. On 1 February 2025, the February market for one strike opened with a single trade of 5 contracts at 94c, and then traded at 12c to 18c all day. The rule read 94c as a favourite, filled at 13.5c, and the strike was hit: +638% on 2% of the bankroll. That trade was a stale print, not the bias. Without it, 353 positions lost 2.2% on each dollar.

| Positions, without the stale print | Count | Mean cost with fee | Won | Return on each dollar |
| --- | --- | --- | --- | --- |
| All | 353 | 91.0c | 89.5% | -2.2% |
| Upside strikes ("reach") | 192 | 91.0c | 92.2% | +1.0% |
| Downside strikes ("dip to") | 161 | 91.0c | 86.3% | -5.9% |
| Before May 2025 | 48 | 90.1c | 91.7% | +1.6% |
| From May 2025 | 305 | 91.2c | 89.2% | -2.7% |

Most positions (288 of 354) were the no side: the rule sold the long shot that Bitcoin reaches a far strike, or dips to one. On the upside it earned a little, which fits the thesis. On the downside it lost. The dips that the market priced at about 9c happened 14.3% of the time, in 140 positions. So the bias, if it is there, is smaller than the risk that Bitcoin falls further than its traders expect.

**After the source.** The source's sample ends in April 2025, and the spec gives no source dates, as the thesis says. After April 2025, 305 positions lost 2.7% on each dollar. Before it, 48 positions made 1.6%. So the edge did not hold after the source's date.

## What it had to do without

- **Quotes.** There is no historical order book, so the rule reads the last trade, which can be stale, as on 1 February 2025. A taker order fills only at later trades in which a taker bought the same side, within one day. So 2,479 of 2,849 orders did not fill.
- **Bitcoin's price.** The contract replay gives the rule only the contracts' trades. So the rule can't compare a strike's price with the chance, from Bitcoin's price and volatility, that Bitcoin touches it.
- **A short sample.** 26 months. The sample has no crisis window that the harness knows.
- **The fee.** The replay charges Polymarket's crypto fee of today on every fill. Polymarket charged no fee on most markets for much of the sample. Fees were 0.75% of the starting capital, much less than the loss.

The spec's `wanted` lists the order book and Binance's minute bars.

## The literature

Every source that the thesis cites has a review in `docs/literature/`. Two open issues already cover Polymarket's calibration: #983 (accuracy, skill and bias on Polymarket) and #1044 (whether Polymarket is well calibrated). No new literature issue was opened.
