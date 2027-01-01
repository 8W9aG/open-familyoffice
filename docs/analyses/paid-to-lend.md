# Can options pay us the fee that short sellers pay? (2027-01-01)

Some shares cost 10% to 100% a year to borrow. `scheduled-leaks.md` shows that this fee takes the gain from a short sale of a fund that leaks value. This page tests the other side.

A holder buys the share and a put, and sells a call with the same strike and expiry. At the expiry, the holder gets the strike at any price of the share. The person who wants to be short can take the other side, and pays for it in the option prices. So the cost of the three parts should be less than the strike, by about the borrow fee. The trade needs no borrowed share and no forecast.

The rules are fixed here before any gap or return is computed. We looked only at the list of files and at the first quotes of two chains. The payoff is known at the start, so a count of the gaps is already the result.

## The rule

- **Dates:** the last session of each month.
- **Quotes:** the call and the put each have a bid above 0. The spread is at most 20% of the mid, or USD 0.10. Each has at least 100 open contracts.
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

## Result: CV1 fails, and its idea had the wrong sign

CV1 ran on 28,959 chains on 1 January 2027. Only 24 of them show a gain of 3% a year or more, in 16 years. The five largest include three from one day, 29 March 2018, so most are probably share and option prices from different minutes. That is too few trades for a rule.

**We made an error in the idea.** Short sellers who can't borrow buy puts and sell calls. So the put costs more and the call costs less. The holder of the share who buys the put and sells the call therefore pays the fee, and doesn't collect it. The chains agree. At mid prices, the holder would have paid 34.7% a year on `GME` in January 2021, and 26.8% on `DJT` in October 2024. On `AAPL` the figure is between -2% and +2%.

We don't run CV2 as it is written above, because it has the same error. Its data serves the next rule.

## The corrected rule, SF1

The buyer of a call who sells the put holds the fund at a later date, at a price that is lower by the borrow fee. That buyer also takes the fund's leak. The trade gains when the fee in the option prices is more than the leak. `scheduled-leaks.md` shows a mean fee of 12.9% for funds on one share, and a leak of about 4.2%.

We fix this rule before any return. We had seen the results of LK1 to LK5, the fees of one day, and the fee in the option prices of `SPXL`, `UPRO` and `SSO` on a few dates.

- **Funds:** each fund of CV2 that has a cheaper twin. The twin is the share or the plain fund that it follows. For funds on volatility futures, the twin is `VXX`. For oil funds it is `USO`, for bitcoin futures `IBIT`, for ether `ETHA`, and for China `FXI`. Gas has no twin, and option-income funds are out because of their large payouts.
- **Date:** the last session of each month, with the entry at the quotes of the next session's close.
- **Contracts:** the expiry from 20 to 120 days away. The strike is the nearest to the fund's price that has both quotes. The call and the put each have a bid above 0, and a spread of at most 20% of the mid or USD 0.10.
- **Fee in the prices:** the fund's price with interest at the bill rate to the expiry, less the strike, less the call's ask, plus the put's bid. We divide it by the fund's price and the time.
- **Leak:** the mean loss a year of the fund's price against its hedge, over the last 250 sessions, or at least 60. Only the past counts.
- **Edge:** the fee in the prices, less the leak, less the cost of the hedge. For a hedge sold short, the cost is its borrow fee and the bill rate, because the cash from the short sale earns nothing. We use 0.5% for a share or a plain fund and 3.3% for `VXX`.
- **Entry:** an edge of 5% a year or more at the next session's quotes. The expiry with the largest edge wins.
- **Hedge:** the twin, in the amount of the fund's sensitivity over the last 60 sessions. It trades at a close when it is more than 10% from its target.
- **Size:** at most five funds at once, each 20% of USD 100,000 divided by the sensitivity, in whole lots. The largest edges come first.
- **Costs:** the option's ask and bid, USD 0.65 for each contract, and for the hedge 2 basis points and at least USD 1 for each order.
- **Exit:** at the expiry, at the fund's close. The fund's spread is 5 basis points.
- **Value each day:** the strike and the fee move in a straight line to the expiry, with the fund at its close. At each month's end, the mid prices of the options replace this line where we hold them.
- **Pass:** the same as above: a monthly Sharpe ratio of +2.0 from 2018, a gain of 1% a year, a t-statistic of 2.5, and a gain in 2023 to 2026.

## Result: SF1 fails

It ran once, on 1 January 2027, on 8,820 chains from a list of 84 funds. A fund-month needs quotes and a past leak to count, and 5,066 of them from 56 funds have both.

| Years | Sharpe ratio, monthly | t | Gain a year |
| --- | --- | --- | --- |
| 2012 to 2026 | -0.60 | -2.3 | -0.50% |
| From 2018 | **-0.66** | -2.0 | -0.70% |
| From 2023 | -0.75 | -1.5 | -0.77% |

- **There is almost nothing to buy.** Only 94 fund-months pass at the first close, and 58 at the next. They give 29 trades in 15 years.
- **The prices hold no discount.** After the spread, the median fee in the option prices is between -6% and 0% in each year. The fees that the broker publishes don't show in prices that a buyer can get.
- **The entries are chance.** In nearly all of the 58 entries, the fee is about 0 or below. They pass because the fund gained on its hedge in the past year. That gain didn't last.
- **We compared two different numbers.** The leak of 4.2% in the rule's text is the fee with no gain for a short seller, who also loses interest. For a buyer, the median past loss of the funds on one share is between 11% and 65% a year.
- **The program passed its check.** On made-up prices with a fee of 25%, it found a gain near the planted one. With no fee, it found a loss.

**What the whole idea of leaks teaches:** each leak is real, and each has a price. The borrow fee, the option prices and the lost interest take it from both sides.

