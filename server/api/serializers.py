from rest_framework import serializers
from .models import (
    #Error List
    Error,
    ErrorList,

    #Reference Data
    AssetList,
    StocksList,
    ForexPairsList,
    CryptocurrenciesList,
    FundsList,
    MutualfundsList,
    BondsList,
    ETFsList,
    ETFsListShort,
    CommoditiesList,
    ExchangeSchedule,
    TradingSessions,

    #Core Data
    TimeSeries,

    #MFs
    MFsPerformanceTrailingReturns,
    MFsPerformanceAnnualTotalReturns,
    MFsPerformanceQuaterlyTotalReturns,
    MFsPerformanceLoadAdjustedReturn,
    MFsPerformance,
    MFsRiskVolatilityMeasures,
    MFsRiskValuationMetrics,
    MFsRisk,
    MFsRatings,
    MFsCompositionMajorMarketSectors,
    MFsCompositionAssetAllocation,
    MFsCompositionTopHoldings,
    MFsCompositionBondBreakdownCreditQuality,
    MFsCompositionBondBreakdown,
    MFsComposition,
    MFsPurchaseInfo,
    MFsSustainability,
    MFsAllData,

    #ETFs
    ETFsPerformanceTrailingReturns,
    ETFsPerformanceAnnualTotalReturns,
    ETFsPerformance,
    ETFsRisk,
    ETFsCompositionMajorMarketSectors,
    ETFsCompositionAssetAllocation,
    ETFsCompositionCountryAllocation,
    ETFsCompositionTopHoldings,
    ETFsCompositionBondBreakdownCreditQuality,
    ETFsCompositionBondBreakdown,
    ETFsComposition,
    ETFsAllData,

    #Fundamentals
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

    #Analysis
    EarningsEstimate,
    RevenueEstimate,
    EPSTrend,
    EPSRevisions,
    GrowthEstimates,
    Recommendations,
    PriceTarget,
    AnalystRatingsLight,
    AnalystRatingsUS,

    #Regulatory
    EdgarFillingsArchiveFiles,
    EdgarFillingsArchive,
    InsiderTransactions,
    InstitutionalHolders,
    FundHolders,)


# Abstract
class TimeStampModelSerializer(serializers.ModelSerializer):
    class Meta:
        abstract = True

    def get_fields(self):
        fields = super().get_fields()
        fields.pop('created_at', None)
        fields.pop('updated_at', None)
        return fields

# Error List
class ErrorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Error
        fields = '__all__'

class ErrorListSerializer(serializers.ModelSerializer):
    class Meta:
        model = ErrorList
        fields = '__all__'

# Reference Data
class AssetSerializer(serializers.ModelSerializer):
    class Meta:
        model = AssetList
        fields = ['symbol', 'exchange', 'asset_type']
    
    def create(self, validated_data):
        asset_type = self.context.get('asset_type')

        model_map = {
            'stock': StocksList,
            'forex': ForexPairsList,
            'commodities': CommoditiesList,
            'crypto': CryptocurrenciesList,
            'funds': FundsList,
            'mutualfunds': MutualfundsList,
            'bonds': BondsList,
            'etfs': ETFsList,
            'etfsshort': ETFsListShort
        }

        asset = AssetList.objects.create(
            asset_type=asset_type
            **{k: validated_data[k] for k in ['symbol', 'exchange']}
        )

        data = validated_data.pop('data')
        
        for item in data:
            asset_fields = ['symbol', 'exchange', 'asset_type']
            asset_data = {i: item[i] for i in asset_fields}
            asset = AssetList.objects.create(**asset_data)

            ModelClass = model_map.get(asset_type)
            if ModelClass:
                model_fields = [f.name for f in ModelClass._meta.get_fields()]
                list_data = {i: v for i, v in item.items() if i in model_fields and i not in asset_fields}
                ModelClass.objects.create(asset=asset, **list_data)

            return asset

class TradingSessionsSerializer(TimeStampModelSerializer):
    class Meta:
        model = TradingSessions
        fields = '__all__'

class ExchangeScheduleSerializer(TimeStampModelSerializer):
    trading_sessions = TradingSessionsSerializer(many=True)
    class Meta:
        model = ExchangeSchedule
        fields = '__all__'

    def create(self, validated_data):
        trading_sessions_data = validated_data.pop('sessions', [])
        instance, _ = ExchangeSchedule.objects.get_or_create(
            title = validated_data['title'],
            defaults = validated_data
            )
        
        for session in trading_sessions_data:
            TradingSessions.objects.get_or_create(
                exchange=instance,
                open_time = validated_data['open_time'],
                close_time = validated_data['close_time'],
                session_name = validated_data['session_name'],
                session_type = validated_data['session_type'],
                defaults = session   
            )
        
        return instance


# Core Data 
class TimeSeriesSerializer(serializers.ModelSerializer):
    class Meta:
        model = TimeSeries
        fields = '__all__'


