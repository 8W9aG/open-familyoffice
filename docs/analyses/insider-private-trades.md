# Private trades in Form 4 purchases

A purchase in [sec-insiders](../../registry/datasets/sec-insiders.yaml) means
that an insider reported buying shares. It does not establish that the insider
bought them on an exchange. This matters for a rule that reads purchases alone.
If both sides report on the same filing date, their shares cancel in net purchases.
The buyer still contributes the full amount to `buys`.

## How often purchases match sales

Of 100,980 purchases, 134 (0.13%) matched a sale by another owner.
For 14 of those purchases, sellers first reported the matching sale on a later date.
Removing the purchase on its filing date would use information that was
not yet public. None of the 1,128 purchases across the 149 issuer IDs in
`sp100-listed` matched. This uses the full basket of the
`insider-open-market-buyers` strategy, without its weekly membership filter.

I used the [SEC quarterly files](https://www.sec.gov/data-research/sec-markets-data/insider-transactions-data-sets)
from 2022 Q1 through 2026 Q1. To repeat the count, read each with
`insiders.filings`, group all quarters by issuer and call `insider_trades.counted`
once per issuer. Use no takeover calendar for this check of reported trades.
Keep trade dates from 1 January 2022 with positive shares, a positive
reported price and at least one reporting owner ID. Use the reported price
before unit corrections. Match a P acquisition to an S disposal with
the same issuer, trade date, price and share count. Require the two sets of owner
IDs to have no member in common. Count each matching purchase once. A sale filed after the last quarter is missing.
Two unrelated trades can match, especially in round lots. A transfer split
between several buyers can go undetected.

## Checks against daily bars

For 148 issuers with cached Alpha Vantage prices, 3,970 purchases had a
bar on the trade date and 84 did not. Among those with a bar, 949 prices
were below the low or above the high, 446 purchases exceeded daily volume
and 13 matched a sale. In total, 1,010 (25.4%) had at least one flag.

| Daily bar check | With matching sale | Without matching sale |
| --- | ---: | ---: |
| Neither | 3 | 2,960 |
| Price only | 2 | 559 |
| Volume only | 1 | 57 |
| Both | 7 | 381 |

These flags measure discrepancies. Different share classes, price units
and securities that do not trade on the same market can produce them.
The sample depends on local price coverage and includes SPFI. It cannot
estimate the share of all purchases that were private.

## South Plains Financial

From 2022 through 30 December 2026, SPFI insiders reported 14 purchases of
405,478 shares. Nine purchases accounted for 398,000 shares (98.2%). Each
of the nine filings described a private transaction and had a matching sale
by another owner. The other five purchases had none of the three flags.

| Flags on a purchase | Purchases |
| --- | ---: |
| Matching sale only | 1 |
| Matching sale and price outside the range | 2 |
| Matching sale and size above volume | 1 |
| All three | 5 |
| None | 5 |

The 23,000 shares bought on 11 August 2023 at $26.88 illustrate the limit
of the two market checks. The price was between $26.56 and $26.91 and the
volume was 30,437 shares. The [Form 4](https://www.sec.gov/Archives/edgar/data/1163668/000177528923000002/)
still described a private transaction.

To repeat this check, read the Form 4 and 4/A XML for CIK 1163668 with
`parse_filing`, then use `counted` across filings. Compare the transaction
date with the unadjusted daily low, high and volume from Alpha Vantage.
Check the footnotes of the matching filings for “private transaction”.

## Thirteen drug companies

[biotech-ten-pct-owner-buyers](../../registry/strategies/biotech-ten-pct-owner-buyers.md) and
[biotech-insider-net-buyers](../../registry/strategies/biotech-insider-net-buyers.md) read the
purchases of 13 drug companies (#5101). Small ones sell new shares to their large owners, and
such a purchase carries the code P too. From 2006 through 30 December 2026, insiders of the 13
reported 1,225 purchases, each counted once. None matched a sale by another owner. Of the
35 flagged, 33 had a price outside the day's range or a size above its volume, or both,
in the four companies below. The other two are a wrong date (ABBV) and a 401(k) plan (AMGN).

| Company | Purchases | Flagged | Offering or private, by the filing | Also by other documents |
| --- | ---: | ---: | ---: | ---: |
| KOD | 320 | 9 | 14 | 15 |
| OCUL | 75 | 6 | 7 | 10 |
| EYPT | 51 | 17 | 2 | 5 |
| REGN | 551 | 1 | 0 | 1 |
| The other nine | 228 | 2 | 0 | 0 |
| All 13 | 1,225 | 35 | 23 | 31 |

The flags and the footnotes disagree in both directions. EYPT has 13 purchases on 4 December
2023 at prices above the day's high of $22.44, and the filing calls them open-market
trades. Four of KOD's six purchases on 18 December 2026 were bought from two of its officers
in private, at $126.00. They have no flag. The officers reported their sales as totals, so no
sale matches a purchase.

Eight purchases were in an offering or private, but their filings don't say so. The company's
prospectus or 8-K gives the same price for seven of them. KOD first sold shares at $10.00 and
OCUL at $13.00. EYPT sold shares to EW Healthcare Partners at $1.10, and in an offering at $17.00.
For REGN, Sanofi bought 1,017,401 shares at $28.00. That is the price that the
[prospectus](https://www.sec.gov/Archives/edgar/data/872589/000095012310092368/y86999ae424b5.htm)
assumed, and 2.8 times the day's volume. No document that I read names Sanofi as a buyer.

These checks use Yahoo's daily bars with later splits undone, not Alpha Vantage's. To repeat
them, run `pull` and then `count --list` of `scripts/insider_offering_study.py`.

### What the two rules lose without them

A week changes when a rule's condition on insiders has another answer without the purchases.
For the second rule, this leaves out its trend condition. No other company has such a week.

| Company | Ten-percent rule: weeks open | Changed without the 23 | Changed without all 31 | Net-buyers rule: weeks open | Changed without the 23 | Changed without all 31 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| KOD | 218 | 46 | 72 | 208 | 46 | 72 |
| OCUL | 344 | 29 | 82 | 373 | 33 | 60 |
| EYPT | 87 | 13 | 39 | 302 | 13 | 50 |
| REGN | 261 | 0 | 17 | 212 | 0 | 25 |

I ran `biotech-ten-pct-owner-buyers` again at its record's time, with the same parameters. The
run with all its purchases gives the record's own numbers. The run without the 23 uses only
what each filing says on its own day, so one could trade it. But I settled the words that the
script looks for after I read the footnotes. The run without all 31 is a diagnostic,
because I sorted the other eight by hand.

| | All purchases | Without the 23 | Without all 31 |
| --- | ---: | ---: | ---: |
| Verdict | candidate | candidate | candidate |
| Return a year | 9.97% | 9.90% | 8.67% |
| Sharpe ratio | 0.47 | 0.50 | 0.46 |
| Deflated Sharpe ratio (bar: 0.95) | 0.984 | 0.989 | 0.982 |
| Exposure-matched null, p (bar: 0.05) | 0.001 | 0.002 | 0.006 |
| Maximum drawdown | −62.2% | −58.2% | −58.2% |
| Mean gross exposure | 31.6% | 29.3% | 27.4% |
| Excess over the benchmark, each period held | +0.0096% | +0.0031% | −0.0004% |

The verdict doesn't depend on these purchases. The small excess over the 13 stocks in the
periods held does: it is gone without them. Each deflated ratio counts one trial, and these
two runs aren't in the record's count. I didn't run `biotech-insider-net-buyers` again,
because it is rejected.

## Price sample

The following USD equities had one unambiguous SEC issuer ID per symbol
and one symbol per issuer in the local Alpha Vantage sample.

```text
ACNT ACTG AIM AMPG ANIX AP APRN ARCC ASGI ATOS AXR BANX BCAT BCSF BIOL BKEP
BLDR BNED BRW BW BXC CDTX CEE CEN CETX CFBK CHN CLIR CLRO CMCT CNOB CONNQ CTIC
CTLP CTSO CUBA DCTH DESLF DISH DLHC EAR EBTC EEX EMO ERNA FBC FGF FINS FMBM
FUNC FUND FXNC GAIN GALT GBDC GDL GECC GFF GILT GLIBA GRPN GRX HAFC HEPA HIX
HTGC IESC INSI IRL ITRM JEQ JGH JOF KLXE KTRA LFT LGL LGVN LXRX MLP MODV MPTI
MUX MVBF MXF NMCO NTG NWPP NXG NYC NYT OCCI OPCH OPP OXLC OXSQ PATK PAVM PCF
PDEX PGC PGTI PLBY PLSE PPC PRHI PSTV PTMN PW QMCO RAVE REED REEMF RENT RIV
RSF RUTH SANW SINT SMMF SMMT SNDA SNES SOHO SONN SOWG SPFI SPRO STKS STLY STXS
SWKH TGAN TPHS TRAW TRC TSI TULP UNTY UWMC VANI VATE VNCE WBA WHF WLMSQ XOMA
XTNT
```
