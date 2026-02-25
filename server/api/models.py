from django.db import models
from django.db.models import Q
from django.contrib.postgres.fields import ArrayField
from django.utils import timezone as tz

#Abstrac Model ---------------
class TimeStampModel(models.Model):
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract =True

#Error List
class Error(models.Model):
    error_code = models.CharField(max_length=20)
    error = models.CharField(max_length=255)
    exception = models.CharField()
    url = models.URLField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

class ErrorList(models.Model):
    error_code = models.CharField(max_length=20)
    url = models.URLField()
    serializer_error = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

#Reference Data ---------------
class AssetList(TimeStampModel):
    ASSET_TYPES = [
        ('stock', 'Stock'),
        ('forex', 'Forex'),
        ('commodities', 'Commodities'),
        ('crypto', 'Crypto'),
        ('funds', 'Funds'),
        ('mutualfunds', 'Mutualfunds'),
        ('bonds', 'Bonds'),
        ('etfs', 'ETFs'),
        ('etfsshort', 'ETFsShort')
    ]

    symbol = models.CharField(max_length=50)
    exchange = models.CharField(max_length=50, null=True)
    mic_code = models.CharField(max_length= 4, null=True)
    asset_type = models.CharField(max_length=11, choices=ASSET_TYPES)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields = ['symbol', 'exchange', 'mic_code', 'asset_type'],
                condition = Q(asset_type='stock') | Q(asset_type='funds') | Q(asset_type='etfs'),
                name = 'unique_full_constraint'
            ),
            models.UniqueConstraint(
                fields = ['symbol', 'exchange', 'asset_type'],
                condition = Q(asset_type='crypto') | Q(asset_type='bonds'),
                name ='unique_mid_constraint'
            ),
            models.UniqueConstraint(
                fields = ['symbol', 'asset_type'],
                condition = Q(asset_type='forex') | Q(asset_type='commodities') | Q(asset_type='mutualfunds') | Q(asset_type='etfsshort'),
                name = 'unique_low_constraint'
            ),
        ]

class StocksList(models.Model):
    asset = models.OneToOneField(AssetList, on_delete=models.CASCADE, related_name='api_stockslist')
    name = models.CharField(max_length=255, blank=True, null=True, default=None)
    currency = models.CharField(max_length=3)
    country = models.CharField(max_length=20, blank=True, null=True, default=None)
    type = models.CharField(max_length=27)
    figi_code = models.CharField(max_length=12, blank=True, null=True, default=None)
    cfi_code = models.CharField(max_length=6, blank=True, null=True, default=None)
    isin = models.CharField(max_length=50)

class ForexPairsList(models.Model):
    asset = models.OneToOneField(AssetList, on_delete=models.CASCADE, related_name='api_forexpairslist')
    currency_group = models.CharField(max_length=50)
    currency_base = models.CharField(max_length=50)
    currency_quote = models.CharField(max_length=50)

class CommoditiesList(models.Model):
    asset = models.OneToOneField(AssetList, on_delete=models.CASCADE, related_name='api_commoditieslist')
    category = models.CharField(max_length=20)
    description = models.CharField(max_length=255, null=True, blank=True, default=None)
    name = models.CharField(max_length=255)

class CryptocurrenciesList(models.Model):
    asset = models.OneToOneField(AssetList, on_delete=models.CASCADE, related_name='api_cryptocurrencieslist')
    available_exchanges = ArrayField(models.CharField(max_length=255), default=list)
    currency_base = models.CharField(max_length=50)
    currency_quote = models.CharField(max_length=20)

class FundsList(models.Model):
    asset = models.OneToOneField(AssetList, on_delete=models.CASCADE, related_name='api_fundslist')
    name = models.CharField(max_length=255, null=True, blank=True, default=None)
    country = models.CharField(max_length=50, null=True, blank=True, default=None)
    currency = models.CharField(max_length=20)
    type = models.CharField(max_length=20)
    figi_code = models.CharField(max_length=12, null=True, blank=True, default=None)
    cfi_code = models.CharField(max_length=6, null=True, blank=True, default=None)
    isin = models.CharField(max_length=50)

class MutualfundsList(models.Model):
    asset = models.OneToOneField(AssetList, on_delete=models.CASCADE, related_name='api_mutualfundslist')
    name = models.CharField(max_length=255)
    country = models.CharField(max_length=50)
    fund_family = models.CharField(max_length=50)
    fund_type = models.CharField(max_length=20)
    performance_rating = models.IntegerField(null=True)
    currency = models.CharField(max_length=20)

class BondsList(models.Model):
    asset = models.OneToOneField(AssetList, on_delete=models.CASCADE, related_name='api_bondslist')
    name = models.CharField(max_length=255)
    country = models.CharField(max_length=50)
    currency = models.CharField(max_length=10, null=True)
    type = models.CharField(max_length=20)

class ETFsList(models.Model):
    asset = models.OneToOneField(AssetList, on_delete=models.CASCADE, related_name='api_etfslist')
    name = models.CharField(max_length=255)
    currency = models.CharField(max_length=10)
    country = models.CharField(max_length=50, null=True, blank=True, default=None)
    figi_code = models.CharField(max_length=12, null=True, blank=True, default=None)
    cfi_code = models.CharField(max_length=6)
    isin = models.CharField(max_length=50)

class ETFsListShort(models.Model):
    asset = models.OneToOneField(AssetList, on_delete=models.CASCADE, related_name='api_etfslistshort')
    name = models.CharField(max_length=255)
    country = models.CharField(max_length=50)
    fund_family = models.CharField(max_length=50)
    fund_type = models.CharField(max_length=20)

class ExchangeSchedule(TimeStampModel):
    title = models.CharField(max_length=255)
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=4)
    country = models.CharField(max_length=50)
    time_zone = models.CharField(max_length=50)

class TradingSessions(models.Model):
    exchange = models.ForeignKey(ExchangeSchedule, related_name='sessions', on_delete=models.CASCADE)
    open_time = models.TimeField()
    close_time = models.TimeField()
    session_name = models.CharField(max_length=15)
    session_type = models.CharField(max_length=6)



#Core Data ---------------
#Core Data Timeseries ---------------
class TimeSeries(TimeStampModel):
    asset_id = models.ForeignKey(AssetList, on_delete=models.CASCADE, related_name='api_timeseries')
    interval = models.CharField(max_length=10)
    datetime = models.DateTimeField()
    open = models.DecimalField(max_digits=12, decimal_places=5)
    high = models.DecimalField(max_digits=12, decimal_places=5)
    low = models.DecimalField(max_digits=12, decimal_places=5)
    close = models.DecimalField(max_digits=12, decimal_places=5)
    volume = models.BigIntegerField(blank=True, null=True, default=None)

    class Meta:
        unique_together = ('asset_id', 'interval', 'datetime')



#MFs ---------------
#MFs Performance ---------------
class MFsPerformance(TimeStampModel):
    mfs_list = models.ForeignKey(MutualfundsList, related_name='mfs_performance', on_delete=models.CASCADE)

class MFsPerformanceTrailingReturns(models.Model):
    mfs_performance = models.ForeignKey(MFsPerformance, related_name='mfs_trailing_returns', on_delete=models.CASCADE)
    period = models.CharField(max_length=10)
    share_class_return = models.DecimalField(max_digits=6, decimal_places=5)
    category_return = models.DecimalField(max_digits=5, decimal_places=4)
    rank_in_category = models.IntegerField()

class MFsPerformanceAnnualTotalReturns(models.Model):
    mfs_performance = models.ForeignKey(MFsPerformance, related_name='mfs_annual_total_returns', on_delete=models.CASCADE)
    year = models.IntegerField()
    share_class_return = models.DecimalField(max_digits=6, decimal_places=5)
    category_return = models.IntegerField(null=True)

class MFsPerformanceQuaterlyTotalReturns(models.Model):
    mfs_performance = models.ForeignKey(MFsPerformance, related_name='mfs_quaterly_total_returns', on_delete=models.CASCADE)
    year = models.IntegerField()
    q1 = models.DecimalField(max_digits=6, decimal_places=5)
    q2 = models.DecimalField(max_digits=6, decimal_places=5)
    q3 = models.DecimalField(max_digits=6, decimal_places=5)
    q4 = models.DecimalField(max_digits=6, decimal_places=5)