# MFs
class MFsListSerializer(TimeStampModelSerializer):
    class Meta:
        model = MutualfundsList
        fields = '__all__'

    def create(self, validated_data):
        instance, _ = MutualfundsList.objects.get_or_create(
            symbol=validated_data['symbol'],
            defaults=validated_data
        )

        return instance

class MFsPerformanceTrailingReturnsSerializer(TimeStampModelSerializer):
    class Meta:
        model = MFsPerformanceTrailingReturns
        exclude = ['mfs_performance']

class MFsPerformanceAnnualTotalReturnsSerializer(TimeStampModelSerializer):
    class Meta:
        model = MFsPerformanceAnnualTotalReturns
        exclude = ['mfs_performance']

class MFsPerformanceQuaterlyTotalReturnsSerializer(TimeStampModelSerializer):
    class Meta:
        model = MFsPerformanceQuaterlyTotalReturns
        exclude = ['mfs_performance']

class MFsPerformanceLoadAdjustedReturnSerializer(TimeStampModelSerializer):
    class Meta:
        model = MFsPerformanceLoadAdjustedReturn
        exclude = ['mfs_performance']

class MFsPerformanceSerializer(TimeStampModelSerializer):
    trailing_returns = MFsPerformanceTrailingReturnsSerializer(many=True)
    annual_total_returns = MFsPerformanceAnnualTotalReturnsSerializer(many=True)
    quarterly_total_returns = MFsPerformanceQuaterlyTotalReturnsSerializer(many=True)
    load_adjusted_returns = MFsPerformanceLoadAdjustedReturnSerializer(many=True)
    
    class Meta:
        model = MFsPerformance
        fields = [
            'trailing_returns',
            'annual_total_returns',
            'quarterly_total_returns',
            'load_adjusted_returns'
        ]
    
    def create(self, validated_data, symbol):
        trailing_returns_data = validated_data.pop('trailing_returns', [])
        annual_total_returns_data = validated_data.pop('annual_total_returns', [])
        quarterly_total_returns_data = validated_data.pop('quarterly_total_returns', [])
        load_adjusted_returns_data = validated_data.pop('load_adjusted_returns', [])

        symbol = self.context.get('symbol')
        mfs_list = MutualfundsList.objects.get(symbol=symbol)

        mfs_performance, _ = MFsPerformance.objects.get_or_create(
            mfs_list=mfs_list
        )

        for item in trailing_returns_data:
            MFsPerformanceTrailingReturns.objects.get_or_create(
                mfs_performance=mfs_performance,
                defaults=item
                )
        for item in annual_total_returns_data:
            MFsPerformanceAnnualTotalReturns.objects.get_or_create(
                mfs_performance=mfs_performance,
                defaults=item
                )
        for item in quarterly_total_returns_data:
            MFsPerformanceQuaterlyTotalReturns.objects.get_or_create(
                mfs_performance=mfs_performance,
                defaults=item
                )
        for item in load_adjusted_returns_data:
            MFsPerformanceLoadAdjustedReturn.objects.get_or_create(
                mfs_performance=mfs_performance,
                defaults=item
                )
        
        return mfs_performance


class MFsRiskVolatilityMeasuresSerializer(TimeStampModelSerializer):
    class Meta:
        model = MFsRiskVolatilityMeasures
        exclude = ['mfs_risk']
        
class MFsRiskValuationMetricsSerializer(TimeStampModelSerializer):
    class Meta:
        model = MFsRiskValuationMetrics
        exclude = ['mfs_risk']

class MFsRiskSerializer(TimeStampModelSerializer):
    volatility_measures = MFsRiskVolatilityMeasuresSerializer(many=True)
    valuation_metrics = MFsRiskValuationMetricsSerializer(many=True)
    
    class Meta:
        model = MFsRisk
        fields = [
            'volatility_measures',
            'valuation_metrics'
        ]
    
    def create(self, validated_data):
        volatility_measures_data = validated_data.pop('volatility_measures', [])
        valuation_metrics_data = validated_data.pop('valuation_metrics', [])

        symbol = self.context.get('symbol')
        mfs_list = MFsRisk.objects.get(symbol=symbol)

        mfs_risk = MFsRisk.objects.get_or_create(
            mfs_list=mfs_list
        )

        for item in volatility_measures_data:
            MFsRiskVolatilityMeasures.objects.get_or_create(
                mfs_risk=mfs_risk, 
                defaults=item
                )
        for item in valuation_metrics_data:
            MFsRiskValuationMetrics.objects.get_or_create(
                mfs_risk=mfs_risk, 
                defaults=item
                )

        return mfs_risk

class MFsRatingsSerializer(TimeStampModelSerializer):
    class Meta:
        model = MFsRatings
        exclude = ['mfs_list']

