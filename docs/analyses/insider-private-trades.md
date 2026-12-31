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