class MFsPerformanceLoadAdjustedReturn(models.Model):
    mfs_performance = models.ForeignKey(MFsPerformance, related_name='mfs_load_adjusted_return', on_delete=models.CASCADE)
    period = models.CharField(max_length=10)
    return_value = models.DecimalField(max_digits=6, decimal_places=5)

#MFs Risk ---------------
class MFsRisk(TimeStampModel):
    mfs_list = models.ForeignKey(MutualfundsList, related_name='mfs_risk', on_delete=models.CASCADE)

class MFsRiskVolatilityMeasures(models.Model):
    mfs_risk = models.ForeignKey(MFsRisk, related_name='mfs_volatility_measures', on_delete=models.CASCADE)
    period = models.CharField(max_length=10)
    alpha = models.FloatField()
    alpha_category = models.FloatField()
    beta = models.FloatField()
    beta_category = models.FloatField()
    mean_annual_return = models.FloatField()
    mean_annualreturn_category = models.FloatField()
    r_squared = models.FloatField()
    r_squared_category = models.FloatField()
    std = models.FloatField()
    std_category = models.FloatField()
    sharpe_ratio = models.FloatField()
    sharpe_ratio_category = models.FloatField()
    treynor_ratio = models.FloatField()
    treynor_ratio_category = models.FloatField()

class MFsRiskValuationMetrics(models.Model):
    mfs_risk =models.ForeignKey(MFsRisk, related_name='mfs_valuation_metrics', on_delete=models.CASCADE)
    price_to_earnings = models.FloatField()
    price_to_earnings_category = models.FloatField()
    price_to_book = models.FloatField()
    price_to_book_category = models.FloatField()
    price_to_sales = models.FloatField()
    price_to_sales_category = models.FloatField()
    price_to_cashflow = models.FloatField()
    price_to_cashflow_category = models.FloatField()
    median_market_capitalization = models.IntegerField()
    median_market_capitalization_category = models.IntegerField()
    three_year_earnings_growth = models.FloatField()
    three_year_earnings_growth_category = models.FloatField()    

#MFs Ratings ---------------
class MFsRatings(TimeStampModel):
    mfs_list = models.ForeignKey(MutualfundsList, related_name='mfs_ratings', on_delete=models.CASCADE)
    performance_rating = models.IntegerField(null=True)
    risk_rating = models.IntegerField()
    return_rating = models.IntegerField()

#MFs Composition ---------------
class MFsComposition(TimeStampModel):
    mfs_list = models.ForeignKey(MutualfundsList, related_name='mfs_composition', on_delete=models.CASCADE)

class MFsCompositionMajorMarketSectors(models.Model):
    mfs_composition = models.ForeignKey(MFsComposition, related_name='mfs_major_market_sectors', on_delete=models.CASCADE)
    sector = models.CharField(max_length=25)
    weight = models.DecimalField(max_digits=5, decimal_places=4)

class MFsCompositionAssetAllocation(models.Model):
    mfs_composition = models.ForeignKey(MFsComposition, related_name='mfs_asset_allocation', on_delete=models.CASCADE)
    cash = models.FloatField()
    stocks = models.FloatField()
    preferred_stocks = models.FloatField()
    convertables = models.FloatField()
    bonds = models.FloatField()
    others = models.FloatField()

class MFsCompositionTopHoldings(models.Model):
    mfs_composition = models.ForeignKey(MFsComposition, related_name='mfs_top_holdings', on_delete=models.CASCADE)
    symbol = models.CharField(max_length=10)
    name = models.CharField(max_length=50)
    weight = models.DecimalField(max_digits=6, decimal_places=5)

class MFsCompositionBondBreakdown(models.Model):
    mfs_composition = models.ForeignKey(MFsComposition, related_name='mfs_bond_breakdown', on_delete=models.CASCADE)
    average_maturity_fund = models.FloatField(null=True)
    average_maturity_category = models.FloatField(null=True)
    average_duration_fund = models.FloatField(null=True)
    average_duration_category = models.FloatField(null=True)

class MFsCompositionBondBreakdownCreditQuality(models.Model):
    mfs_bond_breakdown = models.ForeignKey(MFsCompositionBondBreakdown, related_name='mfs_top_holdings', on_delete=models.CASCADE)
    grade = models.CharField(max_length=50)
    weight = models.FloatField(null=True)

#MFs Purchase Info ---------------
class MFsPurchaseInfo(TimeStampModel):
    mfs_list = models.ForeignKey(MutualfundsList, related_name='mfs_purchase_info', on_delete=models.CASCADE)
    expense_ratio_gross = models.FloatField()
    expense_ratio_net = models.FloatField()
    initial_investment = models.FloatField()
    additional_investment = models.FloatField()
    initial_ira_investment = models.FloatField(null=True)
    additional_ira_investment = models.FloatField(null=True)
    nav = models.FloatField()
    twelve_month_low = models.FloatField()
    twelve_month_high = models.FloatField()
    last_month = models.FloatField()

#MFs Sustainability ---------------
class MFsSustainability(models.Model):
    mfs_list = models.ForeignKey(MutualfundsList, related_name='mfs_sustainability', on_delete=models.CASCADE)
    score = models.FloatField(null=True)
    environmental = models.FloatField(null=True)
    social = models.FloatField(null=True)
    governance = models.FloatField(null=True)
    sustainable_investment = models.BooleanField(null=True)
    corporate_aum = models.PositiveBigIntegerField(null=True)

class MFsAllData(TimeStampModel):
    #summary
    mfs_list = models.ForeignKey(MutualfundsList, related_name='mfs_list', on_delete=models.CASCADE)

    share_class_inception_date = models.DateField()
    ytd_retrun = models.DecimalField(max_digits=8, decimal_places=5)
    expense_ratio_net = models.DecimalField(max_digits=6, decimal_places=3)
    mf_yield = models.DecimalField(max_digits=5, decimal_places=4)
    nav = models.DecimalField(max_digits=5, decimal_places=2)
    min_investment = models.DecimalField(max_digits=8, decimal_places=2)
    turnover_rate = models.DecimalField(max_digits=3, decimal_places=2)
    net_assets = models.DecimalField(max_digits=12, decimal_places=0)
    overview = models.CharField()



#ETFs ---------------
#ETFs Performance --------------- 
class ETFsPerformance(TimeStampModel):
    etfs_list = models.ForeignKey(ETFsList, related_name='etfs_performance', on_delete=models.CASCADE)
    
class ETFsPerformanceTrailingReturns(models.Model):
    etfs_performance = models.ForeignKey(ETFsPerformance, related_name='etfs_trailing_returns', on_delete=models.CASCADE)
    period = models.CharField(max_length=10)
    share_class_return = models.DecimalField(max_digits=5, decimal_places=4)
    category_return = models.DecimalField(max_digits=5, decimal_places=4)

class ETFsPerformanceAnnualTotalReturns(models.Model):
    etfs_performance = models.ForeignKey(ETFsPerformance, related_name='etfs_annual_total_returns', on_delete=models.CASCADE)
    year = models.CharField(max_length=10)
    share_class_return = models.DecimalField(max_digits=5, decimal_places=4)
    category_return = models.IntegerField()

#ETFs Risk ---------------
class ETFsRisk(TimeStampModel):
    etfs_list = models.ForeignKey(ETFsList, related_name='etfs_risk', on_delete=models.CASCADE)
    period = models.CharField(max_length=10)
    alpha = models.FloatField()
    alpha_category = models.FloatField()
    beta = models.FloatField()
    beta_category = models.FloatField()
    mean_annual_return = models.FloatField()
    mean_annual_return_category = models.FloatField()
    r_squared = models.FloatField()
    r_squared_category = models.FloatField()
    std = models.FloatField()
    std_category = models.FloatField()
    sharpe_ratio = models.FloatField()
    sharpe_ratio_category = models.FloatField()
    treynor_ratio = models.FloatField()
    trynor_ratio_category = models.FloatField()
    price_to_earnings = models.DecimalField(max_digits=4, decimal_places=2)
    price_to_book = models.DecimalField(max_digits=4, decimal_places=2)
    price_to_sales = models.DecimalField(max_digits=4, decimal_places=2)
    price_to_cashflow = models.DecimalField(max_digits=4, decimal_places=2)