class MFsCompositionMajorMarketSectorsSerializer(TimeStampModelSerializer):
    class Meta:
        model = MFsCompositionMajorMarketSectors
        exclude = ['mfs_composition']

class MFsCompositionAssetAllocationSerializer(TimeStampModelSerializer):
    class Meta:
        model = MFsCompositionAssetAllocation
        exclude = ['mfs_composition']

class MFsCompositionTopHoldingsSerializer(TimeStampModelSerializer):
    class Meta:
        model = MFsCompositionTopHoldings
        exclude = ['mfs_composition']

class MFsCompositionBondBreakdownCreditQualitySerializer(TimeStampModelSerializer):
    class Meta:
        model = MFsCompositionBondBreakdownCreditQuality
        exclude = ['mfs_bond_breakdown']

class MFsCompositionBondBreakdownSerializer(TimeStampModelSerializer):
    credit_qualtity = MFsCompositionBondBreakdownCreditQualitySerializer(many=True)
    
    class Meta:
        model = MFsCompositionBondBreakdown
        fields = [
            'average_maturity_fund',
            'average_maturity_category',
            'average_duration_fund',
            'average_duration_category',
            'credit_quality'
        ]

    def to_internal_value(self, data):
        flattend = {
            'average_maturity_fund':data.get('average_maturity', {}).get('fund'),
            'average_maturity_category':data.get('average_maturity', {}).get('category'),
            'average_duration_fund':data.get('average_duration', {}).get('fund'),
            'average_duration_category':data.get('average_duration', {}).get('category'),
            'credit_quality':data.get('credit_quality')
        }
        return super().to_internal_value(flattend)

class MFsCompositionSerializer(TimeStampModelSerializer):
    major_market_sectors = MFsCompositionMajorMarketSectorsSerializer(many=True)
    asset_allocation = MFsCompositionAssetAllocationSerializer(many=True)
    top_holdings = MFsCompositionTopHoldingsSerializer(many=True)
    bond_breakdown = MFsCompositionBondBreakdownSerializer(many=True)
    
    class Meta:
        model = MFsComposition
        fields = [
            'major_market_sectors',
            'asset_allocation',
            'top_holdings',
            'bond_breakdown'
        ]
    
    def  create(self, validated_data):
        major_market_sectors_data = validated_data.pop('major_market_sectors', [])
        asset_allocation_data = validated_data.pop('asset_allocation', [])
        top_holdings_data = validated_data.pop('top_holdings', [])
        bond_breakdown_data = validated_data.pop('bond_breakdown', [])

        symbol = self.context.get('symbol')
        mfs_list = MutualfundsList.objects.get(symbol=symbol)
        
        mfs_composition = MFsComposition.objects.get_or_create(
            mfs_list=mfs_list
        )

        for item in major_market_sectors_data:
            MFsCompositionMajorMarketSectors.objects.create(
                mfs_composition=mfs_composition,
                defaults=item)
        for item in asset_allocation_data:
            MFsCompositionAssetAllocation.objects.create(
                mfs_composition=mfs_composition,
                defaults=item)
        for item in top_holdings_data:
            MFsCompositionTopHoldings.objects.create(
                mfs_composition=mfs_composition,
                defaults=item)
        for item in bond_breakdown_data:
            MFsCompositionBondBreakdown.objects.create(
                mfs_composition=mfs_composition,
                defaults=item)
        
        return mfs_composition

class MFsPurchaseInfoSerializer(TimeStampModelSerializer):
    twelve_month_low = serializers.FloatField(source='12_months_low')
    twelve_month_high = serializers.FloatField(source='12_month_high')

    class Meta:
        model = MFsPurchaseInfo
        exclude = 'mfs_list'

    def create(self, validated_data):
        symbol = self.context.get('symbol')
        mfs_list = MutualfundsList.objects.get(symbol=symbol)
        
        instance, _ = MFsPurchaseInfo.objects.get_or_create(
            mfs_list=mfs_list,
            defaults=validated_data
        )
        
        return instance

class MFsSustainabilitySerializer(TimeStampModelSerializer):
    class Meta:
        model = MFsSustainability
        exclude = 'mfs_list'
    
    def create(self, validated_data):
        symbol = self.context.get('symbol')
        mfs_list = MutualfundsList.objects.get(symbol=symbol)

        instance, _ = MFsSustainability.objects.get_or_create(
            mfs_list=mfs_list,
            defaults=validated_data
        )

        return instance

class MFsAllDataSerializer(TimeStampModelSerializer):
    mf_yield = serializers.DecimalField(source='yield', max_digits=5, decimal_places=4)
    
    class Meta:
        model = MFsAllData
        exclude = 'mfs_list'

    def create(self, validated_data):
        symbol = self.context.get('symbol')
        mfs_list = MutualfundsList.objects.get(symbol=symbol)

        instance, _ = MFsAllData.objects.get_or_create(
            mfs_list=mfs_list,
            defaults=validated_data
        )

        return instance


