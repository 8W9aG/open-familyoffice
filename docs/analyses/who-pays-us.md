# Who pays us, and why? A ranked list of sources to test (2026-12-29)

The search for a Sharpe ratio of 2.0 has gone from one idea to the next. The maintainer asked for a more systematic way. This page starts from what the portfolio needs, lists who gives up money and why, and rules out most ideas by arithmetic before a backtest.

## What the portfolio needs

P18 has a monthly Sharpe ratio of +1.79 from 2018. For sources that don't move together, squared ratios add up at the best sizes. The gap is 4.00 − 3.20 = 0.80. So it needs one new source with a ratio of about 0.9, or two of about 0.65. A weaker one lowers the ratio at equal risk.

## The five checks, before any backtest

1. **Payer:** a named group gives up money for a reason that will last.
2. **Costs:** the gain in published work, or by arithmetic, is well above the measured cost of the trades.
3. **New:** it isn't a risk that P18 holds, and the registry has no strategy on it.
4. **Lasting:** it isn't only a published pattern that others can trade away at any size.
5. **Proof:** free data covers enough events to tell a ratio of 0.6 from 0.

## The list

The registry counts are of the strategies on `main` that name the idea.

| Rank | Source | Who pays, and why | In the registry | Weak point |
| --- | --- | --- | --- | --- |
| 1 | **Odd lots in tender offers** | A company buys back shares at a premium. Holders of 99 shares or fewer are bought in full, and others only in part. Large funds can't use this | 0 | Tiny: 99 shares an offer |
| 2 | **Closed-end funds with an end date** | Holders sell below the net asset value, although the fund will pay that value on a known date | 0 | Few funds. It is near to C5 |
| 3 | **Fallen angels** | Funds that may hold only investment-grade bonds must sell a bond when it is cut to junk | 0 | It moves with credit, which P18 holds |
| 4 | **Tax selling in closed-end funds** | Private holders sell losers in December to cut their tax, and buy again in January | 0 | One trade a year, so proof is slow |
| 5 | Rights offerings (`rights-offerings.md`) | Holders who can't or won't use their rights sell them cheaply | 0 | Data must be read by hand |
| 6 | Option prices that lead stocks | Traders without the news | 5, on single tickers | Published in 2010. Its test is running |
| | Merger arbitrage, credit funds, index deletions, preferred pairs, SPACs, trend, style premiums | | | Tested in this search, and failed |
| | Volatility premium, betting, prediction markets, calendar effects, carry | | Many | Covered already |

# Rank 1: odd lots in tender offers

In a tender offer for its own shares, a company names a price, or a range for an auction, and a number of shares. When holders offer too many, it buys only a part from each. Many offers make an exception: a holder of fewer than 100 shares who tenders all of them is bought in full. The price is above the market at the start. So a small buyer can buy 99 shares and hand them in, with almost no risk of being cut back.

## The rule O2, fixed before any price is read

- **Offers:** each first filing on form `SC TO-I` from 2005, for cash, for the common stock of a company on a US exchange, whose text gives priority to odd lots. Funds and offers for options or notes are left out.
- **An offer only to holders on a record date before the filing** is left out, because a new buyer can't use it.
- **Buy:** 99 shares at the close of the first session after the filing date, when that close is at least 1% below the fixed price, or at least 1% below the **middle** of the auction's range.
- **Sell:** the company pays the final price for all 99, on the fifth session after the offer ends. The final price comes from the company's last amendment. When an offer is withdrawn, the shares are sold at the close of the next session.
- **When the final price can't be found,** the event uses the **lowest** price of the range.
- **Costs:** USD 1 for the purchase, half of a spread of 20 basis points, and nothing for the tender. A fee of USD 30 for each tender is a stress, because some brokers charge one.
- **Book:** USD 100,000, with cash in bills. The gain is in dollars, so the book's size sets the ratio of the return, not the Sharpe ratio.
- **Pass, all needed:** from 2018, a monthly Sharpe ratio of +0.9 or more, a return above 0 by three standard errors, a return above 0 from 2023, and still a return above 0 with the fee of USD 30. The bar is higher than usual, because a source this small must be nearly sure to be worth its work.
- **Portfolio:** P18 with O2 at its real size in dollars on USD 100,000, with no change of scale.

## Limits known before the test

- **It doesn't grow.** At 99 shares an offer, a book of USD 1,000,000 earns the same dollars. So it can only help a small portfolio.
- **The account of the maintainer may treat tenders differently.** The broker's terms weren't read.
- **One account, one odd lot.** The rule assumes one.

# Rank 3: fallen angels

It comes before rank 2, because its test needs only four funds. The registry has no strategy on it.

A bond cut from investment grade to junk must be sold by many funds and insurers, whatever its price. Ellul, Jotikasthira and Lundblad (2011) show that this pushes prices down, and that they recover. A fund that buys only such bonds collects the recovery with almost no trades of our own.

