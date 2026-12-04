# Buy the favourite side of Polymarket's monthly Bitcoin hit-price markets

Draw `draw-1203235635`: an explore draw for a monthly strategy in the prediction markets market. Its suggestions put Polymarket first, because no strategy trades it yet. The only Polymarket ticker was its daily Bitcoin up-or-down series, whose markets last a day. Polymarket also lists a monthly series, "What price will Bitcoin hit in March?" and the like, whose markets last a month. So this unit registers that series as a ticker, `POLYMARKET-BTC-MONTHLY`, and trades it. The strategy decides once a day, but each market it buys is one month's question. This thesis was written before any test, and before the series' data was read.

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