# ETFs
class ETFsListShortSerializer(TimeStampModelSerializer):
    class Meta:
        model = ETFsListShort
        fields = '__all__'

    def create(self, validated_data):
        
        instance, _ = ETFsListShort.objects.get_or_create(
            symbol=validated_data['symbol'],
            mic_code=validated_data['mic_code'],
            defaults=validated_data
        )

        return instance

class ETFsPerformanceTrailingReturnsSerializer(TimeStampModelSerializer):
    class Meta:
        model = ETFsPerformanceTrailingReturns
        exclude = ['etfs_performance']

class ETFsPerformanceAnnualTotalReturnsSerializer(TimeStampModelSerializer):
    class Meta:
        model = ETFsPerformanceAnnualTotalReturns
        exclude = ['etfs_performance']

class ETFsPerformanceSerializer(TimeStampModelSerializer):
    trailing_retruns = ETFsPerformanceTrailingReturnsSerializer()
    annual_total_returns = ETFsPerformanceAnnualTotalReturnsSerializer()

    class Meta:
        model = ETFsPerformance
        exclude = ['etfs_list']

    def create(self, validated_data):
        symbol = self.context.get('symbol')
        etfs_list = ETFsList.objects.get(symbol=symbol)
        etfs_performance = ETFsPerformance.objects.get_or_create(
            etfs_list=etfs_list
        )

        ETFsPerformanceTrailingReturns.objects.get_or_create(
            etfs_performance=etfs_performance,
            defaults=validated_data
            )
        
        ETFsPerformanceAnnualTotalReturns.objects.get_or_create(
            etfs_performance=etfs_performance,
            defaults=validated_data
        )

        return etfs_performance
    
class ETFsRiskSerializer(TimeStampModelSerializer):
    class Meta:
        model = ETFsRisk
        exclude = ['etfs_list']

    def create(self, validated_data):
        symbol = self.context.get('symbol')
        etfs_list = ETFsList.objects.get(symbol=symbol)

        instance, _ = ETFsRisk.objects.get_or_create(
            etfs_list=etfs_list,
            defaults=validated_data
        )

        return instance

class ETFsCompositionMajorMarketSectorsSerializer(TimeStampModelSerializer):
    class Meta:
        model = ETFsCompositionMajorMarketSectors
        exclude = ['etfs_composition']

class ETFsCompositionAssetAllocationSerializer(TimeStampModelSerializer):
    class Meta:
        model = ETFsCompositionAssetAllocation
        exclude = ['etfs_composition']

class ETFsCompositionCountryAllocationSerializer(TimeStampModelSerializer):
    class Meta:
        model = ETFsCompositionCountryAllocation
        exclude = ['etfs_composition']

class ETFsCompositionTopHoldingsSerializer(TimeStampModelSerializer):
    class Meta:
        model = ETFsCompositionTopHoldings
        exclude = ['etfs_composition']

class ETFsCompositionBondBreakdownCreditQualitySerializer(TimeStampModelSerializer):
    class Meta:
        model = ETFsCompositionBondBreakdownCreditQuality
        exclude = ['etfs_bond_breakdown']

class ETFsCompositionBondBreakdownSerializer(TimeStampModelSerializer):
    credit_qualtity = ETFsCompositionBondBreakdownCreditQualitySerializer(many=True)
    
    class Meta:
        model = ETFsCompositionBondBreakdown
        fields = [
            'average_maturity_fund',
            'average_maturity_category',
            'average_duration_fund',
            'average_duration_category',
            'credit_quality'
        ]

    def to_internal_value(self, data):
        flattend = {
            'average_maturity_fund':data.get('average_maturity', {}).get('fund'),
            'average_maturity_category':data.get('average_maturity', {}).get('category'),
            'average_duration_fund':data.get('average_duration', {}).get('fund'),
            'average_duration_category':data.get('average_duration', {}).get('category'),
            'credit_quality':data.get('credit_quality')
        }
        return super().to_internal_value(flattend)

