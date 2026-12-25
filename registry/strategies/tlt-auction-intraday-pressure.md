# Long-term Treasuries short in the hours before a long-bond auction and long after it

Draw `draw-1203214920`: an explore draw for an hourly strategy in the bond market. I wrote this thesis before any test.

## In brief

- **Claim:** Long-term Treasuries fall in the hours before a long-bond auction and rise in the hours after its results.
- **Rule:** On each 10-, 20- and 30-year auction day, hold `TLT` short from 10:30 to 12:30 ET and long from 13:30 to 16:00 ET, else bills.
- **Result:** Sharpe -0.09 and +1.5% a year, against bills' +1.8% a year, from 2002 to 2026, with a drawdown of 12%; rejected.

## The claim

On the day of each 10-year note, 20-year bond and 30-year bond auction, `TLT` (iShares 20+ year Treasury bond ETF) falls in the hours before the 13:00 ET auction close and rises in the hours after the results come out. A book that holds `TLT` short before the auction and long after it, and three-month bills at all other hours, earns more than bills.

## The mechanism

Primary dealers must take up the part of each auction that end investors do not bid for. They have limited room to carry this risk. So before the auction they sell or short the on-the-run securities, to make room and to hedge the bonds that they will get, and yields rise. After the results come out, they sell the new bonds on to end investors and cover their hedges, and yields fall back. Investors who must buy or sell on auction day, and the dealers' order flow, pay this temporary price concession. A trader who supplies liquidity against it earns the concession. The trader takes the risk of news inside the window.

## The sources

- Fleming, Liu and Nguyen (2026), "Intraday Price Pressure and Order Flow Around U.S. Treasury Auctions", Federal Reserve Bank of New York Staff Report 1188, published March 2026 and revised October 2026. They use one-minute interdealer data (GovPX, then BrokerTec) on the on-the-run security around 1,684 auctions of the next security in each maturity segment, from 25 January 1991 to **31 July 2024** (the sample end). In the 180 minutes before the auction close, yields rise by 0.36 to 0.63 bps for most maturities. In the 180 minutes after the results come out, they fall by 0.28 to 0.77 bps. The price pressure is about 1.3 bps for the 2-year note and more than 17 bps for the 30-year bond. On control days, the same windows show no change. The pressure was largest in 2007 to 2014. It was smallest after 2014, at 0.3 to 0.9 bps in yield, but it did not go away.
- Lou, Yan and Zhang (2013) find the same cycle over the days around each auction. `tlt-post-auction` and `tlt-auction-cycle` test that daily cycle on `TLT`, and both are rejected. Fleming, Liu and Nguyen find that the six-hour window holds about a quarter of the 10-day effect, and that the 10-day effect weakened markedly after 2014. This unit tests only the six-hour window, where the effect is cleanest. It is a new rule at a new horizon, so it starts its own family.

The source's sample ends on 31 July 2024. Yahoo's hourly bars of `TLT` start about two years before today, near December 2024. So the whole test is after the source's sample.

## The exact rule

- Tickers: `TLT`. Events: macro-calendar `auction.note-10y`, `auction.bond-20y` and `auction.bond-30y` (reopenings included), each at its competitive close, usually 13:00 ET. Treasury announces each auction days before it.
- The rule acts at the start of each hourly bar. Its order fills at the close of that bar and is held to the close of the next bar.
- **Short:** when an auction close is more than 2 and at most 4 hours after the bar's start (`before` 4 hours and not `before` 2 hours). On a 13:00 auction, these are the 09:30 and 10:30 bars, so `TLT` is held short from 10:30 to 12:30 ET.
- **Long:** when an auction close is at most 1 hour after the bar's start, or at most 2 hours before it (`before` 1 hour or `after` 2 hours). On a 13:00 auction, these are the 12:30, 13:30 and 14:30 bars, so `TLT` is held long from 13:30 to 16:00 ET.
- From 12:30 to 13:30, the hour that holds the auction and its results, the book is flat. At every other hour it holds three-month bills.
- Score: long condition minus short condition. Sizing: `side: sign`, equal weights, gross 1. Benchmark: cash (DTB3).
- Parameters: `short_from: 4`, `short_to: 2`, `long_lead: 1`, `long_trail: 2`. I chose them once from the bar times. I will not tune them.

