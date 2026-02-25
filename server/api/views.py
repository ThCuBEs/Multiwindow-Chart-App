from asgiref.sync import sync_to_async
from channels.layers import get_channel_layer
from datetime import datetime as dt, timezone
from django.db import connection
from django.db.models import Q, Max
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response


from .models import (
    AssetList, StocksList, ForexPairsList, CommoditiesList, 
    CryptocurrenciesList, FundsList, MutualfundsList, BondsList, 
    ETFsList, ETFsListShort,  
    
    Recommendations
    )
from .serializers import AssetSerializer ,RecommendationsSerializer
from .tasks import celery_chartDataView_task


SEARCH_CONFIG = {
    'stock': {
        'model_table': 'api_stockslist',
        'asset_fields': ['exchange'],
        'model_fields': ['type', 'name', 'isin']
    },
    'forex': {
        'model_table': 'api_forexpairslist',
        'model_fields': ['currency_group'],
    },
    'commodities': {
        'model_table': 'api_commoditieslist',
        'model_fields': ['name'],
    },
    'crypto': {
        'model_table': 'api_cryptocurrencieslist',
        'model_fields': ['currency_base'],
    },
    'funds': {
        'model_table': 'api_fundslist',
        'asset_fields': ['exchange'],
        'model_fields': ['type', 'name'],
    },
    'mutualfunds': {
        'model_table': 'api_mutualfundslist',
        'asset_fields': ['exchange'],
        'model_fields': ['name'],
    },
    'bonds': {
        'model_table': 'api_bondslist',
        'asset_fields': ['exchange'],
        'model_fields': ['type', 'name']
    },
    'etfs': {
        'model_table': 'api_etfslist',
        'asset_fields': ['exchange'],
        'model_fields': ['name', 'isin']
    },
    'etfsshort': {
        'model_table': 'api_etfslistshort',
        'model_fields': ['name']
    }
}

@api_view(['GET'])
async def async_short_symbol_search_View(request):
    query = request.GET.get('q', '').strip()
    selector = request.Get.get('s', '').strip()

    if not query and not selector:
        return Response([])
    
    qs = AssetList.objects.select_related(
        'api_stockslist', 'api_forexpairslist', 'api_commoditieslist',
        'api_cryptocurrenciesList', 'api_fundslist', 'api_mutualfundslist',
        'api_bondslist', 'api_etfslist', 'api_etfslistshort'
    )

    if selector == 'all':
        qs = qs.filter(symbol__iexact=query)
    else:
        qs = qs.filter(
            asset_type=selector,
            symbol__iexact=query
        )

    asset_results = await sync_to_async(list)(qs[:10])

@api_view(['GET'])
async def async_symbol_search_View(request):
    now = dt.now()
    query = request.Get.get('q', '').strip()
    selector = request.Get.get('s', '').strip()

    if not query and not selector:
        return Response([])
    
    asset_results = await sync_to_async(get_asset_results)(query, selector)

    if not asset_results:
        return Response([])
    
    results = []

    for asset in asset_results:
        config = SEARCH_CONFIG(asset.asset_type)

        base_data = {
            'asset_id': asset.id,
            'asset_type': asset.asset_type,
            'symbol': asset.symbol
        }

        for f in config.get('asset_fields', []):
            base_data[f] = getattr(asset, f, None)

        model_results = getattr(asset, config.get('model_table'), None)

        for f in config['model_fields']:
            base_data[f] = getattr(model_results, f, None)

        results.append(base_data)

        print('retrieval time: ', dt.now() - now)
        return Response(results)

def get_asset_results(query, selector):
    if selector == 'all':
        return list(
            AssetList.objects
            .filter(symbol__iexact=query)
            .select_related(
                'api_stockslist', 'api_forexpairslist', 'api_commoditieslist',
                'api_cryptocurrencieslist', 'api_fundslist', 'api_mutualfundslist',
                'api_bondslist', 'api_etfslist', 'api_etfslistshort'
            )[:10]
        )
    else:
        return list(
            AssetList.objects
            .filter(
                asset_type=selector,
                symbol__istartswith=query
                )
            .select_related(
                'api_stockslist', 'api_forexpairslist', 'api_commoditieslist',
                'api_cryptocurrencieslist', 'api_fundslist', 'api_mutualfundslist',
                'api_bondslist', 'api_etfslist', 'api_etfslistshort'
            )[:10]
        )