class ETFsCompositionSerializer(TimeStampModelSerializer):
    major_market_sectors = ETFsCompositionMajorMarketSectorsSerializer(many=True)
    asset_allocation = ETFsCompositionAssetAllocationSerializer(many=True)
    country_allocation = ETFsCompositionCountryAllocationSerializer(many=True)
    top_holdings = ETFsCompositionTopHoldingsSerializer(many=True)
    bond_breakdown = ETFsCompositionBondBreakdownSerializer(many=True)
    
    class Meta:
        model = ETFsComposition
        fields = [
            'major_market_sectors',
            'asset_allocation',
            'country_allocation',
            'top_holdings',
            'bond_breakdown'
        ]

    def create(self, validated_data):
        major_market_sectors_data = validated_data.pop('major_market_sectors', [])
        asset_allocation_data = validated_data.pop('asset_allocation', [])
        country_allocation_data = validated_data.pop('country_allocation', [])
        top_holdings_data = validated_data.pop('top_holdings', [])
        bond_breakdown_data = validated_data.pop('bond_breakdown', [])

        symbol = self.context.get('symbol')
        etfs_list = ETFsList.objects.get(symbol=symbol)
        
        etfs_composition = ETFsComposition.objects.get_or_create(
            etfs_list=etfs_list
        )

        for item in major_market_sectors_data:
            ETFsCompositionMajorMarketSectors.objects.get_or_create(
                etfs_composition=etfs_composition,
                defaults=item
                )
        for item in asset_allocation_data:
            ETFsCompositionAssetAllocation.objects.get_or_create(
                etfs_composition=etfs_composition,
                defaults=item
                )
        for item in country_allocation_data: 
            ETFsCompositionCountryAllocation.objects.get_or_create(
                etfs_composition=etfs_composition,
                defaults=item
                )
        for item in top_holdings_data:
            ETFsCompositionTopHoldings.objects.get_or_create(
                etfs_composition=etfs_composition,
                defaults=item
                )
        for item in bond_breakdown_data:
            ETFsCompositionBondBreakdown.objects.get_or_create(
                etfs_composition=etfs_composition,
                defaults=item
                )
    
        return etfs_composition
    
class ETFsAllDataSerializer(TimeStampModelSerializer):
    etf_yield = serializers.DecimalField(source='yield', max_digits=5, decimal_places=4)

    class Meta:
        model = ETFsAllData
        exclude = ['etfs_list']

    def create(self, validated_data):
        symbol = self.context.get('symbol')
        etfs_list = ETFsList.objects.get(symbol=symbol)

        instance, _ = ETFsAllData.objects.get_or_create(
            etfs_list=etfs_list,
            defaults=validated_data
        )

        return instance

# Fundamentals
class DividendsSerializer(TimeStampModelSerializer):
    class Meta:
        model = Dividends
        exclude = ['stocks_list']
    
    def create(self, validated_data):
        meta_data = validated_data.pop('meta')
        dividends_data = validated_data.pop('dividends')

        symbol = meta_data['symbol']
        stocks_list = StocksList.objects.get(symbol=symbol)

        instances=[]
        for item in dividends_data:
            ex_date = item['ex_date']
            instance, _ = Dividends.objects.get_or_create(
                stocks_list=stocks_list,
                ex_date=ex_date,
                defaults=item
                )
            instances.append(instance)

        return instances

class EarningsSerializer(TimeStampModelSerializer):
    class Meta:
        model = Earnings
        exclude = ['stocks_list']

    def create(self, validated_data):
        meta_data = validated_data.pop('meta')
        earnings_data = validated_data.pop('earnings')

        symbol = meta_data['symbol']
        stocks_list = StocksList.objects.get(symbol=symbol)

        instances=[]
        for item in earnings_data:
            date = item['date']
            instance, _ = Earnings.objects.get_or_create(
                stocks_list=stocks_list,
                date=date,
                defaults=item
            )
            instances.append(instance)

        return instance

class IPOCalendarSerializer(TimeStampModelSerializer):
    class Meta:
        model = IPOCalendar
        fields = '__all__'
        

class StatisticsSerializer(TimeStampModelSerializer):
    five_year_average_dividend_yield = serializers.DecimalField(source='5_year_average_dividend_yield', max_digits=5, decimal_places=2)
    
    class Meta:
        model = Statistics
        exclude = ['stocks_list']
    
    def to_representation(self, instance):
        rep = super().to_representation(instance)
        rep['5_year_average_dividend_yield'] = rep.pop('five_year_average_dividend_yield')
        return rep
    
    def create(self, validated_data):
        meta_data = validated_data['meta']
        statistics_data = validated_data['statistics']

        symbol = meta_data['symol']
        stocks_list = StocksList.objects.get(symbol=symbol)

        instance, _ = Statistics.objects.update_or_create(
            stocks_list=stocks_list,
            defaults=statistics_data
        )

class IncomeStatementSerializer(TimeStampModelSerializer):
    class Meta:
        model = IncomeStatement
        exclude = ['stocks_list']
    
    def create(self, validated_data):
        meta_data = validated_data.pop('meta', [])
        income_statement_data = validated_data.pop('income_statement_data', [])

        symbol = meta_data['symbol']
        stocks_list = StocksList.objects.get(symbol=symbol)

        instances=[]
        for item in income_statement_data:
            fiscal_date= item['fiscal_date']
            instance, _ = IncomeStatement.objects.get_or_create(
                stocks_list=stocks_list,
                fiscal_date=fiscal_date,
                defaults=item
            )
            instances.append(instance)

        return instances

