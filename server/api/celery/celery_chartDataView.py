import asyncio
import requests

from datetime import datetime as dt
from decouple import config
from django.db.models import Max

from ..celery.celery_send_result import celery_send_result
from ..code_base.func_download_twelve_data import db_download_twelve_data
from ..code_base.MAPS import START_INTERVAL_MAP
from ..models import TimeSeries

from core.utils.redis_client import redis_client

async def celery_chartDataView(params, task_id):
    asset_id = params['asset_id']
    symbol = params['symbol']
    exchange = params['exchange']
    chart_type = params['chart_type']
    chart_interval = params['chart_interval']
    
    required_params = ['asset_id', 'asset_type', 'symbol', 'chart_type', 'chart_interval']
    missing = [p for p in required_params if not params.get(p)]
    if missing:
        print('HTTP_400_BAD_REQUEST')
        print(f'ERROR: Parameters are required! Missing: {missing}')
        return

    try:
        live_data = await redis_check_for_data(symbol, exchange)
        chart_data, status = await filter_db(asset_id, chart_interval)

        if live_data:
            chart_data.extend(live_data)
            
        else:
            if status == 'ok':
                latest_dt = await asyncio.to_thread(
                    lambda: TimeSeries.objects.filter(asset_id=asset_id, interval=chart_interval)
                    .aggregate(Max('datetime'))['datetime__max']
                )
                print(f'lastest_dt: {latest_dt}')
                start_date = latest_dt.strftime('%Y-%m-%d %H:%M:%S')


            elif status == 'no timeseries':
                start_date = await calculate_start_date(symbol, exchange, chart_interval)
                options_values = [symbol, exchange, chart_interval]
                print('asset_id before downloading new data: ', asset_id)
                await asyncio.to_thread(
                    db_download_twelve_data,
                    'TimeSeries', 'upsert_fast', options_values, [start_date], None, asset_id
                )

                chart_data, _ = await filter_db(asset_id, chart_interval)

        data = await asyncio.to_thread(
            gather_chart_data, chart_data, chart_type
        )

        await celery_send_result(params, task_id, 'task_append_timeseries', data)
    
    except Exception as e:
        print(f'ERROR: celery_chartDataView failed with: {e}')

# redis
async def redis_check_for_data(symbol, exchange):
    key = 'subscriptions'
    groupname = f'{symbol}-{exchange}' if exchange else f'{symbol}'
    current = await redis_client.hget(key, groupname)
    count = int(current) if current else 0
    
    if count <= 1:
        return False 
    
    key = 'live_data'
    
    return await redis_client.hget(key, groupname)

# database
async def filter_db(asset_id, chart_interval):
    def db_query():
        try:
            timeseries_data = list(
                TimeSeries.objects.filter(asset_id=asset_id, interval=chart_interval)
                .order_by('datetime')
                .values('datetime', 'open', 'high', 'low', 'close', 'volume')
            )
            status = 'ok' if timeseries_data else 'no timeseries'
            print(f'status: {status}')
            return timeseries_data, status

        except Exception as e:
            print('filter_db failed with: ', e)
            return [], 'failed'
        
    return await asyncio.to_thread(db_query)

async def calculate_start_date(symbol, exchange, chart_interval):
    if chart_interval == 'all':
        if exchange:
            url = f'{config('API_URL')}earliest_timestamp?&symbol={symbol}&exchange={exchange}&interval={chart_interval}&apikey={config('API_KEY')}'
        else:
            url = f'{config('API_URL')}earliest_timestamp?symbol={symbol}&interval={chart_interval}&apikey={config('API_KEY')}'

        raw_data = await asyncio.to_thread(lambda: requests.get(url))
        data_json = raw_data.json()
        start_date_string = data_json.get('datetime')
        try:
            start_date = dt.fromisoformat(start_date_string).strftime('%Y-%m-%d')
        
        except start_date_string == None:
            print('ERROR: start date = None') 
                
    else: 
        start_interval_delta = START_INTERVAL_MAP[chart_interval]
        start_date = (dt.now() - start_interval_delta).strftime('%Y-%m-%d')

    return start_date

# Data parsing
def gather_chart_data(chart_data, chart_type):
    data_parsed = []

    for entry in chart_data:
            data_parsed.append(
                {
                    'datetime': entry['datetime'].isoformat(),
                    'open': str(entry['open']),
                    'high': str(entry['high']),
                    'low': str(entry['low']),
                    'close': str(entry.get('close')),
                    'volume': str(entry.get('volume')),
                    'measure': None
                }
            )

    return data_parsed