@api_view(['GET'])
#create postgres materialized view for storing the data in the cache as a unioned list for faster access
def symbol_search_View(request):
    now = dt.now()
    query = request.GET.get('q', '').strip()
    selector = request.GET.get('s', '').strip()

    if not query and not selector:
        return Response([])

    if selector =='all':
        asset_results = ( 
            AssetList.objects
            .filter(symbol__iexact=query)
            .select_related(
                'api_stockslist', 'api_forexpairslist', 'api_commoditieslist',
                'api_cryptocurrencieslist', 'api_fundslist', 'api_mutualfundslist',
                'api_bondslist', 'api_etfslist', 'api_etfslistshort'
            )[:10]
        )

    else:
        asset_results = (
            AssetList.objects
            .filter(
                asset_type = selector,
                symbol__istartswith=query
            )
            .select_related(
                'api_stockslist', 'api_forexpairslist', 'api_commoditieslist',
                'api_cryptocurrencieslist', 'api_fundslist', 'api_mutualfundslist',
                'api_bondslist', 'api_etfslist', 'api_etfslistshort'
            )[:10]
        )
    
    if not asset_results:
        return Response([])

    results = []

    for asset in asset_results:
        config = SEARCH_CONFIG[asset.asset_type]

        base_data = {
            'asset_id': asset.id,
            'asset_type': asset.asset_type,
            'symbol': asset.symbol, 
        }

        asset_fields = config.get('asset_fields', [])
        for f in asset_fields:
            base_data[f] = getattr(asset, f, None)

        model_results = getattr(asset, config.get('model_table'), None)
        for f in config['model_fields']:
            base_data[f]= getattr(model_results, f, None)

        results.append(base_data)

    print('retrival time: ', dt.now()-now)
    return Response(results)


@api_view(['GET'])
#send the data to the frontend for chartgeneration
def chartDataView(request):
    print(f'Chart Data View triggered: time-{dt.now()}')
    print(f'request: {request}')
    params = request.query_params.dict()
    task = celery_chartDataView_task.delay(params)
    
    starting_id = request.GET.get('task_id')
    window_number = request.GET.get('window_number')
    
    message = {
        'action': 'task_fetch_response',
        'task_id': task.id,
    }
    
    print(f'task_id: {task.id}')
    print(f'message: {message}')

    return Response({'message': message}, status=status.HTTP_202_ACCEPTED)