class IncomeStatementConsolidatedSerializer(TimeStampModelSerializer):
    class Meta:
        model = IncomeStatementConsolidated
        exclude = ['stocks_list']

    def create(self, validated_data):
        income_statement_data = validated_data.pop('income_statement', [])

        symbol = self.context['symbol']
        stocks_list = StocksList.objects.get(symbol=symbol)

        instances=[]
        for item in income_statement_data:
            fiscal_date=item['fiscal_date']
            instance, _ = IncomeStatementConsolidated.objects.get_or_create(
                stocks_list=stocks_list,
                fiscal_date=fiscal_date,
                defaults=item
            )
            instances.append(instance)
        
        return instances

class BalanceSheetSerializer(TimeStampModelSerializer):
    class Meta:
        model = BalanceSheet
        exclude = ['stocks_list']
    
    def create(self, validated_data):
        meta_data = validated_data.pop('meta', [])
        balance_sheet_data = validated_data.pop('balance_sheet', [])

        stocks_list = StocksList(symbol=meta_data['symbol'])
        period = StocksList(period=meta_data['period'])

        instances=[]
        for item in balance_sheet_data:
            instance, _ = BalanceSheet.objects.get_or_create(
                stocks_list=stocks_list,
                period=period,
                fiscal_date=item['fiscal_date'],
                defaults=item
            )
            instances.append(instance)
        
        return instances


class BalanceSheetConsolidatedSerializer(TimeStampModelSerializer):
    fin_assets_designated_as_fair_value_through_profit_or_loss_tot = serializers.IntegerField(
        source='financial_assets_designated_as_fair_value_through_profit_or_loss_total', 
        min_value=0)
    
    class Meta:
        model = BalanceSheetConsolidated
        exclude = ['stocks_list']

    def create(self, validated_data):
        balance_sheet_data = validated_data.pop('balance_sheet', [])
        
        stocks_list = StocksList.objects.get(symbol=self.context['symbol'])
        period = StocksList.objects.get(period=self.context['period'])

        instances=[]
        for item in balance_sheet_data:
            instance, _ = BalanceSheetConsolidated.objects.get_or_create(
                stocks_list=stocks_list,
                period=period,
                fiscal_date=item['fiscaldate'],
                defaults=item
            )
            instances.append(instance)

        return instances

    def to_representation(self, instance):
        rep = super().to_representation(instance)
        rep['financial_assets_designated_as_fair_value_through_profit_or_loss_total'] = rep.pop('fin_assets_designated_as_fair_value_through_profit_or_loss_tot')
        return rep

class CashFlowSerializer(TimeStampModelSerializer):
    class Meta:
        model = CashFlow
        exclude = ['stocks_list']

    def create(self, validated_data):
        meta_data = validated_data.pop('meta', [])
        cash_flow_data = validated_data.pop('cash_flow', [])

        stocks_list = StocksList.objects.get(symbol=meta_data['symbol'])

        instances=[]
        for item in cash_flow_data:
            instance, _ = CashFlow.objects.get_or_create(
                stocks_list=stocks_list,
                period=meta_data['period'],
                defaults=item
            )
            instances.append(instance)

        return instances

class CashFlowConsolidatedSerializer(TimeStampModelSerializer):
    class Meta:
        model = CashFlowConsolidated
        exclude = ['stocks_list']
    
    def create(self, validated_data):
        cash_flow_data = validated_data.pop('cash_flow', [])
        
        symbol = self.context.get('symbol')
        period = self.context.get('period')

        stocks_list = StocksList.objects.get(symbol=symbol)

        instances=[]
        for item in cash_flow_data:
            instance, _ = CashFlowConsolidated.objects.get_or_create(
                stocks_list=stocks_list,
                period=period,
                fiscal_date=item['fiscal_date'],
                defaults=item
            )
            instances.append(instance)

        return instances



# Analysis
class EarningsEstimateSerializer(TimeStampModelSerializer):
    class Meta:
        model = EarningsEstimate
        exclude = ['stocks_list']

    def create(self, validated_data):
        meta_data = validated_data.pop('meta', [])
        earnings_estimate_data = validated_data.pop('earnings_estimate', [])

        stocks_list = StocksList.objects.get(symbol=meta_data['symbol'])

        instances=[]
        for item in earnings_estimate_data:
            instance, _ = EarningsEstimate.objects.get_or_create(
                stocks_list = stocks_list,
                date=item['date'],
                period=item['period'],
                defaults=item
            )
            instances.append(instance)

        return instances

class RevenueEstimateSerializer(TimeStampModelSerializer):
    class Meta:
        model = RevenueEstimate
        exclude = ['stocks_list']

    def create(self, validated_data):
        meta_data = validated_data.pop('meta', [])
        revenue_estimate_data = validated_data.pop('revenue_estimate', [])

        stocks_list = StocksList.objects.get(symbol=meta_data['symbol'])

        instances=[]
        for item in revenue_estimate_data:
            instance, _ = RevenueEstimate.objects.get_or_create(
                stocks_list=stocks_list,
                date=item['date'],
                period=item['period'],
                defaults=item
            )
            instances.append(instance)
        
        return instances