## The rule R10, fixed before its prices are pulled

- **Long:** ANGL (VanEck) and FALN (iShares) in equal weights, reset each January. FALN joins on its first price.
- **Short:** HYG and IEF. Each month, a regression of the weekly returns over bills on those of HYG and IEF, over the last 104 weeks, gives the two sizes. They start in the next session. So what is left is the gain over other junk bonds with the same risk.
- **Costs:** 2 basis points on each trade of a hedge, and a borrow fee of 1% a year on HYG and 0.5% on IEF.
- **Capital:** the long side plus both hedges.
- **Pass, all needed:** from 2018, a monthly Sharpe ratio of +0.6 or more and a return above 0 by two standard errors, and a return above 0 from 2023. The ratio must be 0.6 and not 0.4, because a weaker member lowers P18.
- **Known before the test:** these funds are known to have beaten HYG over their lives. It isn't a blind test.

## Result of R10: fails

| Monthly, after costs | From 2018 | t | From July 2021 | From 2023 | Without 2020 |
| --- | --- | --- | --- | --- | --- |
| **R10** | **+0.01** | **0.0** | **-0.34** | **-0.60** | **-0.29** |
| The two funds, not hedged | +0.23 | 0.7 | -0.14 | +0.34 | +0.08 |

Most of the gain over other junk bonds came in 2016 (13.9%) and 2020 (6.3%). There has been none since 2021. The funds buy at each month's end, so part of the forced selling may be over by then.

# Result of O2, odd lots: fails

631 offers since 2005 give priority to odd lots. The terms of 500 could be read. 316 had a price that fits, came before no record date, and were for common stock. The rule bought 132 of them.

| Monthly, after costs, on USD 100,000 | From 2005 | From 2018 | t from 2018 | From 2023 |
| --- | --- | --- | --- | --- |
| **O2** | **+0.62** | **+0.39** | **1.2** | **+0.10** |
| With a fee of USD 30 for each tender | +0.39 | +0.24 | 0.7 | -0.13 |
| The lowest price of the range for all | -0.04 | -0.16 | -0.5 | -0.05 |
| Without the best five | +0.51 | +0.26 | 0.8 | +0.10 |

- **The idea works on each trade, and it is too small.** 86% of the trades gain, with a mean of USD 85 and a median of 4.2%. But there are about six a year, and the shares can fall while the offer is open. The return is 0.4% a year on USD 100,000.
- **P18 with it is +1.84, and +1.79 without.** It isn't added, because it failed its own test.
- **The data was repaired twice.** The first run gave +0.74 from 2018. It had prices that belonged to other companies, such as Loews in place of Liberty Media, and offers of Imperial Oil in Canadian dollars. The second run still had two offers of Imperial Oil, and gave +0.60. The rule didn't change. Each repair lowered the result.
- **Before any return was computed,** the first reader of final prices was found to take the top of the range from the standard text. It was replaced by one that needs a sentence saying that the shares were bought at that price.
- **139 offers have no price that fits,** and 80 symbols are missing at the provider. Offers of small companies can have larger premiums, so the true figure may be higher. No free source for them was found.

## E1: funds with an end date, fixed before the test (2026-12-29)

No return of this rule was computed before this section was committed. Only the price and NAV files were pulled, to see that they exist.

- **Who pays:** a holder who sells below NAV, although the fund plans to pay the NAV on a known date.
- **Funds:** 41 US closed-end funds with an end date in their name or their first filings. The list includes funds that have closed, and funds whose holders later voted to drop the date. A fund with no NAV on Alpha Vantage is left out, and the result names it.
- **Buy:** on a week's last session, a fund with 0.1 to 3 years left, when its discount divided by the years left is 1.5% a year or more. The trade fills at the next close. Each purchase is 15% of the capital, and all purchases together are at most 100%.
- **Sell:** at the fund's last listed close, or at the first stated end date when the fund still trades. No fund is bought twice.
- **Hedge:** short IEF, HYG and MUB. The sizes come from a regression of the NAV's weekly returns on theirs over the last 504 sessions, with no negative size. They are set at each purchase and each month.
- **Costs:** 15 bp for each fund trade, 2 bp for each ETF trade, and a borrow fee of 0.5% a year on IEF and 1% on HYG and MUB. Double fund costs are the stress.
- **Pass:** a monthly Sharpe ratio from 2018 of +0.6 or more, a t-statistic of 2 or more on the whole sample, and a ratio above 0 from 2023. A pass adds it to P18 with the same past-only sizes.
- **Weak point, known now:** few funds are held at one time, and most of them hold high-yield or municipal bonds.

## Result of E1: fails

33 of the 41 funds have a NAV. The rule bought 27 of them. BGIO, JHAA, JEMD, ETX, FIV, FTHY, IHIT and IHTA are left out.