def recomendationsView(APIView):
    def post(self, request, *args, **kwargs):
        symbol = request.data.get('symbol', None)

        if not symbol:
            return Response({"error":"Symbol is required"})
        
        try:
            stocklist_id = StocksList.objects.filter(symbol=symbol)
            

            if not stocklist_id.exists():
                return Response({"error":"No data found for the given symbol"}, status=status.HTTP_404_NOT_FOUND)
            
            recommendations = Recommendations.objects.filter(stocklist_id=stocklist_id)
            serializer = RecommendationsSerializer(recommendations, many=True)

            return Response(serializer.data, status=status.HTTP_200_OK)
        
        except Exception as e:
            return Response({"error":str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

from datetime import datetime
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import IPOCalendar
from .serializers import IPOCalendarSerializer
from .code_base.func_view_get_request import handle_get_request

@api_view(['GET'])
def get_ipo_calendar(request):
   name = request.data.get('name')
   queryset = IPOCalendar.objects.filter(name=name)
   serializer = IPOCalendarSerializer(queryset, many=True)

   return Response(serializer.data)
    
@api_view(['POST'])
def upload_ipo_calendar(request):
    data = request.data
    
    for date_str, entries in data.items():
        date = datetime.strptime(date_str, '%Y-%m-%d').date()

        for entry in entries:
            entry['date'] = date 
            serializer = IPOCalendarSerializer(data=entry)
            if serializer.is_valid():
                IPOCalendar.objects.get_or_create(
                    symbol=entry['symbol'],
                    exchange=entry['exchange'],
                    mic_code=entry['mic_code'],
                    date=date,
                    defaults=serializer.validated_data
                )
    
    return Response({
        'status': 'success'
    })

from .code_base.func_api_update_data import (
    api_routing,
    api_download_data,
    db_save_data,
)

#Lists
#Downloads Data and Stores it in the DB
@api_view(['GET'])
def get_stocks_list(request):
    print('Got request')
    start = datetime.now()
    model_name = 'ForexPairsTimeSeries'
    safe_type = None
    db_save_data(model_name, safe_type, ['AED/BHD', 'Exotic-Cross', '1h'])
    print('Time full: ',datetime.now()-start)
    data = {"status":"success", "message":"view correctly called"}
    return Response(data)


# !!! May not work because change from stockslist serializer to asset serializer
#Fetches Data from the DB and sends it to react
@api_view(['GET'])
def get_data_list(request):
    print('got request')
    start = datetime.now()
    items = StocksList.objects.all()
    print(items)
    serializer = AssetSerializer(items, many=True)
    #print(serializer)
    data = {"status":"success", "message":"view correctly called", "data":serializer.data}
    print('Time full:', datetime.now()-start)
    return Response(data)

    

#Mutual Funds
@api_view(['GET'])
def get_mfs_performance(request):
    list_name = 'MFsList'
    model_name = 'MFsPerformance'
    symbol = request.GET.get('symbol', None)
    
    response = handle_get_request(list_name, model_name, symbol)
    return response

@api_view(['GET'])
def get_mfs_risk(request):
    list_name = 'MFsList'
    model_name = 'MFsRisk'
    symbol = request.GET.get('symbol', None)

    response = handle_get_request(list_name, model_name, symbol)
    return response


@api_view(['GET'])
def get_mfs_ratings(request):
    list_name = 'MFsList'
    model_name = 'MFsRatings'    
    symbol = request.GET.get('symbol', None)
     
    response = handle_get_request(list_name, model_name, symbol)
    return response

@api_view(['GET'])
def get_mfs_composition(request):
    list_name = 'MFsList'
    model_name = 'MFsComposition'
    symbol = request.GET.get('symbol', None)

    response = handle_get_request(list_name, model_name, symbol)
    return response

@api_view(['GET'])
def get_mfs_purchase_info(request):
    list_name = 'MFsList'
    model_name = 'MFsPurchaseInfo'
    symbol = request.GET.get('symbol', None)
    
    response = handle_get_request(list_name, model_name, symbol)
    return response

@api_view(['GET'])
def get_mfs_sustainability(request):
    list_name = 'MFsList'
    model_name = 'MFsSustainability'
    symbol = request.GET.get('symbol', None)
    
    response = handle_get_request(list_name, model_name, symbol)
    return response

@api_view(['GET'])
def get_mfs_all_data(request):
    list_name = 'MFsList'
    model_name = 'MFsAllData'
    symbol = request.GET.get('symbol', None)

    response = handle_get_request(list_name, model_name, symbol)
    return response

#Etfs
@api_view(['GET'])
def get_etfs_performance(request):
    list_name = 'ETFsList'
    model_name = 'ETFsPerformance'
    symbol = request.GET.get('symbol', None)
    
    response = handle_get_request(list_name, model_name, symbol)
    return response

@api_view(['GET'])
def get_etfs_risk(request):
    list_name = 'ETFsList'
    model_name = 'ETFsRisk'
    symbol = request.GET.get('symbol', None)
    
    response = handle_get_request(list_name, model_name, symbol)
    return response

@api_view(['GET'])
def get_etfs_composition(request):
    list_name = 'ETFsList'
    model_name = 'ETFsComposition'
    symbol = request.GET.get('symbol', None)

    response = handle_get_request(list_name, model_name, symbol)
    return response

@api_view(['GET'])
def get_etfs_all_data(request):
    list_name = 'ETFsList'
    model_name = 'ETFsAllData'
    symbol = request.GET.get('symbol', None) 

    response = handle_get_request(list_name, model_name, symbol)
    return response

#Fundamentals
@api_view(['GET'])
def get_dividends(request):
    list_name = 'StocksList'
    model_name = 'Dividends'
    symbol = request.GET.get('symbol', None)
    exchange = request.GET.get('exchange', None)
    mic_code = request.GET.get('mic_code', None)
    
    response = handle_get_request(list_name, model_name, symbol, exchange, mic_code)
    return response

@api_view(['GET'])
def get_earnings(request):
    list_name = 'StocksList'
    model_name = 'Earnings'
    symbol = request.GET.get('symbol', None)
    exchange = request.GET.get('exchange', None)
    mic_code = request.GET.get('mic_code', None)
    
    response = handle_get_request(list_name, model_name, symbol, exchange, mic_code)
    return response

@api_view(['GET'])
def get_ipo_calendar(request):
    pass
    ######################## other check for update function
    #api_to_db('IPOCalendar')


@api_view(['GET'])
def get_statistics(request):
    list_name = 'StocksList'
    model_name = 'Statistics'
    symbol = request.GET.get('symbol', None)
    exchange = request.GET.get('exchange', None)
    mic_code = request.GET.get('mic_code', None)
    
    response = handle_get_request(list_name, model_name, symbol, exchange, mic_code)
    return response

@api_view(['GET'])
def get_income_statement(request):
    list_name = 'StocksList'
    model_name = 'IncomeStatement'
    symbol = request.GET.get('symbol', None)
    exchange = request.GET.get('exchange', None)
    mic_code = request.GET.get('mic_code', None)
    
    response = handle_get_request(list_name, model_name, symbol, exchange, mic_code)
    return response

@api_view(['GET'])
def get_income_statement_consolidated(request):
    list_name = 'StocksList'
    model_name = 'IncomeStatementConsolidated'
    symbol = request.GET.get('symbol', None)
    exchange = request.GET.get('exchange', None)
    mic_code = request.GET.get('mic_code', None)
    
    response = handle_get_request(list_name, model_name, symbol, exchange, mic_code)
    return response

@api_view(['GET'])
def get_balance_sheet(request):
    list_name = 'StocksList'
    model_name = 'BalanceSheet'
    symbol = request.GET.get('symbol', None)
    exchange = request.GET.get('exchange', None)
    mic_code = request.GET.get('mic_code', None)
    
    response = handle_get_request(list_name, model_name, symbol, exchange, mic_code)
    return response

@api_view(['GET'])
def get_balance_sheet_consolidated(request):
    list_name = 'StocksList'
    model_name = 'BalanceSheetConsolidated'
    symbol = request.GET.get('symbol', None)
    exchange = request.GET.get('exchange', None)
    mic_code = request.GET.get('mic_code', None)
    
    response = handle_get_request(list_name, model_name, symbol, exchange, mic_code)
    return response

def get_cash_flow(request):
    list_name = 'StocksList'
    model_name = 'CashFlow'
    symbol = request.GET.get('symbol', None)

    response = handle_get_request(list_name, model_name, symbol)
    return response

@api_view(['GET'])
def get_cash_flow_consolidated(request):
    list_name = 'StocksList'
    model_name = 'CashFlowConsolidated'
    symbol = request.GET.get('symbol', None)

    response = handle_get_request(list_name, model_name, symbol)
    return response

@api_view(['GET'])
def get_earnings_estimate(request):
    list_name = 'StocksList'
    model_name = 'EarningsEstimate'
    symbol = request.GET.get('symbol', None)
    exchange = request.GET.get('exchange', None)

    response = handle_get_request(list_name, model_name, symbol, exchange)
    return response

@api_view(['GET'])
def get_revenue_estimate(request):
    list_name = 'StocksList'
    model_name = 'RevenueEstimate'
    symbol = request.GET.get('symbol', None)
    exchange = request.GET.get('exchange', None)

    response = handle_get_request(list_name, model_name, symbol, exchange)
    return response

@api_view(['GET'])
def get_eps_trend(request):
    list_name = 'StocksList'
    model_name = 'EPSTrend'
    symbol = request.GET.get('symbol', None)
    exchange = request.GET.get('exchange', None)

    response = handle_get_request(list_name, model_name, symbol, exchange)
    return response

@api_view(['GET'])
def get_eps_revisions(request):
    list_name = 'StocksList'
    model_name = 'EPSrevisions'
    symbol = request.GET.get('symbol', None)
    exchange = request.GET.get('exchange', None)

    response = handle_get_request(list_name, model_name, symbol, exchange)
    return response

@api_view(['GET'])
def get_growth_estimates(request):
    list_name = 'StocksList'
    model_name = 'GrowthEstimates'
    symbol = request.GET.get('symbol', None)
    exchange = request.GET.get('exchange', None)

    response = handle_get_request(list_name, model_name, symbol, exchange)
    return response

@api_view(['GET'])
def get_recommendations(request):
    list_name = 'StocksList'
    model_name = 'Recommendations'
    symbol = request.GET.get('symbol', None)
    exchange = request.GET.get('exchange', None)

    response = handle_get_request(list_name, model_name, symbol, exchange)
    return response

@api_view(['GET'])
def get_price_target(request):
    list_name = 'StocksList'
    model_name = 'PriceTarget'
    symbol = request.GET.get('symbol', None)
    exchange = request.GET.get('exchange', None)

    response = handle_get_request(list_name, model_name, symbol, exchange)
    return response

@api_view(['GET'])
def get_analyst_ratings_light(request):
    list_name = 'StocksList'
    model_name = 'AnalystRatingsLight'
    symbol = request.GET.get('symbol', None)
    exchange = request.GET.get('exchange', None)

    response = handle_get_request(list_name, model_name, symbol, exchange)
    return response

@api_view(['GET'])
def get_analyst_ratings_us(request):
    list_name = 'StocksList'
    model_name = 'AnalystRatingsUS'
    symbol = request.GET.get('symbol', None)
    exchange = request.GET.get('exchange', None)

    response = handle_get_request(list_name, model_name, symbol, exchange)
    return response

#Regulatory
@api_view(['GET'])
def get_edgar_fillings_archive(request):
    list_name = 'StocksList'
    model_name = 'EdgarFillingsArchive'
    symbol = request.GET.get('symbol', None)
    exchange = request.GET.get('exchange', None)
    mic_code = request.GET.get('mic_code', None)
    
    response = handle_get_request(list_name, model_name, symbol, exchange, mic_code)
    return response

@api_view(['GET'])
def get_insider_transactions(request):
    list_name = 'StocksList'
    model_name = 'InsiderTransactions'
    symbol = request.GET.get('symbol', None)
    exchange = request.GET.get('exchange', None)
    mic_code = request.GET.get('mic_code', None)
    
    response = handle_get_request(list_name, model_name, symbol, exchange, mic_code)
    return response

@api_view(['GET'])
def get_institutional_holders(request):
    list_name = 'StocksList'
    model_name = 'InstitutionalHolders'
    symbol = request.GET.get('symbol', None)
    exchange = request.GET.get('exchange', None)
    mic_code = request.GET.get('mic_code', None)
    
    response = handle_get_request(list_name, model_name, symbol, exchange, mic_code)
    return response

@api_view(['GET'])
def get_fund_holders(request):
    list_name = 'StocksList'
    model_name = 'FundHolders'
    symbol = request.GET.get('symbol', None)
    exchange = request.GET.get('exchange', None)
    mic_code = request.GET.get('mic_code', None)
    
    response = handle_get_request(list_name, model_name, symbol, exchange, mic_code)    
    return response