class EPSTrendSerializer(TimeStampModelSerializer):
    seven_days_ago = serializers.DecimalField(source='7_days_ago', max_digits=5, decimal_places=2)
    thirty_days_ago = serializers.DecimalField(source='30_days_ago', max_digits=5, decimal_places=2)
    sixty_days_ago = serializers.DecimalField(source='60_days_ago', max_digits=5, decimal_places=2)
    ninety_days_ago = serializers.DecimalField(source='90_days_ago', max_digits=5, decimal_places=2)

    class Meta:
        model = EPSTrend
        exclude = ['stocks_list']
    
    def create(self, validated_data):
        meta_data = validated_data.pop('meta', [])
        eps_trend_data = validated_data.pop('eps_trend', [])

        stocks_list = StocksList.objects.get(symbol=meta_data['symbol'])

        instances=[]
        for item in eps_trend_data:
            instance, _ = EPSTrend.objects.get_or_create(
                stocks_list=stocks_list,
                date=item['date'],
                period=item['period'],
                defaults=item
            )
            instances.append(instance)
        return instances
    
    def to_representation(self, instance):
        rep = super().to_representation(instance)
        rep['7_days_ago'] = rep.pop('seven_days_ago')
        rep['30_days_ago'] = rep.pop('thirty_days_ago')
        rep['60_days_ago'] = rep.pop('sixty_days_ago')
        rep['90_days_ago'] = rep.pop('ninety_days_ago')
        return rep

class EPSRevisionsSerializer(TimeStampModelSerializer):
    class Meta:
        model = EPSRevisions
        exclude = ['stocks_list']

    def create(self, validated_data):
        meta_data = validated_data.pop('meta', [])
        eps_revisions_data = validated_data.pop('eps_revisions', [])

        stocks_list = StocksList.objects.get(symbol=meta_data['symbol'])

        instances=[]
        for item in eps_revisions_data:
            instance, _ = EPSRevisions.objects.get_or_create(
                stocks_list=stocks_list,
                date=item['date'],
                period=item['period'],
                defaults=item
            )
            instances.append(instance)

        return instances
    
class GrowthEstimatesSerializer(TimeStampModelSerializer):
    class Meta:
        model = GrowthEstimates
        exclude = ['stocks_list']

    def create(self, validated_data):
        meta_data = validated_data.pop('meta', [])

        stocks_list = StocksList.objects.get(symbol=meta_data['symbol'])

        instance, _ = GrowthEstimates.objects.update_or_create(
            stocks_list=stocks_list,
            defaults = validated_data
        )

        return instance

class RecommendationsSerializer(TimeStampModelSerializer):
    class Meta:
        model = Recommendations
        exclude = ['stocks_list']

    def create(self, validated_data):
        meta_data = validated_data.pop('meta', [])

        stocks_list = StocksList.objects.get(symbol=meta_data['symbol'])

        instance, _ = Recommendations.objects.update_or_create(
            stocks_list=stocks_list,
            defaults=validated_data
        )

        return instance

    def to_internal_value(self, data):
        trends = data.get('trends', {})

        flattend = {
            'current_month_strong_buy':trends.get('current_month', {}).get('strong_buy'),
            'current_month_buy':trends.get('current_month', {}).get('buy'),
            'current_month_hold':trends.get('current_month', {}).get('hold'),
            'current_month_sell':trends.get('current_month', {}).get('sell'),
            'current_month_strong_sell':trends.get('current_month', {}).get('strong_sell'),
            'previous_month_strong_buy':trends.get('previous_month', {}).get('strong_buy'),
            'previous_month_buy':trends.get('previous_month', {}).get('buy'),
            'previous_month_hold':trends.get('previous_month', {}).get('hold'),
            'previous_month_sell':trends.get('previous_month', {}).get('sell'),
            'previous_month_strong_sell':trends.get('previous_month', {}).get('strong_sell'),
            'two_months_ago_strong_buy':trends.get('2_months_ago', {}).get('strong_buy'),
            'two_months_ago_buy':trends.get('2_months_ago', {}).get('buy'),
            'two_months_ago_hold':trends.get('2_months_ago', {}).get('hold'),
            'two_months_ago_sell':trends.get('2_months_ago', {}).get('sell'),
            'two_months_ago_strong_sell':trends.get('2_months_ago', {}).get('strong_sell'),
            'three_months_ago_strong_buy':trends.get('3_months_ago', {}).get('strong_buy'),
            'three_months_ago_buy':trends.get('3_months_ago', {}).get('buy'),
            'three_months_ago_hold':trends.get('3_months_ago', {}).get('hold'),
            'three_months_ago_sell':trends.get('3_months_ago', {}).get('sell'),
            'three_months_ago_strong_sell':trends.get('3_months_ago', {}).get('strong_sell'),

            'rating':data.get('rating')
        }
        return super().to_internal_value(flattend)

