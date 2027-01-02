# Old companies in the basket of new listings

The basket [`new-listings`](../../registry/baskets/new-listings.yaml) is for companies that are new to the US market. It took a stock's first price at Alpha Vantage as its listing. That date is wrong when an old company gets a new symbol, and when the vendor's prices start late. So 72 of its 832 stocks were not new, and they left the basket on 2027-01-02 ([#5221](https://github.com/8W9aG/open-familyoffice/issues/5221)).

## The rule

It was written down before any rerun, and without a look at the return of any trade. A stock leaves when its holders already had a listed operating company:

1. **The same company was listed already.** The vendor's prices start late, or the company changed its name or its symbol.
2. **It is another class of a company that was listed.**
3. **It is a successor.** In a merger or a reorganisation, the shares of a listed company became its shares. At least half of the value came in those shares.

These stay, because their shares were new to the US market:

- companies with a public offering or a direct listing
- spin-offs, unless the third test applies
- companies that merged with a blank-check shell
- companies whose old shares were cancelled in a bankruptcy
- foreign companies on their first US listing

## How they were found

- **SEC's index of filings, 2009 to 2026:** the filings near each stock's first price. A successor files an 8-K12B or 8-K12G3, and a spin-off files a Form 10. A new listing has a prospectus.
- **Each company's own history at the SEC:** its former names, and its first registration on an exchange.
- **Alpha Vantage's dead symbols:** 751 that ended within days of a listing. A match is a last close within 3% of the new stock's first price.

**What it can miss.** The third test rests on a reading of each merger, and a few are close. `VTRS` is one: it was split from Pfizer, and Mylan's shares became its shares on the same day. `DRS` is another: RADA's holders got about a fifth of the company. A stock with an unclear name at the SEC could also hide a predecessor.

## The stocks that left

### The vendor's prices start late

| Ticker | Company | Counted as listed | First SEC filing found |
| --- | --- | --- | --- |
| `ABVT` | ABOVENET INC | 2010-12-02 | 1997-08-14 |
| `AMSG` | Amsurg Corp | 2016-01-04 | 1997-08-14 |
| `APOL` | Apollo Education Group Inc | 2016-01-04 | 1995-06-28 |
| `CKEC` | Carmike Cinemas Inc | 2016-01-04 | 1994-05-13 |
| `CKH` | SEACOR Holdings Inc | 2018-01-29 | 1994-02-04 |
| `CYNO` | Cynosure Inc | 2016-01-04 | 2005-08-11 |
| `EPIQ` | EPIQ Systems Inc | 2016-01-04 | 1997-01-31 |
| `HAR` | Harman International Industries | 2016-01-04 | 1994-02-11 |
| `IM` | Ingram Micro Inc | 2016-01-04 | 1996-07-19 |
| `ININ` | Interactive Intelligence Group Inc | 2016-01-04 | 1999-05-28 |
| `KBW` | KBW Inc | 2010-12-15 | 1998-08-14 |
| `KFN` | KKR Financial Holdings LLC | 2010-02-16 | 2005-04-15 |
| `LGF` | Lions Gate Entertainment Corp. USA | 2016-01-04 | 2001-07-24 |
| `LOCK` | Lifelock Inc | 2016-01-04 | 2012-08-28 |
| `LXK` | Lexmark International Inc | 2016-01-04 | 1996-08-08 |
| `MENT` | Mentor Graphics Corp | 2016-01-04 | 1994-03-31 |
| `NILE` | Blue Nile Inc | 2016-01-04 | 2004-03-11 |
| `NRF` | NorthStar Realty Finance Corp | 2016-01-04 | 2004-04-21 |
| `QUNR` | Qunar Cayman Islands Ltd | 2016-01-04 | 2013-09-30 |
| `SCAI` | Surgical Care Affiliates Inc | 2016-01-04 | 2013-09-05 |
| `STRZA` | Starz | 2016-01-04 | 2011-06-02 |
| `TUBE` | TubeMogul Inc | 2016-01-04 | 2014-03-26 |
| `VA` | Virgin America Inc | 2016-01-04 | 2014-07-28 |
| `VASC` | Vascular Solutions Inc | 2016-01-04 | 1999-07-30 |
| `YDKN` | Yadkin Financial Corp | 2016-01-04 | 2006-08-14 |

### The same company, with a new name or symbol

| Ticker | Company | Counted as listed | Before |
| --- | --- | --- | --- |
| `ABUS` | Arbutus Biopharma Corp | 2015-08-03 | Tekmira Pharmaceuticals |
| `AMBR` | Amber International Holding Limited | 2025-03-13 | iClick Interactive |
| `APLP` | Archrock Partners LP | 2015-11-04 | Exterran Partners (`EXLP`) |
| `AX` | Axos Financial Inc | 2018-10-01 | BofI Holding (`BOFI`) |
| `AXLL` | Axiall Corp | 2013-01-25 | Georgia Gulf |
| `CNXM` | CNX Midstream Partners LP | 2018-01-04 | CONE Midstream Partners |
| `ECVT` | Ecovyst Inc | 2021-08-03 | PQ Group Holdings |
| `EMPD` | Empery Digital Inc | 2025-07-31 | Volcon |
| `GOLD` | Gold.com Inc | 2025-12-02 | A-Mark Precious Metals (`AMRK`) |
| `OMF` | OneMain Holdings Inc | 2015-11-27 | Springleaf Holdings |
| `OUTR` | Outerwall Inc | 2013-07-01 | Coinstar |
| `PVLA` | Palvella Therapeutics Inc | 2024-12-16 | Pieris Pharmaceuticals |
| `RAMP` | LiveRamp Holdings Inc | 2018-08-01 | Acxiom |
| `RYZ` | Ryerson Holding Corporation | 2026-02-24 | Ryerson Holding, under its earlier symbol |
| `STRZ` | Starz Entertainment Corp | 2025-05-07 | Lions Gate Entertainment (`LGF-A`) |
| `VER` | VEREIT Inc | 2015-07-31 | American Realty Capital Properties |
| `VIAV` | Viavi Solutions Inc | 2015-08-04 | JDS Uniphase |
| `WP` | Worldpay Inc | 2018-01-12 | Vantiv (`VNTV`) |

### Another class of a listed company

| Ticker | Company | Counted as listed | The class that was listed |
| --- | --- | --- | --- |
| `DELL` | Dell Technologies | 2018-12-21 | Dell Technologies' Class V (`DVMT`) |
| `NYLD` | NRG Yield Inc | 2015-05-15 | NRG Yield's Class A, listed in 2013 |
| `UA` | Under Armour Inc | 2016-04-07 | Under Armour's Class A, listed in 2005 |
| `Z` | Zillow Group Inc | 2015-08-03 | Zillow's Class A, listed in 2011 |

### Successors

| Ticker | Company | Counted as listed | The listed company whose shares became its shares |
| --- | --- | --- | --- |
| `ATCO` | Atlas Corp | 2020-02-28 | Seaspan (`SSW`) |
| `BEPC` | Brookfield Renewable Corporation | 2024-12-24 | the earlier Brookfield Renewable Corporation |
| `BIPC` | Brookfield Infrastructure Corp | 2024-12-27 | the earlier Brookfield Infrastructure Corporation |
| `CLMT` | Calumet Inc | 2024-07-11 | Calumet Specialty Products Partners |
| `CNNE` | Cannae Holdings Inc | 2017-11-20 | Fidelity National Financial Ventures (`FNFV`) |
| `CRGY` | Crescent Energy Co. | 2021-12-08 | Contango Oil & Gas |
| `DRS` | Leonardo DRS Inc | 2022-11-29 | RADA Electronic Industries |
| `GLIBA` | GCI Liberty Inc | 2018-03-12 | General Communication and Liberty Ventures (`LVNTA`) |
| `HPR` | HighPoint Resources Corp | 2018-03-19 | Bill Barrett (`BBG`) |
| `KHC` | Kraft Heinz | 2015-07-06 | Kraft Foods Group |
| `LIN` | Linde plc | 2018-10-01 | Praxair |
| `LION` | Lionsgate Studios Corp | 2025-05-05 | the earlier Lionsgate Studios Corp |
| `LIVN` | LivaNova PLC | 2015-10-19 | Cyberonics |
| `NTR` | Nutrien Ltd | 2018-01-02 | Potash Corporation of Saskatchewan and Agrium |
| `PRMB` | Primo Brands Corp | 2024-11-11 | Primo Water (`PRMW`) |
| `QRVO` | Qorvo Inc | 2015-01-02 | RF Micro Devices and TriQuint |
| `QSR` | Restaurant Brands International Inc | 2014-12-15 | Burger King Worldwide |
| `SMC` | Summit Midstream Corp | 2024-08-01 | Summit Midstream Partners (`SMLP`) |
| `STGW` | Stagwell Inc | 2021-08-03 | MDC Partners (`MDCA`) |
| `SW` | Smurfit WestRock plc | 2024-07-08 | WestRock |
| `TALO` | Talos Energy Inc | 2018-05-10 | Stone Energy (`SGY`) |
| `TIMB` | TIM SA | 2020-10-16 | TIM Participações (`TSU`) |
| `TKO` | TKO Group Holdings Inc | 2023-09-12 | World Wrestling Entertainment (`WWE`) |
| `TSAT` | Telesat Corp | 2021-11-19 | Loral Space & Communications |
| `VTRS` | Viatris Inc | 2020-11-16 | Mylan |
