# Closed-end property funds, cheap against dear for themselves

Draw `draw-1229190751`: an explore draw for a monthly strategy in real estate. This thesis was written before any test. No strategy in real estate reads a fund's net asset value before this one.

## The claim

Five US closed-end funds own listed property shares: `RQI`, `RFI`, `RNP`, `NRO` and `IGR`. Each one's price moves around the value of the shares that it owns, and the gap tends to return to its own normal level. So each month, buy the two funds that are cheapest for themselves, and sell short the two that are dearest for themselves. The book earns more than Treasury bills, with little exposure to property prices.

## The mechanism

A closed-end fund has a fixed number of shares, and nobody can hand them back for their net asset value. So a holder who must sell takes the price that a buyer offers. Private investors hold most of these funds for their payouts, and they sell in a hurry when a payout is cut or property falls. The buyer who waits for the gap to close is paid by them. On the other side, investors who chase a high payout pay too much for a fund.

The five funds own much the same shares. So a long position in two and a short position in two others cancels most of the move in property prices, and leaves the move in the gaps. Few professionals trade it, because the funds are small and cost money to short.

**The reasons for doubt.**

- **Few funds.** With two funds on each side, one fund's own news is a quarter of the book.
- **The funds are not the same.** `RNP` holds preferred shares too, `IGR` holds property shares outside the US, and `RFI` borrows little. In a crash, the funds with more debt fall more.
- **Costs.** The measured spreads are 13 to 31 basis points, and the shorts pay 0.7% to 2.7% a year to borrow.
- **Half the capital is on each side,** so a gap that closes by 5 points on both sides pays only about 5% on the book.

## The sources

- [Patro, Piccotti and Wu (2017)](../../docs/literature/exploiting-closed-end-fund-discounts.md) sort US closed-end funds each month on their premium, and find that the cheap fifth beats the dear fifth by 14.9% a year before costs. The page read the draft of 2 October 2014. Its data end in December 2011. The article came out in June 2017.
- [`closed-end-fund-discounts-within-type`](closed-end-fund-discounts-within-type.md) is this repository's weekly rule on 220 funds, and it is a paper trade. It leaves out each type with fewer than 8 funds, so it should seldom hold a property fund. Its score is used here.

**What is known already.** The score comes from a rule that was chosen on data to December 2026, after four others. So the years after 2011 are new to the paper, but not to this idea. I read that unit's result before this thesis. I have not seen a return of any rule on these five funds. I did check their prices and net asset values for faults, and I saw the size of their gaps in some years.

## What the dependency graph says

None of the five funds has a research report. The report on [`VNQ`](../../docs/tickers/VNQ.md) says that the latest graph has no usable edge for it. The draw suggests no edge. The rule uses none, so it names no `edges`.

## The exact rule

- **Tickers:** `RQI`, `RFI`, `RNP`, `NRO` and `IGR`: the property funds in the basket [`closed-end-funds`](../baskets/closed-end-funds.yaml).
- **Horizon:** monthly, on daily bars.
- **Score:** the log of the price over the net asset value, less its mean over the last 252 bars, over its standard deviation in those bars. The sign is turned, so a high score is a cheap fund.
- **Book:** the two highest scores long and the two lowest short, with equal shares. Each side has half of the capital.
- **Buffer:** a position is traded only when its target is more than half of its size away from it, as in the weekly unit.
- **Benchmark:** Treasury bills, because the book holds as much short as long.

The parameters are 252 bars, two funds a side and a buffer of 0.5. No other value is tried.

## The result expected, and what refutes it

Expected: 2% to 4% a year over bills, a volatility near 6%, a Sharpe ratio near +0.4 over bills, and a drawdown under 20%, with the best years in 2008 and 2009.

The thesis is refuted if one of these is true:

- The mean return over bills is not above 0 by two standard errors.
- The deflated Sharpe ratio is below the harness's level, or StepM does not reject zero alpha.
- The mean return over bills is not above 0 after 2011, when the paper's data end.
- Without 2008 and 2009, the return over bills is not above 0.
