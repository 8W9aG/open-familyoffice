# Every Masterworks painting, bought at its offering (#1710)

Masterworks sells shares in one painting at a time under Regulation A. It advertises the yearly returns of the paintings that it has sold. This study buys every painting that it has offered on SEC EDGAR, sold or not. It asks what a holder of all of them has now.

## Decisions

**A holder of every painting has earned less than Treasury bills, whichever way the unsold paintings are valued.** The study buys 556 paintings from 2019-05-10 to 2026-12-27. 36 have been sold and paid out.

| What is counted | Pooled yearly return | What a dollar became, mean |
| --- | --- | --- |
| The 36 sold paintings alone | 14.1% | 1.32 |
| All 556, the unsold ones at their cost | 0.6% | 1.02 |
| All 556, the unsold ones at Masterworks' last stated value | -2.2% | 0.93 |
| All 556, the unsold ones at that value less 20% | -7.0% | 0.79 |
| The same dollars in 3-month Treasury bills | 4.2% | 1.15 |

- **The harness rejects each of the three replays.** Each one has a negative excess return over bills after tax.
- **The market is data, not a strategy.** No strategy can hold a painting (`tradable: false`).
- **The sales are a selected sample.** They are 6.5% of the paintings. Masterworks chooses which paintings to sell, and when.

## The method

`scripts/masterworks_study.py` reads the `masterworks-edgar` dataset and DTB3 from a copy of the store. `open_familyoffice/art/replay.py` replays the rule day by day.

- **Buy.** Each offering gets 0.15% of the starting bankroll, at the offering price of 20 dollars a share, at the first midnight UTC after its terms were first public. The fraction is small so that the cash lasts for every offering. No order was missed.
- **Hold.** Nothing is sold before the painting is. Masterworks' bulletin board matches no orders, and Masterworks expects a very low volume there.
- **Receive.** The payment for each share comes in at the first midnight after the report that states it. It is after Masterworks' yearly fee and its share of the profit.
- **Value.** An unsold painting is held at its cost, at the last value that Masterworks stated, or at that value less 20%. The 20% is this repo's choice, to stand for the cost of a quick sale. A painting with no stated value yet stays at its cost.
- **Pooled return.** The internal rate of return of all the purchases, one dollar each, as if every purchase was made on one day.

**The sales were checked.** An offering circular of 2026-10-28 lists the 34 paintings sold by then. The dataset has all 34. The yearly return in a sale's report equals the one in that list for each of the 32 sales whose report states one. The report for Masterworks 003 states none, and the one for Series 507 gives a total return. Masterworks 138 and 197 paid out in December 2026, after the list.

## The results

**Every sale so far made money.** The lowest payment was 20.63 dollars on a 20-dollar share. The painting was held for 2.1 years on average, and bills returned 7.0% over the same times. The largest yearly returns come from sales within weeks or months: 789% a year is a payment of 23.79 dollars on 20.

**Most unsold paintings are worth less than their price, by Masterworks' own estimate.** 436 of the 520 unsold paintings have a stated value. For 323 of them (74%) it is below the offering price. The median is 0.89 of the price, the lowest 0.35 and the highest 2.15.

| Offered in | Paintings | Sold | Unsold with a value | Median value over price | Below the price |
| --- | --- | --- | --- | --- | --- |
| 2019 | 4 | 2 | 2 | 0.91 | 1 |
| 2020 | 28 | 10 | 18 | 1.01 | 9 |
| 2021 | 55 | 5 | 50 | 0.86 | 38 |
| 2022 | 109 | 6 | 103 | 0.83 | 90 |
| 2023 | 191 | 10 | 179 | 0.86 | 138 |
| 2024 | 67 | 2 | 64 | 0.98 | 39 |
| 2025 | 59 | 1 | 20 | 1.03 | 8 |
| 2026 | 43 | 0 | 0 | none | 0 |

**The fee explains part of it.** A painting usually costs about 90% of what its offering raises. The rest is Masterworks' expense allocation. So the art behind a 20-dollar share cost about 18 dollars.

**Sales pay more than the last stated value.** 28 of the sold paintings had a stated value before the sale. 22 of them paid more than it, and the median payment is 1.13 times it. This doesn't show that the stated values are too low for the rest, because Masterworks accepts only the offers that it likes.

## What to read with care

- **The stated values are Masterworks' own appraisals.** No one trades at them. Values from appraisals move too little and too late (Geltner 1991, <https://doi.org/10.1007/BF00161933>), so the volatility and the Sharpe ratio of a replay are not those of a traded asset.
- **The last values are from 2026-07-17.** Masterworks stated values about once a quarter until then, and EDGAR has none since.
- **The dates are those of the filings.** An offering closes weeks or months after its circular, and Masterworks counts its yearly returns from the closing. So the returns here are lower than the stated ones for a short holding.
- **The paintings are young.** 43 were offered in 2026. Masterworks says that it expects to hold a painting for 3 to 10 years.
- **An agreed sale can fail.** The buyers of the paintings of Series 474 and Series 402 did not pay. The study counts a sale only when the payment to the holders is reported. Two more sales, of Series 404 and Series 522, were agreed but not paid at the end of the study.
- **Not counted:** prices on the secondary market, which Masterworks shows only to its members, and the tax of each holder's country on a painting's sale. The harness taxes a gain as a chargeable gain in the UK.

The line for each painting, with its dates, its return and its last value, is in [masterworks.jsonl](masterworks.jsonl).
