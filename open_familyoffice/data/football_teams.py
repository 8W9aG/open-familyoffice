"""football-data's name of each football club that The Odds API names in another way (#4334).

A rule that reads a team's earlier matches gets the coming match from The Odds API and the history
from football-data.co.uk. The two write most clubs in different ways, such as "Atlético Madrid"
and "Ath Madrid". ``paper_trading.fixtures.fixture`` maps the names, so that a match joins the
history.

:data:`ODDS_API_TEAMS` has the clubs of the divisions in ``odds_api.SPORTS``. It was made on
2026-12-26 from The Odds API's 2026/27 matches and football-data's 2026/27 files. For D2 and G1, the
API's participants endpoint gave the clubs with no match listed that day, and some clubs of earlier
seasons.

A name that isn't in the table stays as it is, because many clubs have one name at both sources.
A new club with two names then has no row in the history, and the strategy's status says so
(``paper_trading.history``).
"""

from __future__ import annotations

# Football-data's name of each club, by The Odds API's name, where the two differ.
ODDS_API_TEAMS = {
    # England
    "Accrington Stanley": "Accrington", "Birmingham City": "Birmingham",
    "Blackburn Rovers": "Blackburn", "Bolton Wanderers": "Bolton", "Bradford City": "Bradford",
    "Brighton and Hove Albion": "Brighton", "Bristol Rovers": "Bristol Rvs",
    "Bromley FC": "Bromley", "Burton Albion": "Burton", "Cambridge United": "Cambridge",
    "Cardiff City": "Cardiff", "Charlton Athletic": "Charlton", "Cheltenham Town": "Cheltenham",
    "Chesterfield FC": "Chesterfield", "Colchester United": "Colchester",
    "Coventry City": "Coventry", "Crewe Alexandra": "Crewe", "Derby County": "Derby",
    "Doncaster Rovers": "Doncaster", "Exeter City": "Exeter", "Grimsby Town": "Grimsby",
    "Huddersfield Town": "Huddersfield", "Hull City": "Hull", "Ipswich Town": "Ipswich",
    "Leeds United": "Leeds", "Leicester City": "Leicester", "Lincoln City": "Lincoln",
    "Manchester City": "Man City", "Manchester United": "Man United", "Mansfield Town": "Mansfield",
    "Newcastle United": "Newcastle", "Northampton Town": "Northampton", "Norwich City": "Norwich",
    "Nottingham Forest": "Nott'm Forest", "Oldham Athletic": "Oldham", "Oxford United": "Oxford",
    "Peterborough United": "Peterboro", "Plymouth Argyle": "Plymouth",
    "Preston North End": "Preston", "Queens Park Rangers": "QPR", "Rotherham United": "Rotherham",
    "Salford City": "Salford", "Sheffield Wednesday": "Sheffield Weds",
    "Shrewsbury Town": "Shrewsbury", "Stockport County FC": "Stockport", "Stoke City": "Stoke",
    "Swansea City": "Swansea", "Swindon Town": "Swindon", "Tottenham Hotspur": "Tottenham",
    "Tranmere Rovers": "Tranmere", "West Bromwich Albion": "West Brom",
    "West Ham United": "West Ham", "Wigan Athletic": "Wigan", "Wimbledon": "AFC Wimbledon",
    "Wolverhampton Wanderers": "Wolves", "Wrexham AFC": "Wrexham", "Wycombe Wanderers": "Wycombe",
    "York City": "York",
    # Scotland
    "Dundee FC": "Dundee", "Falkirk F.C.": "Falkirk",
    # Germany
    "1. FC Heidenheim": "Heidenheim", "1. FC Kaiserslautern": "Kaiserslautern",
    "1. FC Köln": "FC Koln", "1. FC Magdeburg": "Magdeburg", "1. FC Nürnberg": "Nurnberg",
    "Arminia Bielefeld": "Bielefeld", "Bayer Leverkusen": "Leverkusen",
    "Borussia Dortmund": "Dortmund", "Borussia Monchengladbach": "M'gladbach",
    "Dynamo Dresden": "Dresden", "Eintracht Braunschweig": "Braunschweig",
    "Eintracht Frankfurt": "Ein Frankfurt", "FC Energie Cottbus": "Cottbus",
    "FC Ingolstadt 04": "Ingolstadt", "FC Schalke 04": "Schalke 04", "FC St. Pauli": "St Pauli",
    "FC Würzburger Kickers": "Wurzburger Kickers", "FSV Mainz 05": "Mainz",
    "Fortuna Düsseldorf": "Fortuna Dusseldorf", "Greuther Fürth": "Greuther Furth",
    "Hamburger SV": "Hamburg", "Hannover 96": "Hannover", "Hertha Berlin": "Hertha",
    "Jahn Regensburg": "Regensburg", "Karlsruher SC": "Karlsruhe", "SC Freiburg": "Freiburg",
    "SC Paderborn": "Paderborn", "SC Preußen Münster": "Preußen Münster", "SSV Ulm 1846": "Ulm",
    "SV Darmstadt 98": "Darmstadt", "SV Sandhausen": "Sandhausen", "TSG Hoffenheim": "Hoffenheim",
    "VfB Stuttgart": "Stuttgart", "VfL Bochum": "Bochum", "VfL Osnabrück": "Osnabruck",
    "VfL Wolfsburg": "Wolfsburg", "Wehen Wiesbaden": "Wehen",
    # Italy
    "AC Milan": "Milan", "AS Roma": "Roma", "Atalanta BC": "Atalanta", "Cesena FC": "Cesena",
    "Hellas Verona": "Verona", "Inter Milan": "Inter", "Südtirol": "Sudtirol",
    "US Catanzaro 1929": "Catanzaro",
    # Spain
    "AD Ceuta FC": "Ceuta", "Alavés": "Alaves", "Almería": "Almeria", "Andorra CF": "Andorra",
    "Athletic Bilbao": "Ath Bilbao", "Atlético Madrid": "Ath Madrid", "Burgos CF": "Burgos",
    "CA Osasuna": "Osasuna", "CD Castellón": "Castellon", "CD Eldense": "Eldense",
    "Celta Fortuna": "Celta B", "Celta Vigo": "Celta", "Cádiz CF": "Cadiz", "Córdoba": "Cordoba",
    "Deportivo La Coruña": "La Coruna", "Elche CF": "Elche", "Espanyol": "Espanol",
    "Girona FC": "Girona", "Granada CF": "Granada", "Leganés": "Leganes", "Málaga": "Malaga",
    "Rayo Vallecano": "Vallecano", "Real Betis": "Betis",
    "Real Racing Club de Santander": "Santander", "Real Sociedad": "Sociedad",
    "Real Sociedad B": "Sociedad B", "Real Valladolid CF": "Valladolid", "SD Eibar": "Eibar",
    "Sabadell FC": "Sabadell", "Sporting Gijón": "Sp Gijon",
    # France
    "AS Monaco": "Monaco", "Annecy FC": "Annecy", "Le Mans FC": "Le Mans",
    "Paris Saint Germain": "Paris SG", "RC Lens": "Lens", "Rodez AF": "Rodez",
    "Saint Etienne": "St Etienne", "Stade Lavallois": "Laval", "Stade de Reims": "Reims",
    "USL Dunkerque": "Dunkerque",
    # The Netherlands
    "ADO Den Haag": "Den Haag", "FC Twente Enschede": "Twente", "FC Utrecht": "Utrecht",
    "FC Zwolle": "Zwolle", "Fortuna Sittard": "For Sittard", "NEC Nijmegen": "Nijmegen",
    "SC Cambuur": "Cambuur", "SC Telstar": "Telstar",
    # Belgium
    "Cercle Brugge KSV": "Cercle Brugge", "KV Kortrijk": "Kortrijk", "KV Mechelen": "Mechelen",
    "Leuven": "Oud-Heverlee Leuven", "RAAL La Louvière": "RAAL La Louviere",
    "Royal Antwerp": "Antwerp", "SK Beveren": "Beveren", "SV Zulte-Waregem": "Waregem",
    "Sint Truiden": "St Truiden", "Standard Liege": "Standard",
    "Union Saint-Gilloise": "St. Gilloise",
    # Portugal
    "Académico de Viseu": "Academico Viseu", "Braga": "Sp Braga", "CF Estrela": "Estrela",
    "CS Maritimo": "Maritimo", "FC Porto": "Porto", "Famalicão": "Famalicao",
    "Moreirense FC": "Moreirense", "Rio Ave FC": "Rio Ave", "Sporting Lisbon": "Sp Lisbon",
    "Vitória SC": "Guimaraes",
    # Turkey
    "Amed SK": "Amedspor", "Basaksehir": "Buyuksehyr", "Besiktas JK": "Besiktas",
    "Erzurum BB": "Erzurumspor", "Eyüpspor": "Eyupspor", "Gazişehir Gaziantep": "Gaziantep",
    "Genclerbirligi SK": "Genclerbirligi", "Goztepe": "Goztep", "Kasimpasa SK": "Kasimpasa",
    "Torku Konyaspor": "Konyaspor", "Çaykur Rizespor": "Rizespor", "Çorum FK": "Corum",
    # Greece
    "AE Kifisia FC": "Kifisia", "AEK Athens": "AEK", "AEL": "Larisa", "Aris Thessaloniki": "Aris",
    "Athens Kallithea FC": "Athens Kallithea", "Atromitos Athens": "Atromitos",
    "Ionikos Nikea": "Ionikos", "Iraklis FC": "Iraklis", "Kalamata FC": "Kalamata",
    "Levadiakos": "Levadeiakos", "Olympiakos Piraeus": "Olympiakos", "PAOK Thessaloniki": "PAOK",
    "PAS Giannina": "Giannina", "PAS Lamia 1964": "Lamia", "Panetolikos Agrinio": "Panetolikos",
    "Panserraikos FC": "Panserraikos", "Volos FC": "Volos NFC",
}  # fmt: skip


def team(odds_api_name: str) -> str:
    """football-data's name of a club.

    Args:
        odds_api_name: The club's name on The Odds API, such as "Atlético Madrid".

    Returns:
        The club's name in football-data's files, such as "Ath Madrid". A name that isn't in
        :data:`ODDS_API_TEAMS` is given back as it is.
    """
    return ODDS_API_TEAMS.get(odds_api_name, odds_api_name)
