# Do holders of royalty trusts look at the last payout and not at the next one? (2026-12-31)

A US royalty trust owns a share of the income from old oil and gas wells, and passes it on. Its payout follows the oil and gas prices of earlier months. So the next payout can be estimated before the trust announces it. Many holders want income, and can look only at the last payout. This page fixes a rule before any share return is read for it. The rule runs once.

## The check before the rule, with no share prices

The forecast uses the monthly means of oil and gas prices up to the month before the announcement, and the trust's own past payouts. Each forecast uses only earlier payouts of that trust, after its first 24 rows of data.

- The next payout moved in the forecast direction 72% of the time, on average over 18 trusts. This counts only changes above 2%.
- Oil and gas prices improved the forecast for 14 of the 18. Two of the other four earn from iron ore, and one of them from land.
- The mean share of the change that the forecast explains rose from 1% to 10%. It is 20% to 37% for the best trusts.

## The rule RT1

- **Trusts:** the 16 US oil and gas trusts with a history of payouts at our price source: `SJT`, `SBR`, `CRT`, `MTR`, `BPT`, `WHZ`, `ECT`, `CHKR`, `VOC`, `MVO`, `PVL`, `HGT`, `ROYT`, `NRT`, `MARPS` and `PRT`. Seven of the names that we asked for have no usable data.
- **Signal at each month's end:** the forecast change of the next payout, from the model above, fitted on payouts before that day. A trust needs 24 rows of data. A trust that has missed payouts for more than 2.5 times its usual gap is left out.
- **Limits:** a price of USD 1 or more, and a mean traded value of USD 100,000 a day over 60 sessions. At least six trusts must qualify.
- **Trade:** at the close of the first session of the next month. Buy the third with the highest forecasts, and sell short the third with the lowest. Each side is 50% of the capital, in equal parts.
- **Costs:** the half spread that our US model estimates, with the commission, on each change of position. The borrow costs 5% a year. That is a guess, and some trusts can cost much more.

## A pass

- a monthly Sharpe ratio of +0.6 or more from 2018, after costs.
- a t-statistic of 2.5 or more over all years. This is one of a list of six ideas, so the bar is above 2.
- a ratio above 0 before 2018, and above 0 from 2023.
- the buys alone must beat the mean trust, because the borrow is uncertain.

## Limits known before the test

- **The list holds the trusts that have data today.** Some that ended are in it, and some are missing.
- **The share price moves with oil too.** The market can know the forecast already. The test shows whether it does.

## Result: RT1 fails

The test runs from March 2007 to December 2026, with 7 to 13 trusts a month.

| | All years | Before 2018 | From 2018 | From 2023 |
| --- | --- | --- | --- | --- |
| **RT1 after costs** | **−0.45 (t −2.0)** | −0.63 | −0.33 | −0.73 |
| RT1 before costs | +0.05 (t +0.2) | −0.04 | +0.14 | −0.22 |
| The buys against the mean trust | +0.10 (t +0.4) | +0.04 | +0.15 | −0.33 |

- **The market knows the next payout.** The forecast is right about the payout and says nothing about the share. So the holders, or the traders between them, do the same sum.
- **The costs make it worse.** They take 7.4% a year before the borrow, because the forecasts change and the trusts are small.