#ETFs Composition ---------------
class ETFsComposition(models.Model):
    etfs_list = models.ForeignKey(ETFsList, related_name='etfs_composition', on_delete=models.CASCADE)
    
class ETFsCompositionMajorMarketSectors(models.Model):
    etfs_composition = models.ForeignKey(ETFsComposition, related_name='etfs_major_market_sectors', on_delete=models.CASCADE)
    sector = models.CharField(max_length=20)
    major_market_sectors_weight = models.DecimalField(max_digits=5, decimal_places=4)

class ETFsCompositionAssetAllocation(models.Model):
    etfs_composition = models.ForeignKey(ETFsComposition, related_name='etfs_asset_allocation', on_delete=models.CASCADE)
    cash = models.FloatField()
    stocks = models.FloatField()
    preferred_stocks = models.FloatField()
    convertables = models.FloatField()
    bonds = models.FloatField()
    other = models.FloatField()

class ETFsCompositionCountryAllocation(models.Model):
    etfs_composition = models.ForeignKey(ETFsComposition, related_name='etfs_country_allocation', on_delete=models.CASCADE)
    country = models.CharField(max_length=50)
    allocation = models.DecimalField(max_digits=5, decimal_places=4)

class ETFsCompositionTopHoldings(models.Model):
    etfs_composition = models.ForeignKey(ETFsComposition, related_name='etfs_top_holdings', on_delete=models.CASCADE)
    symbol = models.CharField(max_length=10)
    name = models.CharField(max_length=50)
    weight = models.DecimalField(max_digits=5, decimal_places=4)

class ETFsCompositionBondBreakdown(models.Model):
    etfs_composition = models.ForeignKey(ETFsComposition, related_name='etfs_bond_breakdown', on_delete=models.CASCADE)
    average_maturity_fund = models.FloatField(null=True)
    average_maturity_category = models.FloatField(null=True)
    average_duration_fund = models.FloatField(null=True)
    average_duration_category = models.FloatField(null=True)

class ETFsCompositionBondBreakdownCreditQuality(models.Model):
    etfs_bond_breakdown = models.ForeignKey(ETFsCompositionBondBreakdown, related_name='etfs_bond_breakdown_credit_qualitiy', on_delete=models.CASCADE)
    grade = models.CharField(max_length=10)
    weight = models.DecimalField(max_digits=5, decimal_places=4)

#ETFs All Data ---------------
class ETFsAllData(TimeStampModel):
    #summary
    etfs_list = models.ForeignKey(ETFsList, related_name='etfs_all_data', on_delete=models.CASCADE)
    currency = models.CharField(max_length=10)
    share_class_inception_date = models.DateField()
    ytd_retrun = models.DecimalField(max_digits=7, decimal_places=4)
    expense_ratio_net = models.DecimalField(max_digits=6, decimal_places=3)
    etf_yield = models.DecimalField(max_digits=5, decimal_places=4)
    nav = models.DecimalField(max_digits=5, decimal_places=2)
    last_price = models.DecimalField(max_digits=8, decimal_places=2)
    turnover_rate = models.DecimalField(max_digits=3, decimal_places=2)
    net_assets = models.DecimalField(max_digits=12, decimal_places=0)
    overview = models.CharField(max_length=255)



#Fundamentals ---------------
class Dividends(TimeStampModel):
    stocks_list = models.ForeignKey(StocksList, related_name='dividends', on_delete=models.CASCADE)
    ex_date = models.DateField()
    amount = models.DecimalField(max_digits=5, decimal_places=2)

class Earnings(TimeStampModel):
    stocks_list = models.ForeignKey(StocksList, related_name='earnings', on_delete=models.CASCADE)
    date = models.DateField()
    time = models.CharField(max_length=20)
    eps_estimate = models.DecimalField(max_digits=4, decimal_places=2)
    eps_actual = models.DecimalField(max_digits=4, decimal_places=2)
    difference = models.DecimalField(max_digits=4, decimal_places=2)
    surprise_prc = models.DecimalField(max_digits=4, decimal_places=2)

class IPOCalendar(TimeStampModel):
    date = models.DateField()
    symbol = models.CharField(max_length=10)
    name = models.CharField(max_length=255)
    exchange = models.CharField(max_length=50)
    mic_code = models.CharField(max_length=4)
    price_range_low = models.DecimalField(max_digits=9, decimal_places=4, null=True)
    price_range_high = models.DecimalField(max_digits=9, decimal_places=4, null=True)
    offer_price = models.DecimalField(max_digits=9, decimal_places=4, null=True)
    currency = models.CharField(max_length=10)
    shares = models.IntegerField(null=True)

class Statistics(TimeStampModel):
    stocks_list = models.ForeignKey(StocksList, related_name='statistics', on_delete=models.CASCADE)
    
    #statistics valuations_metrics
    market_capitalization = models.IntegerField()
    enterprise_value = models.PositiveBigIntegerField()
    trailing_pe = models.DecimalField(max_digits=8, decimal_places=6)
    forward_pe = models.DecimalField(max_digits=8, decimal_places=6)
    peg_ratio = models.DecimalField(max_digits=2, decimal_places=1)
    price_to_sales_ttm = models.DecimalField(max_digits=7, decimal_places=6)
    price_to_book_mrq = models.DecimalField(max_digits=7, decimal_places=5)
    enterprise_to_revenue = models.DecimalField(max_digits=4, decimal_places=3)
    enterprise_to_ebitda = models.DecimalField(max_digits=5, decimal_places=3)
    
    #statistics financials
    fiscal_year_ends = models.DateField()
    most_recent_quarter = models.DateField()
    gross_margin = models.DecimalField(max_digits=7, decimal_places=5)
    profit_margin = models.DecimalField(max_digits=6, decimal_places=5)
    operating_margin = models.DecimalField(max_digits=6, decimal_places=5)
    return_on_assets_ttm = models.DecimalField(max_digits=5, decimal_places=3)
    return_on_equity_ttm = models.DecimalField(max_digits=5, decimal_places=3)

    #statistics financials income_statement
    revenue_ttm = models.PositiveBigIntegerField()
    revenue_per_share_ttm = models.DecimalField(max_digits=4, decimal_places=2)
    quarterly_revenue_growth = models.DecimalField(max_digits=4, decimal_places=3)
    gross_profit_ttm = models.PositiveBigIntegerField()
    ebitda = models.PositiveBigIntegerField()
    net_income_to_common_ttm = models.PositiveBigIntegerField()
    diluted_eps_ttm = models.DecimalField(max_digits=4, decimal_places=3)
    quarterly_earnings_growth_yoy = models.DecimalField(max_digits=4, decimal_places=3)

    #statistics financials balance_sheet
    revenue_ttm = models.PositiveBigIntegerField()
    total_cash_mrq = models.PositiveBigIntegerField()
    total_cash_per_share_mrq = models.DecimalField(max_digits=4, decimal_places=3)
    total_debt_mrq = models.PositiveBigIntegerField()
    total_debt_to_equity_mrq = models.DecimalField(max_digits=6, decimal_places=3)
    current_ratio_mrq = models.DecimalField(max_digits=6, decimal_places=3)
    book_value_per_share_mrq = models.DecimalField(max_digits=4, decimal_places=3)

    #statistics financials cash_flow
    operating_cahs_flow_ttm = models.PositiveBigIntegerField()
    levered_free_cash_flow_ttm = models.PositiveBigIntegerField()

    #statistics stock_statistics
    shares_outstanding = models.PositiveBigIntegerField()
    float_shares = models.PositiveBigIntegerField()
    avg_10_volume = models.PositiveBigIntegerField()
    avg_90_volume = models.PositiveBigIntegerField()
    shares_short = models.PositiveBigIntegerField()
    short_ratio = models.DecimalField(max_digits=3 , decimal_places=2)
    short_percent_of_shares_outstanding = models.DecimalField(max_digits=5 , decimal_places=4)
    percent_held_by_insiders = models.DecimalField(max_digits=12 , decimal_places=11)
    percent_held_by_institutions = models.DecimalField(max_digits=6 , decimal_places=5)

    #statistics stock_price_summary
    fifty_two_week_low = models.DecimalField(max_digits=3 , decimal_places=1)
    fifty_two_week_high = models.DecimalField(max_digits=3 , decimal_places=2)
    fifty_two_week_change = models.DecimalField(max_digits=7 , decimal_places=6)
    beta = models.DecimalField(max_digits=7 , decimal_places=6)
    day_50_ma = models.DecimalField(max_digits=8 , decimal_places=5)
    day_200_ma = models.DecimalField(max_digits=8 , decimal_places=5)

    #statistics dividends_and_splits
    forward_annual_dividend_rate = models.DecimalField(max_digits=3 , decimal_places=2)
    forward_annual_dividend_yield = models.DecimalField(max_digits=5 , decimal_places=4)
    trailing_annual_dividend_rate = models.DecimalField(max_digits=4 , decimal_places=3)
    trailing_annual_dividend_yield = models.DecimalField(max_digits=12 , decimal_places=11)
    five_year_average_dividend_yield = models.DecimalField(max_digits=5 , decimal_places=2)
    payout_ratio = models.DecimalField(max_digits=9 , decimal_places=8)
    dividend_frequency = models.CharField(max_length=20)
    dividend_date = models.DateField()
    ex_dividend_date = models.DateField()
    last_split_factor = models.CharField(max_length=20)
    last_split_date = models.DateField()