## The result expected, and what refutes it

- Expected: a positive mean return on auction days and a Sharpe above bills'. The paper's post-2014 pressure on long bonds is a few bps of price for each auction, and the rule trades four times on each of about 36 auction days a year. So the edge is small next to `TLT`'s spread and the harness's costs. Two years give about 70 auctions, so the test has little power.
- Refuted: a mean return on auction days at or below zero after costs, or a Sharpe at or below bills'. A negative mean before costs refutes the mechanism itself at the ETF level.

## The result

`uv run python scripts/backtest.py tlt-auction-intraday-pressure` ran the rule on Alpha Vantage's hourly bars of `TLT` from 30 July 2002 to 2 December 2026 (42,779 hourly periods). The thesis expected about two years of Yahoo's bars. The harness found 24 years of bars, so the test has much more power than the thesis said.

- Net of costs: +2.6% a year against bills' +1.8% a year, a Sharpe of +0.32, and a drawdown of 9.0%. `TLT` is held in 6.6% of hours.
- **Verdict: rejected.** The deflated Sharpe ratio is 0.941, below the level 0.95, over 1 trial. StepM rejects a zero alpha at a family-wise error of 10%, and the mean excess over bills after costs is above zero. Costs take 35% of the Sharpe ratio. The tax check fails because the rules here do not cover short positions, so the result is before tax.
- **After the source:** no. Before the sample end (31 July 2024), the hourly Sharpe is 1.03 and the mean excess over bills is +0.6 bps an hour. After it, over 4,109 hours and 84 auctions, the mean excess is −1.0 bps an hour.

The excess over bills of each held bar, in bps for each auction, shows where the result comes from. The 09:30 and 12:30 bars hold most of the costs of the trades (to go short, and to cover and go long).

| Period | Auctions | Short 10:30 | Short 11:30 | Long 13:30 | Long 14:30 | Long 15:30 | Cost bars |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2002 to 2014 | about 198 | +3.0 | +3.8 | +4.5 | +0.5 | +1.8 | −3.2 |
| 2015 to July 2024 | about 283 | +1.1 | +0.7 | −1.8 | −0.2 | +3.0 | −1.8 |
| August 2024 to 2026 | 84 | −0.6 | −0.9 | −1.3 | +0.6 | −0.4 | −2.2 |

**The thesis held before 2015, and not after the source.** Up to 2014, both legs earned about 7 bps for each auction, so `TLT` fell into the auction and rose after it as the paper says. From 2015 to the paper's sample end, the two legs earned about 3 bps together, about what the trades cost. After the sample end, both legs lost. This agrees with the paper's own finding that the pressure was largest in 2007 to 2014 and much smaller after 2014. On `TLT`, after costs, too little of it is left to trade. The yearly excess was above zero in 13 of 25 years. It was below zero in 2024, 2025 and 2026.

## What it had to do without

- The paper measures the on-the-run note or bond in the interdealer market, minute by minute. `TLT` holds bonds of 20 years and more, most of them off the run, and its hourly bars set the windows. The short leg starts at 10:30, not 10:00, and the long leg starts at 13:30, not 13:01, so the rule misses the first half hour after the results.
- The auction close is taken as 13:00 ET when a source gives no time (`auctions.py`).
- The harness charges `TLT`'s range-estimated spread on each of four trades on each auction day. The paper's effect is before costs.
- The wanted dataset is one-minute BrokerTec data on the on-the-run securities, recorded under `wanted` in the spec.

## Literature issues opened

- Issue #1810: Fleming, Liu and Nguyen (2026), "Intraday Price Pressure and Order Flow Around U.S. Treasury Auctions". Lou, Yan and Zhang (2013) is already covered by #1376.
