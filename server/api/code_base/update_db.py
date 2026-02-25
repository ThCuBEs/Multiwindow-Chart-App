from func_api_update_data import api_to_db

def update_reference_data():
    list = (
        'StocksList',
        'ForexPairsList',
        'CryptocurrenciesList',
        'FundsList',
        'BondsList',
        'ETFsList',
        'CommoditiesList',
        'ExchangeSechedule',
        'MFsList',
        'ETFsListShort'
        )
    
    for item in list:
        api_to_db(item)

def update_timeseries_data():
    pass

#Mutual Funds
def update_mfs_performance():
    api_to_db('MFsPerformance')

def update_mfs_risk():
    api_to_db('MFsRisk')

def update_mfs_ratings():
    api_to_db('MFsRatings')

def update_mfs_composition():
    api_to_db('MFsComposition')

def update_mfs_purchaseinfo():
    api_to_db('MFsPurchaseInfo')

def update_mfs_sustainability():
    api_to_db('MFsSustainability')

def update_mfs_alldata():
    api_to_db('MFsAllData')


#ETFs
def update_etfs_performance():
    api_to_db('ETFsPerformance')

def update_etfs_risk():
    api_to_db('ETFsRisk')

def update_etfs_composition():
    api_to_db('ETFsComposition')

def update_etfs_alldata():
    api_to_db('ETFsAllData')

#Fundamentals
def update_dividends():
    api_to_db('Dividends')

def update_earnings():
    api_to_db('Earnings')

def update_ipocalendar():
    api_to_db('IPOCalendar')

def update_statistics():
    api_to_db('Statistics')

def update_incomestatement():
    api_to_db('IncomeStatement')

def update_incomestatementconsolidated():
    api_to_db('IncomeStatementConsolidated')

def update_balancesheet():
    api_to_db('BalanceSheet')

def update_balancesheetconsolidated():
    api_to_db('BalanceSheetConsolidated')

def update_cashflow():
    api_to_db('CashFlow')

def update_cashflowconsolidated():
    api_to_db('CashFlowConsolidated')

def update_earningsestimate():
    api_to_db('EarmimgsEstimate')

def update_revenueestimate():
    api_to_db('RevenueEstimate')