class IncomeStatement(TimeStampModel):
    stocks_list = models.ForeignKey(StocksList, related_name='income_statement', on_delete=models.CASCADE)

    #meta
    period = models.CharField(max_length=20)

    #income_statement
    fiscal_date = models.DateField()
    quarter = models.IntegerField()
    year = models.IntegerField()
    sales = models.PositiveBigIntegerField()
    cost_of_goods = models.PositiveBigIntegerField
    gross_profit = models.PositiveBigIntegerField
    research_and_development = models.PositiveBigIntegerField()
    selling_general_and_administrative = models.PositiveBigIntegerField()
    other_operating_expenses = models.PositiveBigIntegerField()
    operating_income = models.PositiveBigIntegerField(null=True)

    #income_statement non_operating_interest
    income = models.IntegerField()
    expense = models.IntegerField()

    #income_statement
    other_income_expense = models.IntegerField()
    pretax_income = models.PositiveBigIntegerField()
    income_tax = models.PositiveBigIntegerField()
    net_income = models.PositiveBigIntegerField()
    eps_basic = models.DecimalField(max_digits=3 ,decimal_places=2)
    eps_diluted = models.DecimalField(max_digits=2 ,decimal_places=1)
    basic_shares_outstanding = models.PositiveBigIntegerField()
    diluted_shares_outstanding = models.PositiveBigIntegerField()
    ebitda = models.PositiveBigIntegerField()
    net_income_coninuous_operations = models.IntegerField(null=True)
    minority_interests = models.IntegerField(null=True)
    preferred_stock_dividends = models.IntegerField(null=True)

class IncomeStatementConsolidated(TimeStampModel):
    stocks_list = models.ForeignKey(StocksList, related_name='income_statement_consolidated', on_delete=models.CASCADE)

    #meta
    period = models.CharField(max_length=20)

    #income_statement
    fiscal_date = models.DateField()

    #income_statement revenue
    total_revenue = models.PositiveBigIntegerField()
    operating_revenue = models.PositiveBigIntegerField() 

    #income_statement gross_profit
    gross_profit_value = models.PositiveBigIntegerField()

    #income_statement gross_profit cost_of_revenue
    cost_of_revenue_value = models.PositiveBigIntegerField()
    excise_taxes = models.PositiveBigIntegerField()
    reconciled_cost_of_revenue = models.PositiveBigIntegerField()

    #income_statement operating_income
    operating_income_value = models.PositiveBigIntegerField()
    total_operating_income_as_reported = models.PositiveBigIntegerField()
    operating_expense = models.PositiveBigIntegerField()
    other_operating_expenses = models.PositiveBigIntegerField()
    total_expenses = models.PositiveBigIntegerField()

    #income_statement net_income
    net_income_value = models.PositiveBigIntegerField()
    net_income_common_stockholders = models.PositiveBigIntegerField()
    net_income_including_noncontrolling_interests = models.PositiveBigIntegerField()
    net_income_from_tax_loss_carryforward = models.PositiveBigIntegerField()
    net_income_extraordinary = models.PositiveBigIntegerField()
    net_income_discontinous_operations = models.PositiveBigIntegerField()
    net_income_discontinuous_operations = models.PositiveBigIntegerField()
    net_income_continuous_operations = models.PositiveBigIntegerField()
    net_income_from_continuing_operation_net_minority_interest = models.PositiveBigIntegerField()
    net_income_from_continuing_and_discontinued_operation = models.PositiveBigIntegerField()
    normalized_income = models.PositiveBigIntegerField()
    minority_interests = models.PositiveBigIntegerField()

    #income_statement earnings_per_share
    diluted_eps = models.DecimalField(max_digits=3, decimal_places=2)
    basic_eps = models.DecimalField(max_digits=3, decimal_places=2)
    continuing_and_discontinued_diluted_eps = models. DecimalField(max_digits=3, decimal_places=2)
    continuing_and_discontinued_basic_eps = models.DecimalField(max_digits=3, decimal_places=2)
    normalized_diluted_eps = models.DecimalField(max_digits=3, decimal_places=2)
    normalized_basic_eps = models.DecimalField(max_digits=3, decimal_places=2)
    reported_normalized_diluted_eps = models.DecimalField(max_digits=3, decimal_places=2)
    reported_normalized_basic_eps = models.DecimalField(max_digits=3, decimal_places=2)
    diluted_eps_other_gains_losses = models.DecimalField(max_digits=3, decimal_places=2)
    tax_loss_carryforward_diluted_eps = models.DecimalField(max_digits=3, decimal_places=2)
    diluted_accounting_change = models.DecimalField(max_digits=3, decimal_places=2)
    diluted_extraordinary = models.DecimalField(max_digits=3, decimal_places=2)
    diluted_discontinuous_operations = models.DecimalField(max_digits=3, decimal_places=2)
    diluted_continuous_operations = models.DecimalField(max_digits=3, decimal_places=2)
    basic_eps_pther_gains_losses = models.DecimalField(max_digits=3, decimal_places=2)
    tax_losss_carryforward_basic_eps = models.DecimalField(max_digits=3, decimal_places=2)
    basic_accounting_change = models.DecimalField(max_digits=3, decimal_places=2)
    basic_extraordinary = models.DecimalField(max_digits=3, decimal_places=2)
    basic_discontinuous_operations = models.DecimalField(max_digits=3, decimal_places=2)
    basic_continous_operations = models.DecimalField(max_digits=3, decimal_places=2)
    diluted_ni_avail_to_common_stockholders = models.PositiveBigIntegerField()
    average_dilution_earnings = models.PositiveBigIntegerField()

    #income_statemnet expenses
    total_expenses = models.PositiveBigIntegerField()
    selling_general_and_administration_expense = models.PositiveBigIntegerField()
    selling_and_marketing_expenses = models.PositiveBigIntegerField()
    general_and_administarative_expense = models.PositiveBigIntegerField()
    other_general_and_adminstarative_expense = models.PositiveBigIntegerField()
    depreciation_amortization_depletion_income_statement = models.PositiveBigIntegerField()
    research_and_development_expense = models.PositiveBigIntegerField()
    insurance_and_claims_expnese = models.PositiveBigIntegerField()
    rent_and_landing_fees = models.PositiveBigIntegerField()
    salaries_and_wages_expense = models.PositiveBigIntegerField()
    rent_expense_supplemental = models.PositiveBigIntegerField()
    provision_for_doubtful_accounts = models.PositiveBigIntegerField()

    #income_statement interest_income_and_expense
    interest_income = models.IntegerField()
    interest_expense = models.IntegerField()
    net_interest_income = models.IntegerField()
    net_non_operating_interest_income_expense = models.IntegerField()
    interest_expnese_non_operating = models.IntegerField()
    interest_income_non_operating = models.IntegerField()

    #income_statement other_income_and_expenses
    other_income_expense = models.IntegerField()
    other_non_operating_income_expenses = models.IntegerField()
    special_income_charges = models.IntegerField()
    gain_on_sale_of_ppe = models.IntegerField()
    gain_on_sale_of_business = models.IntegerField()
    gain_on_sale_of_security = models.IntegerField()
    other_special_charges = models.IntegerField()
    write_off = models.IntegerField()
    impairment_of_capital_assets = models.IntegerField()
    restructuring_and_merger_acquisition = models.IntegerField()
    securities_amortization = models.IntegerField()
    earnings_from_equity_interest = models.IntegerField()
    earnings_from_equity_interest_net_of_tax = models.IntegerField()
    total_other_finance_cost = models.IntegerField()

    #income_statement taxes
    tax_provision = models.PositiveBigIntegerField()
    tax_effect_of_unusual_items = models.IntegerField()
    tax_rate_for_calculations = models.DecimalField(max_digits=4, decimal_places=3)
    other_taxes = models.IntegerField()

    #income_statement depreciation_and_amortization
    depreciation_amortization_depletion = models.PositiveBigIntegerField()
    amortization_of_intangibles = models.PositiveBigIntegerField()
    depreciation = models.PositiveBigIntegerField()
    amortization = models.PositiveBigIntegerField()
    depletion = models.PositiveBigIntegerField()
    depreciation_and_amortization_in_income_statement = models.PositiveBigIntegerField()

    #income_statement ebitda
    ebitda_value = models.PositiveBigIntegerField()
    normalized_ebitda_value = models.PositiveBigIntegerField()
    ebit_value = models.PositiveBigIntegerField()

    #income_statement dividends_and_shares
    dividend_per_share = models.PositiveBigIntegerField()
    diluted_average_shares = models.PositiveBigIntegerField()
    basic_average_shares = models.PositiveBigIntegerField()
    preferred_stock_dividends = models.PositiveBigIntegerField()
    other_under_preferred_stock_dividend = models.PositiveBigIntegerField()

    #income_statement unusal_items
    total_unusual_items = models.PositiveBigIntegerField()
    total_unusual_items_excluding_goodwill = models.PositiveBigIntegerField()

    #income_statement depreciation
    reconciled_depreciation = models.PositiveBigIntegerField()

    #income_statement pretax_income
    pretax_income_value = models.PositiveBigIntegerField()

    #income_statement special_income_charges
    special_income_charges_value = models.PositiveBigIntegerField()

