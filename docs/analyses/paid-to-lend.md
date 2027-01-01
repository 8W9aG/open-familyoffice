# Can options pay us the fee that short sellers pay? (2027-01-01)

Some shares cost 10% to 100% a year to borrow. `scheduled-leaks.md` shows that this fee takes the gain from a short sale of a fund that leaks value. This page tests the other side.

A holder buys the share and a put, and sells a call with the same strike and expiry. At the expiry the holder gets the strike, whatever the share's price is. The person who wants to be short can take the other side, and pays for it in the option prices. So the cost of the three parts should be less than the strike, by about the borrow fee. The trade needs no borrowed share and no forecast.

The rules are fixed here before any gap or return is computed. We looked only at the list of files and at the first quotes of two chains. The payoff is known at the start, so a count of the gaps is already the result.

## The rule

- **Dates:** the last session of each month.
- **Quotes:** the call and the put each have a bid above 0, and a spread of at most 20% of the mid or USD 0.10. Each has at least 100 open contracts.
- **Contracts:** a strike from 80% to 120% of the share's price, and an expiry from 20 to 120 days away.
- **Cost:** the share at its close and 2 basis points, the put at its ask, less the call at its bid. Each option contract costs USD 0.65, and the share order has a minimum of USD 1. The exercise at the end is free.
- **Gain:** the strike less the cost, over the cost, a year, less the bill rate. Payouts of the share count as 0, because the holder of the call can take the share before one.
- **A wrong price:** at least three strikes of that expiry must show a gap at mid prices of the same sign, and the largest gain allowed is 150% a year. The price of the share must be inside the range of the strikes.
- **Choice:** the strike and expiry with the largest gain a year for each share. It must be 3% a year or more.
- **Size:** at most five trades at once, each at most 20% of the account of USD 100,000, in whole lots of 100 shares. The largest gains come first. The rest of the capital earns the bill rate.
- **Entry:** at the quotes of the next session's close, if the gain at those quotes is still 3% or more. If not, there is no trade.
- **Exit:** at the expiry. An early exercise of the call pays the strike sooner, so we don't count that gain.
- **Value each month:** the share's close with the mid of both options, at the last session of each month.

## The two tests

| Test | Shares | Data |
| --- | --- | --- |
| CV1 | the 150 with the most trading at each month's end, those that later closed also | chains we hold, September 2010 to November 2026 |
| CV2 | funds that leak value: the short side of LK1 to LK5, and funds on volatility, gas, oil and bitcoin futures | chains to pull, from 2012 |

## A pass

- a monthly Sharpe ratio over bills of +2.0 or more from 2018, after all costs. The payoff is fixed, so a low ratio would show a fault in the idea.
- a gain over bills of 1% a year or more on the whole account. A smaller gain isn't worth the work, whatever its ratio is.
- a t-statistic of 2.5 or more, and a gain in 2023 to 2026.

## Limits known before the test

- **The quotes are from the end of the day.** The share and its options can be some minutes apart. The entry at the next session checks that the gap lasts.
- **Three orders at once:** a true order can fail to fill at the quotes shown.
- **CV1 has the shares with the most trading,** and few of those are costly to borrow.
- **CV2 has funds that we knew by name,** as in `scheduled-leaks.md`. The payoff doesn't depend on the fund's price, so this matters less here.
- **The date of a payout:** we leave each payout out, so a fund with large payouts shows a gain that is too low.
