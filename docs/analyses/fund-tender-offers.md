# Buying a fund while it buys back its own shares (2026-12-29)

`rights-offerings.md` shows that a fund's price falls while it sells new shares cheaply. A tender offer is the mirror image. The fund offers to buy back a part of its shares at a price near NAV, while they trade below it. Holders who want the offer must own the shares before it ends, so the price may rise until then.

## The rule TO1, fixed before any price is read

- **Offers:** each first filing on form `SC TO-I` from 2005 by a closed-end fund whose filing names a US stock exchange and the fund's symbol, with a stated expiry date within 90 days. Unlisted funds are left out.
- **Buy:** at the close of the second session after the filing date. **Sell:** at the close of the expiry date. An offer with fewer than 3 sessions between them has no trade.
- **The rule doesn't tender the shares,** because the part that the fund accepts isn't known. A real holder could tender, so this leaves out a gain.
- **Hedge, size and limit:** as RO2. Each position is 20% of the capital, with at most five at a time, and SPY, MUB, HYG and LQD as the hedge.
- **Costs:** as RO2: half of the measured spread, the commission with its minimum on USD 100,000, 2 bp for each ETF trade, and 1% a year to borrow the ETFs.
- **Check:** the same trade 60 and 120 sessions earlier must gain less than half as much.
- **Pass, all needed:** a monthly Sharpe ratio from 2018 of +0.6 or more, a t-statistic of 2 or more on the whole sample, and a ratio above 0 from 2023.
- **Portfolio:** if it passes, P20 is P19 with TO1 at the same 0.75% risk. The figure to beat is +1.96.

## Result of TO1: fails

322 offers for common shares by 166 funds since 2005. Offers for preferred shares were left out before any price was read, because they say nothing about the common shares. 12 funds have no prices.

| Monthly, after costs | From 2008 | t | From 2018 | From 2023 | Trades | Mean trade |
| --- | --- | --- | --- | --- | --- | --- |
| **TO1** | **-0.53** | **-2.3** | **-0.51** | **-0.82** | 217 | -0.6% |
| Costs doubled | -0.83 | -3.6 | -0.81 | -1.12 | 217 | -1.0% |

Before costs, the mean trade is -0.2% (t = -0.9), and the same trade 60 and 120 sessions earlier is +0.1%. The price has moved by the time that the offer is filed. Funds announce most offers weeks before. The short side of this rule isn't tested, because it would be chosen after the result.