class BalanceSheet(TimeStampModel):
    stocks_list = models.ForeignKey(StocksList, related_name='balance_sheet', on_delete=models.CASCADE)

    #meta
    period = models.CharField()

    #balance_sheet
    fiscal_date = models.DateField()

    #balance_sheet assets current_assets
    cash = models.PositiveBigIntegerField()
    cash_equivalents = models.PositiveBigIntegerField()
    cash_and_cash_equivalents = models.PositiveBigIntegerField()
    other_short_term_investments = models.PositiveBigIntegerField()
    accounts_receivable = models.PositiveBigIntegerField()
    other_receivables = models.PositiveBigIntegerField()
    inventory = models.PositiveBigIntegerField()
    prepaid_assets = models.PositiveBigIntegerField(null=True)
    restricted_cash = models.PositiveBigIntegerField(null=True)
    assets_held_for_sale = models.PositiveBigIntegerField(null=True)
    hedging_assets = models.PositiveBigIntegerField(null=True)
    other_current_assets = models.PositiveBigIntegerField()
    total_current_assets = models.PositiveBigIntegerField()

    #balance_sheet assets non_current_assets
    propterties = models.IntegerField()
    land_and_improvements = models.PositiveBigIntegerField()
    machinery_furniture_equipment = models.PositiveBigIntegerField()
    construcion_in_progress = models.PositiveBigIntegerField(null=True)
    leases = models.PositiveBigIntegerField()
    accumulated_depreciation = models.PositiveBigIntegerField()
    goodwill = models.PositiveBigIntegerField(null=True)
    investment_properties = models.PositiveBigIntegerField(null=True)
    financial_assets = models.PositiveBigIntegerField(null=True)
    intangible_assets = models.PositiveBigIntegerField(null=True)
    investments_and_advances = models.PositiveBigIntegerField()
    other_non_current_assets = models.PositiveBigIntegerField()
    total_non_current_assets = models.PositiveBigIntegerField()

    #balance_sheet assets
    total_assets = models.PositiveBigIntegerField()

    #balance_sheet liabilities current_liabilities
    accounts_payable = models.PositiveBigIntegerField()
    accrued_expenses = models.PositiveBigIntegerField(null=True)
    short_term_debt = models.PositiveBigIntegerField()
    deferred_revenue = models.PositiveBigIntegerField()
    tax_payable = models.PositiveBigIntegerField(null=True)
    pensions = models.PositiveBigIntegerField(null=True)
    other_current_liabilities = models.PositiveBigIntegerField()
    total_current_liabilities = models.PositiveBigIntegerField()

    #balance_sheet liabilities non_current_liabilities
    long_term_provisions = models.PositiveBigIntegerField(null=True)
    long_term_debt = models.PositiveBigIntegerField()
    provision_for_risks_and_charges = models.PositiveBigIntegerField()
    deferred_liabilities = models.PositiveBigIntegerField(null=True)
    derivative_product_liabilities = models.PositiveBigIntegerField(null=True)
    other_non_current_liabilities = models.PositiveBigIntegerField()
    total_non_current_liabiliteis = models.PositiveBigIntegerField()

    #balance_sheet liabilities
    total_liabilities = models.PositiveBigIntegerField()

    #balance_sheet shareholders_equity
    common_stock = models.PositiveBigIntegerField()
    retained_earnings = models.PositiveBigIntegerField()
    other_shareholders_equity = models.PositiveBigIntegerField()
    tatal_shareholders_equity = models.PositiveBigIntegerField()
    additional_paid_in_capital = models.PositiveBigIntegerField(null=True)
    treasury_stock = models.PositiveBigIntegerField(null=True)
    minority_interest = models.PositiveBigIntegerField(null=True)

