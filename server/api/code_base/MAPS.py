from datetime import timedelta

from ..models import (
    AssetList,
    StocksList,
    ForexPairsList,
    CryptocurrenciesList,
    FundsList,
    MutualfundsList,
    BondsList,
    ETFsList,
    CommoditiesList,
    ExchangeSchedule,
    TimeSeries,
    MFsPerformance, MFsRisk,
    MFsRatings,
    MFsComposition,
    MFsPurchaseInfo,
    MFsSustainability,
    MFsAllData,
    ETFsListShort,
    ETFsPerformance,
    ETFsRisk,
    ETFsComposition,
    ETFsAllData,
    Dividends,
    Earnings,
    IPOCalendar,
    Statistics,
    IncomeStatement,
    IncomeStatementConsolidated,
    BalanceSheet,
    BalanceSheetConsolidated,
    CashFlow,
    CashFlowConsolidated,
    EarningsEstimate,
    RevenueEstimate,
    EPSTrend,
    EPSRevisions,
    GrowthEstimates,
    Recommendations,
    PriceTarget,
    AnalystRatingsLight,
    AnalystRatingsUS,
    EdgarFillingsArchive,
    InsiderTransactions,
    InstitutionalHolders,
    FundHolders)

from ..serializers import (
    AssetSerializer,
    TimeSeriesSerializer,
    ExchangeScheduleSerializer,
    TradingSessionsSerializer,
    MFsListSerializer,
    MFsPerformanceSerializer,
    MFsRiskSerializer,
    MFsRatingsSerializer,
    MFsCompositionSerializer, 
    MFsPurchaseInfoSerializer,
    MFsSustainabilitySerializer,
    MFsAllDataSerializer,
    ETFsListShortSerializer,
    ETFsPerformanceSerializer,
    ETFsRiskSerializer,
    ETFsCompositionSerializer,
    ETFsAllDataSerializer,
    DividendsSerializer,
    EarningsSerializer,
    IPOCalendarSerializer,
    StatisticsSerializer,
    IncomeStatementSerializer,
    IncomeStatementConsolidatedSerializer,
    BalanceSheetSerializer,
    BalanceSheetConsolidatedSerializer,
    CashFlowSerializer,
    CashFlowConsolidatedSerializer,
    EarningsEstimateSerializer, 
    RevenueEstimateSerializer,
    EPSTrendSerializer,
    EPSRevisionsSerializer,
    GrowthEstimatesSerializer,
    RecommendationsSerializer,
    PriceTargetSerializer,
    AnalystRatingsLightSerializer,
    AnalystRatingsUSSerializer,
    EdgarFillingsArchiveSerializer,
    InsiderTransactionsSerializer,
    InstitutionalHoldersSerializer,
    FundHoldersSerializer)