class PriceTargetSerializer(TimeStampModelSerializer):
    class Meta:
        model = PriceTarget
        exclude = ['stocks_list']

    def create(self, validated_data):
        meta_data = validated_data.pop('meta', [])

        stocks_list = StocksList.objects.get(symbol=meta_data['symbol'])

        instance, _ = PriceTarget.objects.update_or_create(
            stocks_list=stocks_list,
            defaults=validated_data
        )

        return instance

class AnalystRatingsLightSerializer(TimeStampModelSerializer):
    class Meta:
        model = AnalystRatingsLight
        exclude = ['stocks_list']

    def create(self, validated_data):
        meta_data = validated_data.pop('meta', [])

        stocks_list = StocksList.objects.get(symbol=meta_data['symbol'])

        instance, _ = AnalystRatingsLight.objects.update_or_create(
            stocks_list=stocks_list,
            firm=validated_data['firm'],
            defaults=validated_data
        )

        return instance
    
class AnalystRatingsUSSerializer(TimeStampModelSerializer):
    class Meta:
        model = AnalystRatingsUS
        exclude = ['stocks_list']
    
    def create(self, validated_data):
        meta_data = validated_data.pop('meta', [])

        stocks_list = StocksList.objects.get(symbol=meta_data['symbol'])

        instance, _ = AnalystRatingsUS.objects.update_or_create(
            stocks_list=stocks_list,
            firm=validated_data['firm'],
            defaults=validated_data
        )

        return instance
    
# Regulatory
class EdgarFillingsArchiveFilesSerializer(TimeStampModelSerializer):
    class Meta:
        model = EdgarFillingsArchiveFiles
        exclude = 'edgar_fillings_archive'

class EdgarFillingsArchiveSerializer(TimeStampModelSerializer):
    edgar_fillings_archive_files = EdgarFillingsArchiveFilesSerializer(many=True)
    
    class Meta:
        model = EdgarFillingsArchive
        exclude = ['stocks_list']

    def create(self, validated_data):
        meta_data = validated_data.pop('meta', [])
        edgar_fillings_archive_files_data = validated_data.pop('edgar_fillings_archive_files')

        stocks_list = StocksList.objects.get(symbol=meta_data['symbol'])
        edgar_fillings_archive, _ = EdgarFillingsArchive.objects.get_or_create(
            stocks_list=stocks_list,
            defaults=validated_data
            )
        for item in edgar_fillings_archive_files_data:
            EdgarFillingsArchiveFiles.objects.get_or_create(
                edgar_fillings_archive=edgar_fillings_archive,
                defaults=item)
        return edgar_fillings_archive

class InsiderTransactionsSerializer(TimeStampModelSerializer):
    class Meta:
        model = InsiderTransactions
        exclude = ['stocks_list']

    def create(self, validated_data):
        meta_data = validated_data.pop('meta', [])
        insider_transactions = validated_data.pop('insider_transactions', [])

        stocks_list = StocksList.objects.get(symbol=meta_data['symbol'])

        instances=[]
        for item in insider_transactions:
            instance, _ = InsiderTransactions.objects.get_or_create(
                stocks_list=stocks_list,
                full_name=item['full_name'],
                date_reported=item['date_reported'],
                defaults=item
            )
            instances.append(instance)

        return instances
    
class InstitutionalHoldersSerializer(TimeStampModelSerializer):
    class Meta:
        model = InstitutionalHolders
        exclude = ['stocks_list']

    def create(self, validated_data):
        meta_data = validated_data.pop('meta', [])
        institutional_holders_data = validated_data.pop('institutional_holders', [])

        stocks_list = StocksList.objects.get(symbol=meta_data['symbol'])

        instances=[]
        for item in institutional_holders_data:
            instance, _ = InstitutionalHolders.objects.get_or_create(
                stocks_list=stocks_list,
                entity_name=item['entity_name'],
                date_reported=item['date_reported'],
                defaults=item
            )
            instances.append(instance)

        return instances
    
class FundHoldersSerializer(TimeStampModelSerializer):
    class Meta:
        model = FundHolders
        exclude = ['stocks_list']

    def create(self, validated_data):
        meta_data = validated_data.pop('meta', [])
        fund_holders_data = validated_data.pop('fund_holders', [])

        stocks_list = StocksList.objects.get(symbol=meta_data['symbol'])

        instances=[]
        for item in fund_holders_data:
            instance, _ = FundHolders.objects.get(
                stocks_list=stocks_list,
                entity_name=item['entity_name'],
                date_reported=item['date_reported'],
                defaults=item
            )
            instances.append(instance)
        
        return instances