| Monthly, after costs | From 2015 | t | From 2018 | From 2023 |
| --- | --- | --- | --- | --- |
| **E1** | **+0.25** | **0.9** | **+0.11** | **+0.12** |
| Double fund costs | +0.22 | 0.8 | +0.08 | +0.09 |
| No fund costs | +0.27 | 0.9 | +0.13 | +0.14 |

- **The gap closes when the fund keeps its date.** 14 of the 27 funds ended within 0.5% of their NAV. The funds whose holders dropped or moved the date kept a gap of 2% to 11%.
- **The gain is too small for its risk.** The rule earns 1.0% a year, with a volatility of 4.7%. The three ETFs don't hedge the holdings well enough, above all in March 2020.
- **Trading costs aren't the cause.** With no fund costs, the result is almost the same.

## T1: year-end tax selling in closed-end funds, fixed before the test (2026-12-29)

No return of this rule was computed before this section was committed. The fund data was used before, in C1 to C5 of `closed-end-fund-discounts.md`.

- **Who pays:** a holder who sells a losing fund in December to claim the tax loss, below its usual gap to NAV. Starks, Yong and Zheng (2006) report the effect in municipal bond funds.
- **Funds:** the 221 funds of C1, with their prices and NAVs.
- **Buy:** on the last session up to 14 December, take the funds whose price is lower than at the end of the last year, and whose gap to NAV has fallen since then. Of those, buy the ones in the fifth of all funds with the lowest price change in the year. The trade fills at the next close, in equal weights, with all the capital. With fewer than 5 funds, there is no trade.
- **Sell:** at the close of the last session of January.
- **Hedge:** short SPY, MUB, HYG and LQD. The sizes come from a regression of the basket's weekly NAV returns on theirs over the last 252 sessions, with no negative size.
- **Costs:** the real spreads of C5 plus the commission, 2 bp for each ETF trade, and a borrow fee of 1% a year on the hedge. The first trade is in December 2008, when all four ETFs have a year of prices.
- **Control:** the same rule, with the decision on the 14th of each other month from February to November, held as long. The December trade must earn more than the mean of these.
- **Pass:** a monthly Sharpe ratio from 2018 of +0.6 or more over all months, a t-statistic of 2 or more on the whole sample, and a ratio above 0 from 2023. The rule holds funds for seven weeks a year, so one year is one trial.

## Result of T1: real, but fails

| Monthly, after costs | From December 2008 | t | From 2018 | From 2023 |
| --- | --- | --- | --- | --- |
| **T1** | **+0.57** | **2.4** | **+0.44** | **+0.77** |

- **The effect is real in these years.** The rule traded in 16 of 18 years, and 14 of the 16 gained. The mean trade made 3.8%, but December 2008 alone made 30.9%. The control trades of the other months made -0.27% on average.
- **It misses the bar of +0.6 from 2018.** It holds funds for seven weeks a year.
- **P18 already earns it.** In T1's own months, its correlation with C4 is +0.61, and with P18 it is +0.72. P18 with T1 at the same risk is +1.79, and +1.79 without. It isn't added.
- **The funds are ones that still existed in 2026,** which makes the result look better than it was.

# Rank 5: rights offerings of funds

A fund sells new shares to its own holders at a discount, through rights with a short life. Holders who don't use the rights lose value to those who do. Many who do use them sell shares, or sell short, to pay for the new ones. So the price tends to fall until the rights expire, and may recover after that.

## RO1, fixed before the test (2026-12-29)

No price around these events was read before this section was committed. The list of offers was still being read from filings.

- **Offers:** each final prospectus (forms 497 and 424B) of a closed-end fund or a business development company since 2003, for a rights offering with a record date and an expiry date within 90 days. The symbol comes from the SEC's list, or from the filing for a closed fund.
- **Short leg:** sell the fund short at the close of the second session after the later of the filing date and the record date. Buy it back at the close of the expiry date. An offer with fewer than 3 sessions between them has no short leg. The sale comes after the record date, because a short seller must hand over the rights when the shares lose them, and free prices don't show that cost.
- **Long leg:** buy the fund at the close of the session after the expiry date, and sell it 21 sessions later.
- **Hedge:** SPY, MUB, HYG and LQD, on the other side. The sizes come from a regression of the fund's weekly returns on theirs over the 252 sessions before the trade, with no negative size.
- **Size:** 20% of the capital for each position, with at most five positions at a time, first come first served.
- **Costs:** 20 bp for each fund trade, 2 bp for each ETF trade, 10% a year to borrow a fund, because such funds are in demand, and 1% a year to borrow an ETF.
- **Pass, all needed:** a monthly Sharpe ratio from 2018 of +0.6 or more, a t-statistic of 2 or more on the whole sample, and a ratio above 0 from 2023. Each leg is also reported alone, but neither can pass alone.
- **Then:** if it passes, its correlation with C4 decides whether it adds to P18, because C4 also trades these funds.