MODEL_SERIALIZER_MAP = {
    #Reference Data
    'StocksList': {
        'url': 'stocks',
        'table': AssetList,
        
        'serializer': AssetSerializer,

        'asset_type': 'stock',

        'structure': 'asset_list',
        'depth_name': ['data'],

        'sql_table': 'api_assetlist',
        'sql_fields': ['symbol', 'exchange', 'mic_code', 'asset_type'],
        'sql_fields_str': 'symbol, exchange, mic_code, asset_type',
        'sql_conflict_str': 'symbol, exchange, mic_code, asset_type',
        'sql_conflict_where': "asset_type::text = 'stock'::text",

        'sql_foreign_key': 'asset_id',
        'sql_foreign_key_table': 'api_stockslist',
        'sql_foreign_key_fields': ['name', 'currency', 'country', 'type', 'figi_code', 'cfi_code', 'isin'],
        'sql_foreign_key_fields_str': 'name, currency, country, type, figi_code, cfi_code, isin'        
    },
    'ForexPairsList': {
        'url': 'forex_pairs',
        'table': AssetList,
        
        'serializer': AssetSerializer,

        'asset_type': 'forex',

        'structure': 'asset_list',
        'depth_name': ['data'],

        'sql_table': 'api_assetlist',
        'sql_fields': ['symbol', 'exchange', 'mic_code', 'asset_type'],
        'sql_fields_str': 'symbol, exchange, mic_code, asset_type',
        'sql_conflict_str': 'symbol, asset_type',
        'sql_conflict_where': "asset_type::text = 'forex'::text",

        'sql_foreign_key': 'asset_id',
        'sql_foreign_key_table': 'api_forexpairslist',
        'sql_foreign_key_fields': ['currency_group', 'currency_base', 'currency_quote'],
        'sql_foreign_key_fields_str': 'currency_group, currency_base, currency_quote'
    },
    'CommoditiesList': {
        'url': 'commodities',
        'table': AssetList,
        
        'serializer': AssetSerializer,

        'asset_type': 'commodities',

        'structure': 'asset_list',
        'depth_name': ['data'],

        'sql_table': 'api_assetlist',
        'sql_fields': ['symbol', 'exchange', 'mic_code', 'asset_type'],
        'sql_fields_str': 'symbol, exchange, mic_code, asset_type',
        'sql_conflict_str': 'symbol, asset_type',
        'sql_conflict_where': "asset_type::text = 'commodities'::text",

        'sql_foreign_key': 'asset_id',
        'sql_foreign_key_table': 'api_commoditieslist',
        'sql_foreign_key_fields': ['name', 'category', 'description'],
        'sql_foreign_key_fields_str': 'name, category, description'  
    },
    'CryptocurrenciesList': {
        'url': 'cryptocurrencies',
        'table': AssetList,
        
        'serializer': AssetSerializer,

        'asset_type': 'crypto',
        
        'structure': 'asset_list',
        'depth_name': ['data'],

        'sql_table': 'api_assetlist',
        'sql_fields': ['symbol', 'exchange', 'mic_code', 'asset_type'],
        'sql_fields_str': 'symbol, exchange, mic_code, asset_type',
        'sql_conflict_str': 'symbol, exchange, asset_type',
        'sql_conflict_where': "asset_type::text = 'crypto'::text",

        'sql_foreign_key': 'asset_id',
        'sql_foreign_key_table': 'api_cryptocurrencieslist',
        'sql_foreign_key_fields': ['available_exchanges', 'currency_base', 'currency_quote'],
        'sql_foreign_key_fields_str': 'available_exchanges, currency_base, currency_quote'
    },
    'FundsList': {
        'url': 'funds',
        'table': AssetList,
        
        'serializer': AssetSerializer,

        'asset_type': 'funds',

        'structure': 'asset_list',
        'depth_name': ['result', 'list'],

        'sql_table': 'api_assetlist',
        'sql_fields': ['symbol', 'exchange', 'mic_code', 'asset_type'],
        'sql_fields_str': 'symbol, exchange, mic_code, asset_type',
        'sql_conflict_str': 'symbol, exchange, mic_code, asset_type',
        'sql_conflict_where': "asset_type::text = 'funds'::text",


        'sql_foreign_key': 'asset_id',
        'sql_foreign_key_table': 'api_fundslist',
        'sql_foreign_key_fields': ['name', 'country', 'currency', 'type', 'figi_code', 'cfi_code', 'isin'],
        'sql_foreign_key_fields_str': 'name, country, currency, type, figi_code, cfi_code, isin'
    },
    'MutualfundsList': {
        'url': 'mutual_funds/list',
        'table': AssetList,
        
        'serializer': AssetSerializer,

        'asset_type': 'mutualfunds',

        'structure': 'asset_list',
        'depth_name': ['result', 'list'],

        'sql_table': 'api_assetlist',
        'sql_fields': ['symbol', 'exchange', 'mic_code', 'asset_type'],
        'sql_fields_str': 'symbol, exchange, mic_code, asset_type',
        'sql_conflict_str': 'symbol, asset_type',
        'sql_conflict_where': "asset_type::text = 'mutualfunds'::text",

        'sql_foreign_key': 'asset_id',
        'sql_foreign_key_table': 'api_mutualfundslist',
        'sql_foreign_key_fields': ['name', 'country', 'fund_family', 'fund_type', 'currency'],
        'sql_foreign_key_fields_str': 'name, country, fund_family, fund_type, currency'
    },
    'BondsList': {
        'url': 'bonds',
        'table': AssetList,
        
        'serializer': AssetSerializer,

        'asset_type': 'bonds',

        'structure': 'asset_list',
        'depth_name': ['result', 'list'],

        'sql_table': 'api_assetlist',
        'sql_fields': ['symbol', 'exchange', 'mic_code', 'asset_type'],
        'sql_fields_str': 'symbol, exchange, mic_code, asset_type',
        'sql_conflict_str': 'symbol, exchange, asset_type',
        'sql_conflict_where': "asset_type::text = 'bonds'::text",

        'sql_foreign_key': 'asset_id',
        'sql_foreign_key_table': 'api_bondslist',
        'sql_foreign_key_fields': ['name', 'country', 'type'],
        'sql_foreign_key_fields_str': 'name, country, type'  
    },
    'ETFsList': {
        'url': 'etfs',
        'table': AssetList,
        
        'serializer': AssetSerializer,

        'asset_type': 'etfs',

        'structure': 'asset_list',
        'depth_name': ['data'],

        'sql_table': 'api_assetlist',
        'sql_fields': ['symbol', 'exchange', 'mic_code', 'asset_type'],
        'sql_fields_str': 'symbol, exchange, mic_code, asset_type',
        'sql_conflict_str': 'symbol, exchange, mic_code, asset_type',
        'sql_conflict_where': "asset_type::text = 'etfs'::text",

        'sql_foreign_key': 'asset_id',
        'sql_foreign_key_table': 'api_etfslist',
        'sql_foreign_key_fields': ['name', 'currency', 'country', 'figi_code', 'cfi_code', 'isin'],
        'sql_foreign_key_fields_str': 'name, currency, country, figi_code, cfi_code, isin'
    },
    'ETFsListShort': {
        'url': 'etfs/list',
        'table': AssetList,
        
        'serializer': AssetSerializer,

        'asset_type': 'etfsshort',

        'structure': 'asset_list',
        'depth_name': ['result', 'list'],

        'sql_table': 'api_assetlist',
        'sql_fields': ['symbol', 'exchange', 'mic_code', 'asset_type'],
        'sql_fields_str': 'symbol, exchange, mic_code, asset_type',
        'sql_conflict_str': 'symbol, asset_type',
        'sql_conflict_where': "asset_type::text = 'etfsshort'::text",

        'sql_foreign_key': 'asset_id',
        'sql_foreign_key_table': 'api_etfslistshort',
        'sql_foreign_key_fields': ['name', 'country', 'fund_family', 'fund_type'],
        'sql_foreign_key_fields_str': 'name, country, fund_family, fund_type'
    },
    'ExchangeSchedule': {
        'url': 'exchange_schedule',
        'table': ExchangeSchedule,
        'serializer': ExchangeScheduleSerializer,
        'update_period': 'daily',
        'conflict_fields': ('title', 'code'),
        'insert_fields': ('name', 'country', 'time_zone')
    },
    'TradingSessions': {
        'serializer': TradingSessionsSerializer,
        'update_period': 'daily'
    },
    'EarliestTimestamp': {
        'url': 'earliest_timestamp',
        'options': ['symbol', 'exchange', 'mic_code'],
        'serializer': None,
        'update_period': None
    },


    #Core Data
    'TimeSeries': {
        'url': 'time_series',
        'options': ['symbol', 'exchange', 'interval'],
        'options_comparison': ['symbol', 'exchange', 'interval'],
        'options_optional': ['start_date'],

        'serializer': '',

        'depth_name': ['values'],

        'sql_table': 'api_timeseries',
        'sql_insert_fields': ['datetime', 'open', 'high', 'low', 'close', 'volume'],
        'sql_insert_fields_str': 'datetime, open, high, low, close, volume, interval, asset_id_id',
        'sql_update_fields': ['open, high, low, close, volume'],
        'sql_conflict_fields_str': 'interval, datetime',
    },
    'StocksTimeSeries': {
        'url': 'time_series',
        'options': ['symbol', 'exchange', 'interval'],
        'options_optional': ['start_date', 'outputsize'],
        'serializer': ''        
    },
    'ForexPairsTimeSeries': {
        'url': 'time_series',
        'options': ['symbol', 'interval'],
        'options_optional': ['stard_date', 'outputsize'],
        'serializer': '',
    },
    'CryptocurrenciesTimeSeries': {
        'url': 'time_series',
        'options': ['symbol', 'exchange', 'interval'],
        'options_optional': ['start_date', 'outputsize'],
        'serializer': ''
    },
    'ETFsTimeSeries': {
        'url': 'time_series',
        'options': ['symbol', 'exchange', 'interval'],
        'options_optional': ['start_date', 'outputsize'],
        'serializer': '',
    },
    'FundsTimeSeries': {
        'url': 'time_series',
        'options': ['symbol', 'exchange', 'interval'],
        'options_optional': ['start_date', 'outputsize'],
        'serializer': ''
    },
    'BondsTimeSeries': {
        'url': 'time_series',
        'options': ['symbol', 'exchange', 'interval'],
        'options_optional': ['start_date', 'outputsize'],
        'serializer': '',
    },
    'CommoditiesTimeSeries': {
        'url': 'time_series',
        'options': ['symbol', 'exchange', 'interval'],
        'options_optional': ['start_date', 'outputsize'],
        'serializer': '',
        'nested': 2,
        'depth': 1,
        'depth_name': ['values'],
        'table': CommoditiesList,
        'table_str': 'api_commoditieslist',
        'table_comparison': ['symbol', 'exchange'],
        'foreign_key_table': '',
        'foreign_key_table_str': 'api_commoditiestimeseries',
        'foreign_key': 'commodities_id',
        'foreign_key_comparison': ['interval', ],
        'foreign_key_comparison_values': ['interval', 'foreign_key_id'],
        'foreign_key_fields': 'interval, commodities_id',
        'foreign_key_nested_table': '',
        'foreign_key_nested_table_str': 'api_commoditiestimeseriesdata',
        'foreign_key_nested': 'commodities_interval_id',
        'foreign_key_nested_comparison': ['datetime', 'commodities_interval_id'],
        'foreign_key_nested_comparison_values': ['datetime', 'foreign_key_nested_id'],
        'foreign_key_nested_fields': ['datetime', 'open', 'high', 'low', 'close', 'volume'],
        'foreign_key_nested_fields_str': 'datetime, open, high, low, close, volume, commodities_interval_id',
        'foreign_key_nested_update': ['open', 'high', 'low', 'close', 'volume']
    },
    'ExchangeRate': {
        'url': 'exchange_rate',
        'options': ['symbol', 'date'],
        'serializer': None,
        'update_period': None
    },
    'RealTimePrice': {
        'url': 'price',
        'options': ['symbol', 'exchange', 'mic_code'],
        'serializer': None,
        'update_period': None
    },
    'MarketMovers': {
        'url': 'market_movers/stocks',
        'options': ['direction', 'outputsize'],
        'options_optional': ['country'],
        'serializer': None,
        'update_period': 'minutely'
    },

    #Mutual Funds
    'MFsPerformance': {
        'url': 'mutual_funds/world/performance',
        'table': MFsPerformance,
        'parents_table': MutualfundsList,
        'options': ['symbol'],
        'serializer': MFsPerformanceSerializer,
        'foreign_key': 'mfs_list',
        'update_period': 'daily'
    },
    'MFsRisk': {
        'url': 'mutual_funds/world/risk',
        'table': MFsRisk,
        'parents_table': MutualfundsList,
        'options': ['symbol'],
        'serializer': MFsRiskSerializer,
        'foreign_key': 'mfs_list',
        'update_period': 'daily'
    },
    'MFsRatings': {
        'url': 'mutual_funds/world/ratings',
        'table': MFsRatings,
        'parents_table': MutualfundsList,
        'options': ['symbol'],
        'serializer': MFsRatingsSerializer,
        'foreign_key': 'mfs_list',
        'update_period': 'daily'
    },
    'MFsComposition': {
        'url': 'mutual_funds/world/composition',
        'table': MFsComposition,
        'parents_table': MutualfundsList,
        'options': ['symbol'],
        'serializer': MFsCompositionSerializer,
        'foreign_key': 'mfs_list',
        'update_period': 'daily'
    },
    'MFsPurchaseInfo': {
        'url': 'mutual_funds/world/purchase_info',
        'table': MFsPurchaseInfo,
        'parents_table': MutualfundsList,
        'options': ['symbol'],
        'serializer': MFsPurchaseInfoSerializer,
        'foreign_key': 'mfs_list',
        'update_period': 'daily'
    },
    'MFsSustainability': {
        'url': 'mutual_funds/world/sustainability',
        'table': MFsSustainability,
        'parents_table': MutualfundsList,
        'options': ['symbol'],
        'serializer': MFsSustainabilitySerializer,
        'foreign_key': 'mfs_list',
        'update_period': 'daily'
    },
    'MFsAllData': {
        'url': 'mutual_funds/world',
        'table': MFsAllData,
        'parents_table': MutualfundsList,
        'options': ['symbol'],
        'serializer': MFsAllDataSerializer,
        'foreign_key': 'mfs_list',
        'update_period': 'daily'
    },


    #Etfs
    'ETFsPerformance': {
        'url': 'etfs/world/performance',
        'table': ETFsPerformance,
        'parents_table': ETFsList,
        'options': ['symbol'],
        'serializer': ETFsPerformanceSerializer,
        'foreign_key': 'etfs_list',
        'updated_period': 'daily'
    },
    'ETFsRisk': {
        'url': 'etfs/world/risk',
        'table': ETFsRisk,
        'parents_table': ETFsList,
        'options': ['symbol'],
        'serializer': ETFsRiskSerializer,
        'foreign_key': 'etfs_list',
        'updated_period': 'daily'
    },
    'ETFsComposition': {
        'url': 'etfs/world/composition',
        'table': ETFsComposition,
        'parents_table': ETFsList,
        'options': ['symbol'],
        'serializer': ETFsCompositionSerializer,
        'foreign_key': 'etfs_list',
        'updated_period': 'daily'
    },
    'ETFsAllData': {
        'url': 'etfs/world',
        'table': ETFsAllData,
        'parents_table': ETFsList,
        'options': ['symbol'],
        'serializer': ETFsAllDataSerializer,
        'foreign_key': 'etfs_list',
        'updated_period': 'daily'
    },

    #Fundamentals
    'Dividends': {
        'url': 'dividends',
        'table': Dividends,
        'parents_table': StocksList,
        'options': ['dividends'],
        'options_optional': ['symbol', 'exchange', 'mic_code'],
        'serializer': DividendsSerializer,
        'foreign_key': 'stocks_list',
        'updated_period': 'daily',
        'conflict_fields': ('stocks_list', 'ex_date'),
        'insert_fields': ('amount')
    },
    'Earnings': {
        'url': 'earnings',
        'table': Earnings,
        'parents_table': StocksList,
        'options': ['symbol', 'exchange', 'mic_code'],
        'serializer': EarningsSerializer,
        'foreign_key': 'stocks_list',
        'updated_period': 'daily',
        'conflict_fields': ('stocks_list', 'date'),
        'insert_fields': ('time', 'eps_estimate', 'difference', 'surprise_prc')
    },
    'IPOCalendar': {
        'url': 'ipo_calendar',
        'table': IPOCalendar,
        'parents_table': StocksList,
        'options_optional': ['outputsize'],
        'serializer': IPOCalendarSerializer,
        'updated_period': 'daily',
        'conflict_fields': ('symbol', 'exchange', 'mic_code'),
        'insert_fields': ('date', 'name', 'price_range_low', 'price_range_high', 'offer_price', 'currency', 'shares')
    },
    'Statistics': {
        'url': 'statistics',
        'table': Statistics,
        'parents_table': StocksList,
        'options': ['symbol', 'exchange', 'mic_code'],
        'serializer': StatisticsSerializer,
        'foreign_key': 'stocks_list',
        'updated_period': 'daily',
    },
    'IncomeStatement': {
        'url': 'income_statement',
        'table': IncomeStatement,
        'parents_table': StocksList,
        'options': ['symbol', 'exchange', 'mic_code'],
        'serializer': IncomeStatementSerializer,
        'foreign_key': 'stocks_list',
        'updated_period': 'quarterly'
    },
    'IncomeStatementConsolidated': {
        'url': 'income_statement/consolidated',
        'table': IncomeStatementConsolidated,
        'parents_table': StocksList,
        'options': ['symbol', 'exchange', 'mic_code'],
        'serializer': IncomeStatementConsolidatedSerializer,
        'foreign_key': 'stocks_list',
        'updated_period': 'quarterly'
    },
    'BalanceSheet': {
        'url': 'balance_sheet',
        'table': BalanceSheet,
        'parents_table': StocksList,
        'options': ['symbol', 'exchange', 'mic_code'],
        'serializer': BalanceSheetSerializer,
        'foreign_key': 'stocks_list',
        'updated_period': 'quarterly'
    },
    'BalanceSheetConsolidated': {
        'url': 'balance_sheet/consolidated',
        'table': BalanceSheetConsolidated,
        'parents_table': StocksList,
        'options': ['symbol', 'exchange', 'mic_code'],
        'serializer': BalanceSheetConsolidatedSerializer,
        'foreign_key': 'stocks_list',
        'updated_period': 'quarterly'
    },
    'CashFlow': {
        'url': 'cash_flow',
        'table': CashFlowConsolidated,
        'parents_table': StocksList,
        'options': ['symbol', 'exchange', 'mic_code'],
        'serializer': CashFlowSerializer,
        'foreign_key': 'stocks_list',
        'updated_period': 'quarterly'
    },
    'CashFlowConsolidated': {
        'url': 'cash_flow/consolidated',
        'table': CashFlowConsolidated,
        'parents_table': StocksList,
        'options': ['symbol', 'exchange', 'mic_code'],
        'serializer': CashFlowConsolidatedSerializer,
        'foreign_key': 'stocks_list',
        'updated_period': 'quarterly'
    },

    #Analysis
    'EarningsEstimate': {
        'url': 'earnings_estimate',
        'table': EarningsEstimate,
        'parents_table': StocksList,
        'options': ['symbol', 'exchange'],
        'serializer': EarningsEstimateSerializer,
        'foreign_key': 'stocks_list',
        'updated_period': 'monthly'
    },
    'RevenueEstimate': {
        'url': 'revenue_estimate',
        'table': RevenueEstimate,
        'parents_table': StocksList,
        'options': ['symbol', 'exchange'],
        'serializer': RevenueEstimateSerializer,
        'foreign_key': 'stocks_list',
        'updated_period': 'monthly'
    },
    'EPSTrend': {
        'url': 'eps_trend',
        'table': EPSTrend,
        'parents_table': StocksList,
        'options': ['symbol', 'exchange'],
        'serializer': EPSTrendSerializer,
        'foreign_key': 'stocks_list',
        'updated_period': 'monday'
    },
    'EPSRevisions': {
        'url': 'eps_revisions',
        'table': EPSRevisions,
        'parents_table': StocksList,
        'options': ['symbol', 'exchange'],
        'serializer': EPSRevisionsSerializer,
        'foreign_key': 'stocks_list',
        'updated_period': 'monday'
    },
    'GrowthEstimates': {
        'url': 'growth_estimates',
        'table': GrowthEstimates,
        'parents_table': StocksList,
        'options': ['symbol', 'exchange'],
        'serializer': GrowthEstimatesSerializer,
        'foreign_key': 'stocks_list',
        'updated_period': 'quarterly'
    },
    'Recommendations': {
        'url': 'recommendations',
        'table': Recommendations,
        'parents_table': StocksList,
        'options': ['symbol', 'exchange'],
        'serializer': RecommendationsSerializer,
        'foreign_key': 'stocks_list',
        'updated_period': 'monthly'
    },
    'PriceTarget': {
        'url': 'price_target',
        'table': PriceTarget,
        'parents_table': StocksList,
        'options': ['symbol', 'exchange'],
        'serializer': PriceTargetSerializer,
        'foreign_key': 'stocks_list',
        'updated_period': 'daily'
    },
    'AnalystRatingsLight': {
        'url': 'analyst_ratings/light',
        'table': AnalystRatingsLight,
        'parents_table': StocksList,
        'options': ['symbol', 'exchange'],
        'serializer': AnalystRatingsLightSerializer,
        'foreign_key': 'stocks_list',
        'updated_period': 'minutely'
    },
    'AnalystRatingsUS': {
        'url': 'analyst_ratings/us_equities',
        'table': AnalystRatingsUS,
        'parents_table': StocksList,
        'options': ['symbol', 'exchange'],
        'serializer': AnalystRatingsUSSerializer,
        'foreign_key': 'stocks_list',
        'updated_period': 'minutely'
    },

    #Regulatory
    'EdgarFillingsArchive': {
        'url': 'edgar_filings/archive',
        'table': EdgarFillingsArchive,
        'parents_table': StocksList,
        'options': ['symbol', 'exchange', 'mic_code'],
        'serializer': EdgarFillingsArchiveSerializer,
        'foreign_key': 'stocks_list',
        'updated_period': 'daily'
    },
    'InsiderTransactions': {
        'url': 'insider_transactions',
        'table': InsiderTransactions,
        'parents_table': StocksList,
        'options': ['symbol', 'exchange', 'mic_code'],
        'serializer': InsiderTransactionsSerializer,
        'foreign_key': 'stocks_list',
        'updated_period': 'daily'
    },
    'InstitutionalHolders': {
        'url': 'institutional_holders',
        'table': InstitutionalHolders,
        'parents_table': StocksList,
        'options': ['symbol', 'exchange', 'mic_code'],
        'serializer': InstitutionalHoldersSerializer,
        'foreign_key': 'stocks_list',
        'updated_period': 'daily'
    },
    'FundHolders': {
        'url': 'fund_holders',
        'table': FundHolders,
        'parents_table': StocksList,
        'options': ['symbol', 'exchange', 'mic_code'],
        'serializer': FundHoldersSerializer,
        'foreign_key': 'stocks_list',
        'updated_period': 'daily'
    },
}