class BalanceSheetConsolidated(TimeStampModel):
    stocks_list = models.ForeignKey(StocksList, related_name='balance_sheet_consolidated', on_delete=models.CASCADE)
    
    #meta
    period = models.CharField(max_length=20)

    #balance_sheet
    fiscal_date = models.DateField()
    
    #balance_sheet assets
    total_assets = models.PositiveBigIntegerField()

    #balance_sheet assets current_assets
    total_current_assets = models.PositiveBigIntegerField()
    cash_cash_equivalents_and_short_term_investments = models.PositiveBigIntegerField()
    cash_and_cash_equivalents = models.PositiveBigIntegerField()
    cash_equivalents = models.PositiveBigIntegerField()
    cash_financial = models.PositiveBigIntegerField()
    other_short_term_investments = models.PositiveBigIntegerField()
    restricted_cash = models.PositiveBigIntegerField()

    #balance_sheet asseets current_assets receivables
    total_receivables = models.PositiveBigIntegerField()
    accounts_receivable = models.PositiveBigIntegerField()
    gross_accounts_receivable = models.PositiveBigIntegerField()
    allowance_for_doubtful_accounts_receivable = models.PositiveBigIntegerField()
    receivables_adjustments_allowances = models.PositiveBigIntegerField()
    other_receivables = models.PositiveBigIntegerField()
    due_from_related_parties_current = models.PositiveBigIntegerField()
    taxes_receivable = models.PositiveBigIntegerField()
    accrued_interest_receivable = models.PositiveBigIntegerField()
    notes_receivable = models.PositiveBigIntegerField()
    loans_receivable = models.PositiveBigIntegerField()

    #balance_sheet assets current_assets inventory
    total_inventory = models.PositiveBigIntegerField()
    inventories_adjustments_allowances = models.PositiveBigIntegerField()
    other_inventories = models.PositiveBigIntegerField()
    finished_goods = models.PositiveBigIntegerField()
    work_in_process = models.PositiveBigIntegerField()
    raw_materials = models.PositiveBigIntegerField()

    #balance_sheet assets current_assets prepaid_assets
    prepaid_assets = models.PositiveBigIntegerField()
    current_deferred_assets = models.PositiveBigIntegerField()
    current_deferred_taxes_assets = models.PositiveBigIntegerField()
    assets_held_for_sale_current = models.PositiveBigIntegerField()
    hedging_assets_current = models.PositiveBigIntegerField()
    other_current_assets = models.PositiveBigIntegerField()

    #balance_sheet assets current_assets non_current_assets
    total_non_current_assets = models.PositiveBigIntegerField()
    financial_assets = models.PositiveBigIntegerField()
    investments_and_advances = models.PositiveBigIntegerField()
    other_investments = models.PositiveBigIntegerField()
    investment_in_financial_assets = models.PositiveBigIntegerField()
    held_to_maturity_securities = models.PositiveBigIntegerField()
    available_for_sale_securities = models.PositiveBigIntegerField()
    fin_assets_designated_as_fair_value_through_profit_or_loss_tot = models.PositiveBigIntegerField()
    trading_securities = models.PositiveBigIntegerField()
    long_term_equity_investment = models.PositiveBigIntegerField()
    investments_in_joint_ventures_at_cost = models.PositiveBigIntegerField()
    investments_in_other_ventures_under_equity_method = models.PositiveBigIntegerField()
    investments_in_associates_at_cost = models.PositiveBigIntegerField()
    investments_in_subsidiaries_at_cost = models.PositiveBigIntegerField()
    investment_properties = models.PositiveBigIntegerField()

    #balance_sheet assets current_assets non_current_assets goodwill_and_other_intangible_assets
    goodwill = models.PositiveBigIntegerField()
    other_intangible_assets = models.PositiveBigIntegerField()
    total_goodwill_and_intangible_assets = models.PositiveBigIntegerField()

    #balance_sheet assets current_assets non_current_assets
    net_ppe = models.PositiveBigIntegerField()
    gross_ppe = models.PositiveBigIntegerField()
    accumulated_depreciation = models.IntegerField()
    leases = models.PositiveBigIntegerField()
    construction_in_progress = models.PositiveBigIntegerField()
    other_properties = models.PositiveBigIntegerField()
    machinery_furniture_equipment = models.PositiveBigIntegerField()
    buildings_and_improvements = models.PositiveBigIntegerField()
    land_and_improvements = models.PositiveBigIntegerField()
    properties = models.PositiveBigIntegerField()
    non_current_accounts_receivable = models.PositiveBigIntegerField()
    non_current_note_receivables = models.PositiveBigIntegerField()
    due_from_related_parties_non_current = models.PositiveBigIntegerField()
    non_current_prepaid_assets = models.PositiveBigIntegerField()
    non_current_deferred_assets = models.PositiveBigIntegerField()
    non_current_deferred_taxes_assets = models.PositiveBigIntegerField()
    defined_pension_benefit = models.PositiveBigIntegerField()
    other_non_current_assets = models.PositiveBigIntegerField()

    #balance_sheet liabilities
    total_liabilities_net_minority_interest = models.PositiveBigIntegerField()

    #balance_sheet liabilities current_liabilities
    total_current_liabilities = models.PositiveBigIntegerField()
    current_debt_and_capital_lease_obligation = models.PositiveBigIntegerField()
    current_debt = models.PositiveBigIntegerField()
    current_capital_lease_obligation = models.PositiveBigIntegerField()
    other_current_borrowings = models.PositiveBigIntegerField()
    line_of_credit = models.PositiveBigIntegerField()
    commercial_paper = models.PositiveBigIntegerField()
    current_notes_payable = models.PositiveBigIntegerField()
    current_provisions = models.PositiveBigIntegerField()

    #balance_sheet liabilities current_liabilities payables_and_accrued_expenses
    total_payables_and_accrued_expenses = models.PositiveBigIntegerField()
    accounts_payable = models.PositiveBigIntegerField()
    current_accrued_expenses = models.PositiveBigIntegerField()
    interest_payable = models.PositiveBigIntegerField()
    payables = models.PositiveBigIntegerField()
    other_payable = models.PositiveBigIntegerField()
    due_to_related_parties_current = models.PositiveBigIntegerField()
    dividends_payable = models.PositiveBigIntegerField()
    total_tax_payable = models.PositiveBigIntegerField()
    income_tax_payable = models.PositiveBigIntegerField()

    #balance_sheet liabilities current_liabilities
    pension_and_other_post_retirement_benefit_plans_current = models.PositiveBigIntegerField()
    employee_benefits = models.PositiveBigIntegerField()
    current_deferred_liabilities = models.PositiveBigIntegerField()
    current_deferred_revenue = models.PositiveBigIntegerField()
    current_deferred_taxes_liabilities = models.PositiveBigIntegerField()
    other_current_liabilities = models.PositiveBigIntegerField()
    liabilities_held_for_sale_non_current = models.PositiveBigIntegerField()

    #balance_sheet liabilities non_current_liabilities
    total_non_current_liabilities_net_minority_interest = models.PositiveBigIntegerField()

    #balance_sheet liabilities non_current_liabilities long_term_debt_and_capital_lease_obligation
    total_long_term_debt_and_capital_lease_obligation = models.PositiveBigIntegerField()
    long_term_debt = models.PositiveBigIntegerField()
    long_term_capital_lease_obligation = models.PositiveBigIntegerField()

    #balance_sheet liabilities non_current_liabilities
    long_term_provisions = models.PositiveBigIntegerField()
    non_current_pension_and_other_postretirement_benefit_plans = models.PositiveBigIntegerField()
    non_current_accrued_expenses = models.PositiveBigIntegerField()
    due_to_related_parties_non_current = models.PositiveBigIntegerField()
    trade_and_other_payables_non_current = models.PositiveBigIntegerField()
    non_current_deferred_liabilities = models.PositiveBigIntegerField()
    non_current_deferred_revenue = models.PositiveBigIntegerField()
    non_current_deferred_taxes_liabilities = models.PositiveBigIntegerField()
    other_non_current_liabilities = models.PositiveBigIntegerField()
    preferred_securities_outside_stock_equity = models.PositiveBigIntegerField()
    derivative_product_liabilities = models.PositiveBigIntegerField()
    capital_lease_obligations = models.PositiveBigIntegerField()
    restricted_common_stock = models.PositiveBigIntegerField()

    #balance_sheet equity
    total_equity_gross_minority_interest = models.PositiveBigIntegerField()
    stockholders_equity = models.PositiveBigIntegerField()
    common_stock_equity = models.PositiveBigIntegerField()
    preferred_stock_equity = models.PositiveBigIntegerField()
    other_equity_interest = models.PositiveBigIntegerField()
    minority_interest = models.PositiveBigIntegerField()
    total_capitalization = models.PositiveBigIntegerField()
    net_tangible_assets = models.PositiveBigIntegerField()
    tangible_book_value = models.PositiveBigIntegerField()
    invested_capital = models.PositiveBigIntegerField()
    working_capital = models.IntegerField()

    #balance_sheet equity capital_stock
    common_stock = models.PositiveBigIntegerField()
    preferred_stock = models.PositiveBigIntegerField()
    total_partnership_capital = models.PositiveBigIntegerField()
    general_partnership_capital = models.PositiveBigIntegerField()
    limited_partnership_capital = models.PositiveBigIntegerField()
    capital_stock = models.PositiveBigIntegerField()
    other_capital_stock = models.PositiveBigIntegerField()
    additional_paid_in_capital = models.PositiveBigIntegerField()
    retained_earnings = models.IntegerField()
    treasury_stock = models.PositiveBigIntegerField()
    treasury_shares_number = models.PositiveBigIntegerField()
    ordinary_shares_number = models.PositiveBigIntegerField()
    preferred_shares_number = models.PositiveBigIntegerField()
    share_issued = models.PositiveBigIntegerField()

    #balance_sheet equity_adjustments
    gains_losses_not_affecting_retained_earnings = models.IntegerField()
    other_equity_adjustments = models.IntegerField()
    fixed_assets_revaluation_reserve = models.PositiveBigIntegerField()
    foreign_currency_translation_adjustments = models.PositiveBigIntegerField()
    minimum_pension_liabilities = models.PositiveBigIntegerField()
    unrealized_gain_loss = models.PositiveBigIntegerField()

    #balance_sheet equity
    net_debt = models.PositiveBigIntegerField()
    total_debt = models.PositiveBigIntegerField()

