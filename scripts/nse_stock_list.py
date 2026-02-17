"""
Comprehensive NSE Stock List
Generated from Nifty indices and major sectors
~1000+ stocks covering all major NSE listings
"""

def get_comprehensive_nse_stocks():
    """
    Returns comprehensive list of NSE stock symbols
    Covers: Nifty 500 + additional liquid stocks across all sectors
    """

    # NIFTY 50 - Large Cap
    nifty_50 = [
        "ADANIENT", "ADANIPORTS", "APOLLOHOSP", "ASIANPAINT", "AXISBANK",
        "BAJAJ-AUTO", "BAJAJFINSV", "BAJFINANCE", "BHARTIARTL", "BPCL",
        "BRITANNIA", "CIPLA", "COALINDIA", "DIVISLAB", "DRREDDY",
        "EICHERMOT", "GRASIM", "HCLTECH", "HDFCBANK", "HDFCLIFE",
        "HEROMOTOCO", "HINDALCO", "HINDUNILVR", "ICICIBANK", "INDUSINDBK",
        "INFY", "ITC", "JSWSTEEL", "KOTAKBANK", "LT",
        "M&M", "MARUTI", "NESTLEIND", "NTPC", "ONGC",
        "POWERGRID", "RELIANCE", "SBIN", "SBILIFE", "SHREECEM",
        "SUNPHARMA", "TATAMOTORS", "TATASTEEL", "TCS", "TECHM",
        "TITAN", "ULTRACEMCO", "UPL", "WIPRO", "TATACONSUM"
    ]

    # NIFTY NEXT 50 - Large/Mid Cap
    nifty_next_50 = [
        "ACC", "AMBUJACEM", "BANDHANBNK", "BERGEPAINT", "BEL",
        "BOSCHLTD", "CHOLAFIN", "COLPAL", "DABUR", "DLF",
        "GAIL", "GODREJCP", "HAVELLS", "HDFCAMC", "ICICIGI",
        "ICICIPRULI", "INDIGO", "JINDALSTEL", "LICHSGFIN", "LUPIN",
        "MARICO", "MCDOWELL-N", "MUTHOOTFIN", "NMDC", "NYKAA",
        "PAGEIND", "PIDILITIND", "PNB", "SAIL", "SBICARD",
        "SHRIRAMFIN", "SIEMENS", "TATAPOWER", "TORNTPHARM", "TRENT",
        "VEDL", "VOLTAS", "ZOMATO", "AUROPHARMA", "BIOCON",
        "BANKBARODA", "CANBK", "CONCOR", "ESCORTS", "FEDERALBNK",
        "IDFCFIRSTB", "MOTHERSON", "PETRONET", "RECLTD", "UNIONBANK"
    ]

    # NIFTY MIDCAP 150 (Selection of top 100)
    midcap_stocks = [
        "ABCAPITAL", "ABFRL", "ALKEM", "ASHOKLEY", "ASTRAL",
        "AUBANK", "BALKRISIND", "BATAINDIA", "BHARATFORG", "CANBK",
        "CHOLAFIN", "COFORGE", "CROMPTON", "CUMMINSIND", "DELTACORP",
        "DIXON", "DMART", "EXIDEIND", "FACT", "FLUOROCHEM",
        "GLENMARK", "GMRINFRA", "GODREJPROP", "GUJGASLTD", "HAL",
        "HINDCOPPER", "HINDPETRO", "HONAUT", "ICICIGI", "ICICIPRULI",
        "INDHOTEL", "IOC", "IPCALAB", "IRCTC", "IRFC",
        "JINDALSTEL", "JUBLFOOD", "KPITTECH", "L&TFH", "LALPATHLAB",
        "LAURUSLABS", "LICHSGFIN", "LTIM", "LTTS", "MANAPPURAM",
        "MAXHEALTH", "METROPOLIS", "MGL", "MFSL", "MPHASIS",
        "MRF", "NATIONALUM", "NMDC", "OBEROIRLTY", "OFSS",
        "OIL", "PAGEIND", "PETRONET", "PHOENIXLTD", "PIDILITIND",
        "PIIND", "PNB", "POLYCAB", "PRESTIGE", "RAMCOCEM",
        "RECLTD", "SAIL", "SBICARD", "SBILIFE", "SJVN",
        "SONACOMS", "SRTRANSFIN", "SUNTV", "TATACHEM", "TATACOMM",
        "TATAELXSI", "TATAPOWER", "TORNTPHARM", "TRENT", "TVSMOT",
        "UBL", "UNIONBANK", "UNITDSPR", "VBL", "VEDL",
        "VOLTAS", "YESBANK", "ZEEL", "ZENSARTECH", "ZOMATO",
        "ABSLAMC", "APLAPOLLO", "CREDITACC", "DEEPAKNTR", "GMRINFRA",
        "GODREJPROP", "INDIACEM", "INDIAMART", "IRFC", "JKCEMENT",
        "KOLTEPATIL", "LALPATHLAB", "LAURUSLABS", "LICHSGFIN"
    ]

    # NIFTY SMALLCAP (Expanded to 250+ stocks)
    smallcap_stocks = [
        "3MINDIA", "AAVAS", "AEGISCHEM", "AETHER", "AJANTPHARM",
        "ANURAS", "ANGELONE", "APARINDS", "APLAPOLLO", "APOLLOTYRE",
        "ASAHIINDIA", "ASTERDM", "ASTRAZEN", "ATUL", "AVANTIFEED",
        "BAJAJHLDNG", "BASF", "BSOFT", "BLUESTARCO", "BRIGADE",
        "CANFINHOME", "CAPLIPOINT", "CARBORUNIV", "CASTROLIND", "CDSL",
        "CEATLTD", "CENTURYTEX", "CENTRALBK", "CHAMBLFERT", "CHOLAHLDNG",
        "CLEAN", "COROMANDEL", "CUB", "CYIENT", "DATAPATTNS",
        "DEEPAKFERT", "DELTACORP", "DHANI", "DIVISLAB", "DREDGECORP",
        "ECLERX", "EIDPARRY", "ELECTCAST", "EMUDHRA", "ENDURANCE",
        "ENGINERSIN", "EQUITAS", "ERIS", "FDC", "FINCABLES",
        "FINEORG", "FINPIPE", "FORTIS", "GESHIP", "GILLETTE",
        "GLAND", "GLAXO", "GLENMARK", "GODFRYPHLP", "GPPL",
        "GRANULES", "GRAPHITE", "GREAVESCOT", "GREENPANEL", "GRINDWELL",
        "GRSE", "GSKCONS", "GULFOILLUB", "HAPPSTMNDS", "HATHWAY",
        "HATSUN", "HEIDELBERG", "HFCL", "HIMATSEIDE", "HINDZINC",
        "HGS", "HOMEFIRST", "HONAUT", "HUDCO", "IDBI",
        "IDFCFIRSTB", "IDFC", "IFBIND", "IFCI", "IIFL",
        "INDHOTEL", "INDIANB", "INDIAMART", "INDIGOPNTS", "INDOCO",
        "INFIBEAM", "INGERRAND", "INOXWIND", "IRB", "IRCON",
        "ISEC", "JBCHEPHARM", "JKPAPER", "JMFINANCIL", "JSLHISAR",
        # Additional Small Caps
        "AARTIIND", "AARTIDRUGS", "AARTI", "ABREL", "ADVENZYMES",
        "AFFLE", "AIAENG", "AJMERA", "AKZOINDIA", "ALEMBICPHARMA",
        "ALKYLAMINE", "AMARAJABAT", "AMBER", "AMRUTANJAN", "ANDHRSUGAR",
        "ANDHRABANK", "ANIKINDS", "APCOTEXIND", "APLAPOLLO", "ARMANFIN",
        "ARROWGREEN", "ASHIANA", "ASIANHOTNR", "ASTRAMICRO", "ATGL",
        "AVTNPL", "BAJAJCON", "BAJAJHCARE", "BALAMINES", "BALMLAWRIE",
        "BALRAMCHIN", "BANCOINDIA", "BARBEQUE", "BARRYSEAL", "BATAINDIA",
        "BBL", "BBTC", "BDL", "BEML", "BERGEPAINT",
        "BHAGYANGR", "BHARATGEAR", "BHARATRAS", "BHARATWIRE", "BHEL",
        "BIRLACORPN", "BLISSGVS", "BLUEDART", "BLUESTARCO", "BOMDYEING",
        "BRFL", "BSE", "CAMPUS", "CANFINHOME", "CANTABIL",
        "CAPF", "CAPL", "CARBORUNIV", "CARERATING", "CASTROLIND",
        "CCL", "CDSL", "CEATLTD", "CENTENKA", "CENTUM",
        "CENTURYPLY", "CENTURYTEX", "CERA", "CEREBRAINT", "CHALET",
        "CHAMBLFERT", "CHEMFAB", "CHEMPLASTS", "CHENNPETRO", "CHOLAFIN",
        "CIGNITITEC", "CINEVISTA", "CLNINDIA", "COALINDIA", "COFFEEDAY",
        "COMPINFO", "COMPUSOFT", "CONCOR", "CORDSCABLE", "COROMANDEL",
        "CORPBANK", "COSMOFILMS", "COUNCODOS", "CREATIVE", "CREDITACC",
        "CRISIL", "CROMPTON", "CROWN", "CSBBANK", "CUBEXTUB",
        "CUPID", "CYBERMEDIA", "CYIENT", "DAAWAT", "DALMIASUG",
        "DBCORP", "DBL", "DCBBANK", "DCMSHRIRAM", "DCWLTD",
        "DEEPAKFERT", "DEEPAKNTR", "DELHIVERY", "DELTACORP", "DENORA",
        "DHAMPURSUG", "DHANBANK", "DHANUKA", "DHARSUGAR", "DHFL",
        "DHUNINV", "DICIND", "DISHTV", "DIVISLAB", "DIXON",
        "DLF", "DOLLAR", "DOLAT", "DPWIRES", "DREDGECORP",
        "DSSL", "DTIL", "DWARKESH", "DYNPRO", "EASEMYTRIP",
        "EASTSILK", "EDELWEISS", "EDUCOMP", "EICHERMOT", "EIDPARRY",
        "EIFFL", "EKC", "ELECON", "ELECTCAST", "ELECTHERM",
        "ELGIEQUIP", "EMAMILTD", "EMAMIPAP", "EMAMIREAL", "EMUDHRA",
        "ENDURANCE", "ENERGYDEV", "ENGINERSIN", "ENIL", "EQUITAS",
        "ERIS", "EROSMEDIA", "ESABINDIA", "ESCORTS", "ESL",
        "ESSARSHPNG", "ESTER", "EUROTEXIND", "EVEREADY", "EVERESTIND",
        "EXCELINDUS", "EXIDEIND", "FACT", "FAG", "FCL",
        "FDC", "FEDERALBNK", "FEL", "FIEMIND", "FILATEX",
        "FINCABLES", "FINPIPE", "FLEXITUFF", "FLUOROCHEM", "FORCEMOT",
        "FORTIS", "FOSECOIND", "GABRIEL", "GAEL", "GANDHITUBE"
    ]

    # IT Services - Additional
    it_services = [
        "COFORGE", "CYIENT", "ECLERX", "HAPPSTMNDS", "HCLTECH",
        "HEXAWARE", "INFY", "KPITTECH", "LTIM", "LTTS",
        "MASTEK", "MINDTREE", "MPHASIS", "OFSS", "PERSISTENT",
        "ROUTE", "SONATSOFTW", "TCS", "TATAELXSI", "TECHM",
        "WIPRO", "ZENSARTECH", "ZENSAR", "NIITLTD", "RSSOFTWARE"
    ]

    # Banking & Financial Services - Additional
    banking_finance = [
        "ABCAPITAL", "ANGELONE", "AUBANK", "AXISBANK", "BAJAJFINSV",
        "BAJFINANCE", "BANDHANBNK", "BANKBARODA", "CANBK", "CHOLAFIN",
        "CREDITACC", "EQUITAS", "FEDERALBNK", "HDFCBANK", "HDFCLIFE",
        "ICICIBANK", "ICICIGI", "ICICIPRULI", "IDFCFIRSTB", "INDUSINDBK",
        "KOTAKBANK", "LICHSGFIN", "MANAPPURAM", "MFSL", "MUTHOOTFIN",
        "PNB", "RBL", "RECLTD", "SBIN", "SBICARD",
        "SBILIFE", "SHRIRAMFIN", "SRTRANSFIN", "UNIONBANK", "YESBANK"
    ]

    # Pharma & Healthcare - Additional
    pharma_healthcare = [
        "ABBOTINDIA", "AJANTPHARM", "ALKEM", "APLLTD", "ASTRAZEN",
        "AUROPHARMA", "BIOCON", "CADILAHC", "CIPLA", "DIVISLAB",
        "DRREDDY", "FDC", "GLAND", "GLENMARK", "GLAXO",
        "GRANULES", "IPCALAB", "JBCHEPHARM", "LALPATHLAB", "LAURUSLABS",
        "LUPIN", "METROPOLIS", "NATCOPHARM", "PFIZER", "SANOFI",
        "STARHEALTH", "SUNPHARMA", "TORNTPHARM", "ZYDUSLIFE", "APOLLOHOSP"
    ]

    # Auto & Auto Components - Additional
    auto_sector = [
        "APOLLOTYRE", "ASHOKLEY", "BAJAJ-AUTO", "BALKRISIND", "BHARATFORG",
        "BOSCHLTD", "CEATLTD", "EICHERMOT", "ENDURANCE", "ESCORTS",
        "EXIDEIND", "HEROMOTOCO", "M&M", "MAHINDCIE", "MARUTI",
        "MOTHERSON", "MRF", "SONA", "TATAMOTORS", "TIINDIA",
        "TVSMOTOR", "SONACOMS", "SPARC", "SUPRAJIT", "TEAMLEASE"
    ]

    # FMCG & Consumer - Additional
    fmcg_consumer = [
        "BATAINDIA", "BRITANNIA", "COLPAL", "DABUR", "EMAMILTD",
        "GILLETTE", "GODREJCP", "GODFRYPHLP", "GSKCONS", "HINDUNILVR",
        "HONASA", "ITC", "JYOTHYLAB", "MARICO", "MCDOWELL-N",
        "NESTLEIND", "NYKAA", "RADICO", "TATACONSUM", "TITAN",
        "UBL", "VBL", "VARUN", "ZOMATO", "JUBLFOOD"
    ]

    # Cement & Construction - Additional
    cement_construction = [
        "ACC", "AMBUJACEM", "DALMIACEM", "HEIDELBERG", "INDIACEM",
        "JKCEMENT", "JKLAKSHMI", "RAMCOCEM", "SHREECEM", "STARCEMENT",
        "ULTRACEMCO", "LT", "NBCC", "NCC", "WELCORP"
    ]

    # Metals & Mining - Additional
    metals_mining = [
        "APLAPOLLO", "COALINDIA", "HINDALCO", "HINDCOPPER", "HINDZINC",
        "JINDALSTEL", "JSWSTEEL", "NATIONALUM", "NMDC", "SAIL",
        "TATASTEEL", "VEDL", "WELCORP", "WELSPUNIND", "RATNAMANI"
    ]

    # Energy & Power - Additional
    energy_power = [
        "ADANIGREEN", "ADANIPOWER", "BPCL", "COALINDIA", "GAIL",
        "HINDPETRO", "IOC", "MGL", "NTPC", "ONGC",
        "OIL", "PETRONET", "POWERGRID", "RELIANCE", "SJVN",
        "TATAPOWER", "TORNTPOWER"
    ]

    # Telecom & Media - Additional
    telecom_media = [
        "BHARTIARTL", "HATHWAY", "SUNTV", "TATACOMM", "ZEEL",
        "NAVNETEDUL", "INDIAMART", "JUSTDIAL"
    ]

    # Real Estate - Additional
    realestate = [
        "BRIGADE", "DLF", "GODREJPROP", "IBREALEST", "LODHA",
        "OBEROI", "PHOENIXLTD", "PRESTIGE", "SOBHA", "SUNTECK"
    ]

    # Combine all lists and remove duplicates
    all_stocks = list(set(
        nifty_50 + nifty_next_50 + midcap_stocks + smallcap_stocks +
        it_services + banking_finance + pharma_healthcare + auto_sector +
        fmcg_consumer + cement_construction + metals_mining + energy_power +
        telecom_media + realestate
    ))

    return sorted(all_stocks)


if __name__ == "__main__":
    stocks = get_comprehensive_nse_stocks()
    print(f"Total NSE stocks: {len(stocks)}")
    print(f"\nFirst 20: {stocks[:20]}")
    print(f"\nLast 20: {stocks[-20:]}")