# Längste Börsenöffnungszeit: 8 - 22 Uhr = 14h
# Maximale Börsentage pro Monat: 23


TIME_MAP= {
    '1d':{
        'interval':'1min',
        'outputsize_max':840,
        'start_date_days':0
    },
    '5d':{
        'interval':'5min',
        'outputsize_max':840,
        'start_date_days':6
    },
    '1m':{
        'interval':'30min',
        'outputsize_max':644,
        'start_date_days':30
    },
    '3m':{
        'interval':'1h',
        'outputsize_max':966,
        'start_date_days':89
        },
    '6m':{
        'interval':'2h',
        'outputsize_max':966,
        'start_date_days':179
        },
    '1y':{
        'interval':'1day',
        'outputsize_max':276,
        'start_date_days':364
        },
    '5y':{
        'interval':'1week',
        'outputsize_max':260,
        'start_date_days':1824
        },
    'all':{
        'interval':'1month',
        'outputsize_max':None,
        'start_date_days':None

    }
}


#chart data - how many days of data a stored in each interval
START_INTERVAL_MAP = {
    '1min': timedelta(days=0),
    '5min': timedelta(days=7),
    '30min': timedelta(days=31),
    '1h': timedelta(days=92),
    '2h': timedelta(days=183),
    '1day': timedelta(days=366),
    '1week': timedelta(days=(365*5+2)),
    '1month': 'earliest timestamp'
}