class CashFlow(TimeStampModel):
    stocks_list = models.ForeignKey(StocksList, related_name='cashflow', on_delete=models.CASCADE)
    
    #meta
    period = models.CharField(max_length=20)

    #cash_flow
    fiscal_date = models.DateField()
    quarter = models.IntegerField()

    #cash_flow operating_activities
    net_income = models.PositiveBigIntegerField()
    depreciation = models.PositiveBigIntegerField()
    deferred_taxes = models.PositiveBigIntegerField()
    stock_based_compensation = models.PositiveBigIntegerField()
    other_non_cash_items = models.BigIntegerField()
    accounts_receivable = models.BigIntegerField()
    accounts_payable = models.PositiveBigIntegerField()
    other_assets_liabilities = models.BigIntegerField()
    operating_cash_flow = models.PositiveBigIntegerField()

    #cash_flow investing_activities
    capital_expenditures = models.BigIntegerField()
    net_intangibles = models.BigIntegerField(null=True)
    net_acquisitions = models.BigIntegerField(null=True)
    purchase_of_investments = models.BigIntegerField()
    sale_of_investments = models.PositiveBigIntegerField()
    other_investing_activity = models.BigIntegerField()
    investing_cash_flow = models.BigIntegerField()

    #cash_flow financing_activities
    long_term_debt_issuance = models.BigIntegerField(null=True)
    long_term_debt_payments = models.BigIntegerField()
    short_term_debt_issuance = models.BigIntegerField()
    common_stock_issuance = models.BigIntegerField(null=True)
    common_stock_repurchase = models.BigIntegerField()
    common_dividends = models.BigIntegerField()
    other_financing_charges = models.BigIntegerField()
    financing_cash_flow = models.BigIntegerField()

    #cash_flow
    end_cash_position = models.PositiveBigIntegerField()
    income_tax_paid = models.PositiveBigIntegerField()
    interest_paid = models.PositiveBigIntegerField()
    free_cash_flow = models.PositiveBigIntegerField()

class CashFlowConsolidated(TimeStampModel):
    stocks_list = models.ForeignKey(StocksList, related_name='cashflowconslidated', on_delete=models.CASCADE)
    
    #cash_flow
    fiscal_date = models.DateField()
    
    #cash_flow cash_flow_from_operating_activities
    net_income_from_continuing_operations = models.BigIntegerField()
    operating_cash_flow = models.BigIntegerField()
    cash_flow_from_continuing_operating_activities = models.BigIntegerField()
    cash_from_discontinued_operating_activities = models.BigIntegerField()
    cash_flow_from_discontinued_operation = models.BigIntegerField()
    free_cash_flow = models.BigIntegerField()
    cash_flows_from_used_in_operating_activities_direct = models.BigIntegerField()
    taxes_refund_paid = models.BigIntegerField()
    taxes_refund_paid_direct = models.BigIntegerField()
    interest_received = models.BigIntegerField()
    interest_received_direct = models.BigIntegerField()
    interest_paid = models.BigIntegerField()
    interest_paid_direct = models.BigIntegerField()
    dividend_received = models.BigIntegerField()
    dividend_received_direct = models.BigIntegerField()
    dividend_paid = models.BigIntegerField()
    dividend_paid_direct = models.BigIntegerField()
    change_in_working_capital = models.BigIntegerField()
    change_in_other_working_capital = models.BigIntegerField()
    change_in_receivables = models.BigIntegerField()
    changes_in_account_receivables = models.BigIntegerField()
    change_in_payables_and_accrued_expense = models.BigIntegerField()
    change_in_accrued_expense = models.BigIntegerField()
    change_in_payable = models.BigIntegerField()
    change_in_dividend_payable = models.BigIntegerField()
    change_in_account_payable = models.BigIntegerField()
    change_in_tax_payable = models.BigIntegerField()
    change_in_income_tax_payable = models.BigIntegerField()
    change_in_interest_payable = models.BigIntegerField()
    change_in_other_current_liabilities = models.BigIntegerField()
    change_in_other_current_assets = models.BigIntegerField()
    change_in_inventory = models.BigIntegerField()
    change_in_prepaid_assets = models.BigIntegerField()
    other_non_cash_items = models.BigIntegerField()
    excess_tax_benefit_from_stock_based_compensation = models.BigIntegerField()
    stock_based_compensation = models.BigIntegerField()
    unrealized_gain_loss_on_investment_securities = models.BigIntegerField()
    provision_and_write_off_of_assets = models.BigIntegerField()
    asset_impairment_charge = models.BigIntegerField()
    amortization_of_securities = models.BigIntegerField()
    deferred_tax = models.BigIntegerField()
    deferred_income_tax = models.BigIntegerField()
    depreciation_amortization_depletion = models.BigIntegerField()
    depletion = models.BigIntegerField()
    depreciation_and_amortization = models.BigIntegerField()
    amortization_cash_flow = models.BigIntegerField()
    amortization_of_intangibles = models.BigIntegerField()
    depreciation = models.BigIntegerField()
    operating_gains_losses = models.BigIntegerField()
    pension_and_employee_benefit_expense = models.BigIntegerField()
    earnings_losses_from_equity_investments = models.BigIntegerField()
    gain_loss_on_investment_securities = models.BigIntegerField()
    net_foreign_currency_exchange_gain_loss = models.BigIntegerField()
    gain_loss_on_sale_of_ppe = models.BigIntegerField()
    gain_loss_on_sale_of_business = models.BigIntegerField()

    #cash_flow cash_flow_from_investing_activities
    investing_cash_flow = models.BigIntegerField()
    cash_flow_from_continuing_investing_activities = models.BigIntegerField()
    cash_from_discontinued_investing_activities = models.BigIntegerField()
    net_other_investing_changes = models.BigIntegerField()
    interest_received_cfi = models.BigIntegerField()
    dividends_received_cfi = models.BigIntegerField()
    net_investment_purchase_and_sale = models.BigIntegerField()
    sale_of_investment = models.BigIntegerField()
    purchase_of_investment = models.BigIntegerField()
    net_investment_properties_purchase_and_sale = models.BigIntegerField()
    sale_of_investment_properties = models.BigIntegerField()
    purchase_of_investment_properties = models.BigIntegerField()
    net_business_purchase_and_sale = models.BigIntegerField()
    sale_of_business = models.BigIntegerField()
    purchase_of_business = models.BigIntegerField()
    net_intangibles_purchase_and_sale = models.BigIntegerField()
    sale_of_intangibles = models.BigIntegerField()
    purchase_of_intangibles = models.BigIntegerField()
    net_ppe_purchase_and_sale = models.BigIntegerField()
    sale_of_ppe = models.BigIntegerField()
    purchase_of_ppe = models.BigIntegerField()
    capital_expenditure_reported = models.BigIntegerField()
    capital_expenditure = models.BigIntegerField()

    #cash_flow cash_flow_from_financing_activities
    financing_cash_flow = models.BigIntegerField()
    cash_flow_from_continuing_financing_activities = models.BigIntegerField()
    cash_from_discontinued_financing_activities = models.BigIntegerField()
    net_other_financing_charges = models.BigIntegerField()
    interest_paid_cff = models.BigIntegerField()
    proceeds_from_stock_option_exercised = models.BigIntegerField()
    cash_dividends_paid = models.BigIntegerField()
    preferred_stock_dividend_paid = models.BigIntegerField()
    common_stock_dividend_paid = models.BigIntegerField()
    net_preferred_stock_issuance = models.BigIntegerField()
    preferred_stock_payments = models.BigIntegerField()
    preferred_stock_issuance = models.BigIntegerField()
    net_common_stock_issuance = models.BigIntegerField()
    common_stock_payments = models.BigIntegerField()
    common_stock_issuance = models.BigIntegerField()
    repurchase_of_capital_stock = models.BigIntegerField()
    net_issuance_payments_of_debt = models.BigIntegerField()
    net_short_term_debt_issuance = models.BigIntegerField()
    short_term_debt_payments = models.BigIntegerField()
    short_term_debt_issuance = models.BigIntegerField()
    net_long_term_debt_issuance = models.BigIntegerField()
    long_term_debt_payments = models.BigIntegerField()
    long_term_debt_issuance = models.BigIntegerField()
    issuance_of_debt = models.BigIntegerField()
    repayment_of_debt = models.BigIntegerField()
    issuance_of_capital_stock = models.BigIntegerField()

    #cash_flow supplemental_data
    interest_paid = models.BigIntegerField()
    income_tax_paid = models.BigIntegerField()

    #cash_flow foreign_and_domestic_sales
    foreign_sales = models.BigIntegerField()
    domestic_sales = models.BigIntegerField()
    adjusted_geography_segment_data = models.BigIntegerField()

    #cash_flow cash_position
    beginning_cash_position = models.BigIntegerField()
    end_cash_position = models.BigIntegerField()
    changes_in_cash = models.BigIntegerField()
    other_cash_adjustment_outside_change_in_cash = models.BigIntegerField()
    other_cash_adjustment_inside_change_in_cash = models.BigIntegerField()
    effect_of_exchange_rate_changes = models.BigIntegerField()

    #cash_flow direct_method_cash_flow
    classes_of_cash_receipts_from_operating_activities = models.BigIntegerField()
    other_cash_receipts_from_operating_activities = models.BigIntegerField()
    receipts_from_government_grants = models.BigIntegerField()
    receipts_from_customers = models.BigIntegerField()
    classes_of_cash_payments = models.BigIntegerField()
    other_cash_payments_from_operating_activities = models.BigIntegerField()
    payments_on_behalf_of_employees = models.BigIntegerField()
    payments_to_suppliers_for_goods_and_services = models.BigIntegerField()



#Analysis ---------------
class EarningsEstimate(TimeStampModel):
    stocks_list = models.ForeignKey(StocksList, related_name='earnings_estimate', on_delete=models.CASCADE)

    date = models.DateField()
    period = models.CharField(max_length=20)
    number_of_analysts = models.IntegerField()
    avg_estimate = models.DecimalField(max_digits=3, decimal_places=2)
    low_estimate = models.DecimalField(max_digits=3, decimal_places=2)
    year_ago_eps = models.DecimalField(max_digits=3, decimal_places=2)

class RevenueEstimate(TimeStampModel):
    stocks_list = models.ForeignKey(StocksList, related_name='revenue_estimate', on_delete=models.CASCADE)

    date = models.DateField()
    period = models.CharField(max_length=20)
    number_of_analysts = models.IntegerField()
    avg_estimate = models.PositiveBigIntegerField()
    low_estimate = models.PositiveBigIntegerField()
    high_estimate = models.PositiveBigIntegerField()
    year_ago_sales = models.PositiveBigIntegerField(null=True)
    sales_growth = models.DecimalField(max_digits=6, decimal_places=2, null=True)

class EPSTrend(TimeStampModel):
    stocks_list = models.ForeignKey(StocksList, related_name='eps_trend', on_delete=models.CASCADE)

    date = models.DateField()
    period = models.CharField(max_length=20)
    current_estimate = models.DecimalField(max_digits=5, decimal_places=2)
    seven_days_ago = models.DecimalField(max_digits=5, decimal_places=2)
    thirty_days_ago = models.DecimalField(max_digits=5, decimal_places=2)
    sixty_days_ago = models.DecimalField(max_digits=5, decimal_places=2)
    ninety_days_ago = models.DecimalField(max_digits=5, decimal_places=2)

class EPSRevisions(TimeStampModel):
    stocks_list = models.ForeignKey(StocksList, related_name='eps_revisions', on_delete=models.CASCADE)

    date = models.DateField()
    period = models.CharField(max_length=20)
    up_last_week = models.IntegerField()
    up_last_month = models.IntegerField()
    down_last_week = models.IntegerField()
    down_last_month = models.IntegerField()

class GrowthEstimates(TimeStampModel):
    stocks_list = models.ForeignKey(StocksList, related_name='growth_estimate', on_delete=models.CASCADE)
    
    current_quarter = models.DecimalField(max_digits=4, decimal_places=3)
    next_quarter = models.DecimalField(max_digits=4, decimal_places=2)
    current_year = models.DecimalField(max_digits=5, decimal_places=3)
    next_year = models.DecimalField(max_digits=11, decimal_places=9)
    next_5_years_pa = models.DecimalField(max_digits=11, decimal_places=9)
    past_5_years_pa = models.DecimalField(max_digits=7, decimal_places=5)

class Recommendations(TimeStampModel):
    stocks_list = models.ForeignKey(StocksList, related_name='recomendations', on_delete=models.CASCADE)

    current_month_strong_buy = models.IntegerField()
    current_month_buy = models.IntegerField()
    current_month_hold = models.IntegerField()
    current_month_sell = models.IntegerField()
    current_month_strong_sell = models.IntegerField()
    
    previous_month_strong_buy = models.IntegerField()
    previous_month_buy = models.IntegerField()
    previous_month_hold = models.IntegerField()
    previous_month_sell = models.IntegerField()
    previous_month_strong_sell = models.IntegerField()
    
    two_months_ago_strong_buy = models.IntegerField()
    two_months_ago_buy = models.IntegerField()
    two_months_ago_hold = models.IntegerField()
    two_months_ago_sell = models.IntegerField()
    two_months_ago_strong_sell = models.IntegerField()
    
    three_months_ago_strong_buy = models.IntegerField()
    three_months_ago_buy = models.IntegerField()
    three_months_ago_hold = models.IntegerField()
    three_months_ago_sell = models.IntegerField()
    three_months_ago_strong_sell = models.IntegerField()
    
    rating = models.DecimalField(max_digits=3, decimal_places=1)

class PriceTarget(TimeStampModel):
    stocks_list = models.ForeignKey(StocksList, related_name='price_target', on_delete=models.CASCADE)

    high = models.IntegerField()
    median = models.IntegerField()
    low = models.IntegerField()
    average = models.DecimalField(max_digits=5, decimal_places=2)
    current = models.DecimalField(max_digits=11, decimal_places=4)

class AnalystRatingsLight(TimeStampModel):
    stocks_list = models.ForeignKey(StocksList, related_name='analyst_rating_light', on_delete=models.CASCADE)

    date = models.DateField()
    firm = models.CharField(max_length=20)
    rating_change = models.CharField(max_length=20)
    rating_current = models.CharField(max_length=20)
    rating_prior = models.CharField(max_length=20)

class AnalystRatingsUS(TimeStampModel):
    stocks_list = models.ForeignKey(StocksList, related_name='analyst_rating_us', on_delete=models.CASCADE)

    date = models.DateField()
    firm = models.CharField(max_length=20)
    analyst_name = models.CharField(max_length=20)
    rating_change = models.CharField(max_length=20)
    rating_current = models.CharField(max_length=20)
    rating_prior = models.CharField(max_length=20)
    time = models.TimeField()
    action_price_target = models.CharField(max_length=20)
    price_target_current = models.IntegerField(null=True)
    price_target_prior = models.IntegerField(null=True)



#Regulatory
#Regulatory Edgar Fillings
class EdgarFillingsArchive(TimeStampModel):
    stocks_list = models.ForeignKey(StocksList, related_name='edgar_fillings_archive', on_delete=models.CASCADE)

    cik = models.IntegerField()
    filled_at = models.PositiveBigIntegerField()

    filling_url = models.CharField(max_length=255)
    form_type = models.CharField(max_length=20)

class EdgarFillingsArchiveFiles(models.Model):
    edgar_fillings = models.ForeignKey(EdgarFillingsArchive, related_name='edgar_fillings_archive_files', on_delete=models.CASCADE)
    name = models.CharField(max_length=50)
    size = models.IntegerField(null=True, blank=True)
    type = models.CharField(max_length=20)
    url = models.CharField(max_length=255)

class InsiderTransactions(TimeStampModel):
    stocks_list = models.ForeignKey(StocksList, related_name='insider_transactions', on_delete=models.CASCADE)

    full_name = models.CharField(max_length=255)
    position = models.CharField(max_length=50)
    date_reported = models.DateField()
    is_direct = models.BooleanField()
    shares = models.IntegerField()
    value = models.IntegerField()
    description = models.CharField(max_length=50)

class InstitutionalHolders(TimeStampModel):
    stocks_list = models.ForeignKey(StocksList, related_name='institutional_holders', on_delete=models.CASCADE)

    entity_name = models.CharField(max_length=255)
    date_reported = models.DateField()
    shares = models.PositiveBigIntegerField()
    value = models.PositiveBigIntegerField()
    percent_held = models.DecimalField(max_digits=6, decimal_places=4)

class FundHolders(TimeStampModel):
    stocks_list = models.ForeignKey(StocksList, related_name='fund_holders', on_delete=models.CASCADE)
    
    entity_name = models.CharField(max_length=255)
    date_reported = models.DateField()
    shares = models.PositiveBigIntegerField()
    value = models.PositiveBigIntegerField()
    percent_held = models.DecimalField(max_digits=6, decimal_places=4)
