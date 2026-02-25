import requests
from decouple import config
from typing import Optional

#bulk save chunks
from functools import partial
from multiprocessing import Pool

#sql upsert
from psycopg2.extras import execute_values
from django.db import connection
from django.utils import timezone

from .MAPS import MODEL_SERIALIZER_MAP
from ..serializers import(ErrorListSerializer)

def api_routing(model, options_values, options_optional_values): 
    url_type = model.get('url')
    options= model.get('options')
    options_optional= model.get('options_optional')

    if options != None and options_values != None:
        options_join='&'.join([f'{o}={ov}' for o, ov in zip(options, options_values)])

    if options_optional != None and options_optional_values != None:
        options_optional_join = '&'.join(f'{oo}={oov}' for oo, oov in zip(options_optional, options_optional_values))

    if options != None and options_values != None and options_optional_values == None:
        url = f'{config('API_URL')}{url_type}?{options_join}&apikey={config('API_KEY')}'
    elif options == None and options_optional != None and options_values != None:
        url = f'{config('API_URL')}{url_type}?{options_optional_join}&apikey={config('API_KEY')}'
    elif options != None and options_values != None and options_optional != None and options_optional_values != None: 
        url = f'{config('API_URL')}{url_type}?{options_join}&{options_optional_join}&apikey={config('API_KEY')}'
    else:
        url = f'{config('API_URL')}{url_type}?apikey={config('API_KEY')}' 
    
    print('options: ', options)
    print('options_values: ', options_values)

    print('url: ', url)
    return url

def api_download_data(url):
    r = requests.get(url)
    data_json = r.json()

    return data_json

def return_data_struct(model, data_json):
    depth = model.get('depth', 0)
    depth_name = model.get('depth_name', [])

    if depth == 0:
        many=False
    
    else:
        many=True
        for key in depth_name:
            data_json = data_json[key]

    return data_json, many

from datetime import datetime
def db_save_data(model_name, safe_type=None, options_values: Optional[list]=None, options_optional_values: Optional[list]=None):
    
    model = MODEL_SERIALIZER_MAP.get(model_name)
    serializer_class = model.get('serializer')

    url = api_routing(model, options_values, options_optional_values)
    data_json = api_download_data(url)
    status = data_json.get('status')

    now = datetime.now()
    if status == 'ok':
        # only use for first time insert check. May not upload all data points
        pre_adjusted_data, many = return_data_struct(model, data_json)
        print('length: ',len(pre_adjusted_data))
        print('data_json: ',data_json)
        
        try:
            if safe_type == None:
                # uses serializer create function - very slow 
                serializer = serializer_class(data=pre_adjusted_data, many=many)
                if serializer.is_valid():
                        serializer.save()
                else:
                    print('serializer error')
                    error_code = 'serializer_error'
                    db_save_error(error_code, url, str(serializer.errors))
                    print(serializer.errors)

            elif safe_type == 'data':
                # just creates the data and doesn't check if already exists
                db_bulk_save_data(model, serializer_class, pre_adjusted_data)

            elif safe_type == 'chunks':
                # just creates the data and doesn't check if already exists
                # four times faster than db_bulk_save_data but uses 4 processes
                db_bulk_save_chunks(model, pre_adjusted_data)

            elif safe_type == 'upsert_serial':
                db_bulk_upsert_serializer(serializer_class, pre_adjusted_data)

            elif safe_type == 'upsert_serial_chunks':
                db_bulk_upsert_serializer_chunks(serializer_class, pre_adjusted_data)
            
            elif safe_type == 'upsert_fast':
                db_bulk_upsert_fast(model, pre_adjusted_data)

            elif safe_type == 'upsert_fast_chunks':
                db_bulk_upsert_fast_chunks(model, pre_adjusted_data)
                
            else:
                error_code = 'safe_type_error'
                db_save_error(error_code, url, safe_type)

        except Exception as e: 
            error_code = 'serializer_error'
            db_save_error(error_code, url, str(e))
            print(e)
    else:
        error_code = 'json_status_error'
        db_save_error(error_code, url)

    print('Time SQL Insert: ',datetime.now()-now)


#def db_bulk_save_data(model, serializer_class, data_json):
#    serializer = serializer_class(data=data_json['data'], many=True)
#    if serializer.is_valid():        
#        table = model.get('table')
#        instances = [table(**item) for item in serializer.validated_data]
#        table.objects.bulk_create(instances, ignore_conflicts=True)
#
#
#
#def db_bulk_save_chunks(model, data_json):
#    validated_data = data_json['data']
#    chunks = [validated_data[i:i+1000] for i in range(0, len(validated_data), 1000)]
#    partial_func = partial(bulk_save_chunk, model)
#    with Pool(processes=4) as pool:
#        pool.map(partial_func, chunks)
#
#def bulk_save_chunk(model, chunk):
#    serializer_class = model.get('serializer')
#    serializer = serializer_class(data=chunk, many=True)
#    if serializer.is_valid():
#        table = model.get('table')
#        instances = [table(**item) for item in serializer.validated_data]
#        table.objects.bulk_create(instances)
#


def db_bulk_upsert_serializer(serializer_class, data_json):
    serializer = serializer_class(data=data_json['data'], many=True)
    if serializer.is_valid():
        validated_data = serializer.validated_data
        db_bulk_upsert_stocks_list(validated_data)

def db_bulk_upsert_serializer_chunks(serializer_class, data_json):
    validated_data = data_json['data']
    chunks = [validated_data[i:i+1000] for i in range(0, len(validated_data), 1000)]
    partial_func = partial(bulk_upsert_serializer_chunk, serializer_class)
    with Pool(processes=4) as pool:
        pool.map(partial_func, chunks)

def bulk_upsert_serializer_chunk(serializer_class, chunk):
    serializer = serializer_class(data=chunk, many=True)
    if serializer.is_valid():
        validated_data = serializer.validated_data
        db_bulk_upsert_stocks_list(validated_data)



def db_bulk_upsert_fast(model, pre_adjusted_data):
    db_bulk_upsert_stocks_list(model, pre_adjusted_data)

def db_bulk_upsert_fast_chunks(model, pre_adjusted_data):
    chunks = [pre_adjusted_data[i:i+1000] for i in range(0, len(pre_adjusted_data), 1000)]
    partial_func = partial(db_bulk_upsert_list, model)
    with Pool(processes=4) as pool:
        pool.map(partial_func, chunks)



def db_bulk_upsert_update_stocks_list(validated_data):
    insert_query = """
        INSERT INTO api_stockslist (symbol, name, currency, exchange, mic_code, country, type, figi_code, cfi_code, isin, created_at, updated_at)
        VALUES %s
        ON CONFLICT (symbol, mic_code, exchange) DO UPDATE SET
            name = excluded.name,
            currency = excluded.currency,
            country = excluded.country,
            type = excluded.type,
            figi_code = excluded.figi_code,
            cfi_code = excluded.cfi_code,
            isin = excluded.isin,
            updated_at = NOW()
    """

    now = timezone.now()

    values = [
        (
            item['symbol'], item['name'], item['currency'], item['exchange'],
            item['mic_code'], item['country'], item['type'], item['figi_code'], 
            item['cfi_code'], item['isin'], now, now
        )
        for item in validated_data
    ]

    with connection.cursor() as cur:
        execute_values(cur, insert_query, values)

def db_bulk_upsert_stocks_list(validated_data):
    insert_query = """
        INSERT INTO api_stockslist (symbol, name, currency, exchange, mic_code, country, type, figi_code, cfi_code, isin, created_at, updated_at)
        VALUES %s
        ON CONFLICT (symbol, mic_code, exchange) DO NOTHING
    """

    now = timezone.now()

    values = [
        (
            item['symbol'], item['name'], item['currency'], item['exchange'],
            item['mic_code'], item['country'], item['type'], item['figi_code'], 
            item['cfi_code'], item['isin'], now, now
        )
        for item in validated_data
    ]

    with connection.cursor() as cur:
        execute_values(cur, insert_query, values)

def db_bulk_upsert_list(model, validated_data, update_data=None):
    table = model.get('table_sql')

    conflict_fields = model.get('conflict_fields')
    insert_fields = model.get('insert_fields')
    insert_fields_join = ', '.join(insert_fields)

    foreign_key = model.get('foreign_key')
    foreign_key_table = model.get('foreign_key_table')
    foreign_key_comparison = model.get('foreign_key_table_fields')
    foreign_key_nested = model.get('foreign_key_nested')
    foreign_key_nested_table = model.get('foreign_key_nested_table')
    foreign_key_nested_fields = model.get('foreign_key_nested_fields')
    foreign_key_nested_comparison = model.get('foreign_key_nested_table_fields')
    foreign_key_nested_values = model.get('foreign_key_nested_values')
    
    #Create Conflict Fields
    if isinstance(conflict_fields, str):
        conflict_join = conflict_fields
        conflict_fields_tuple = (conflict_join,)
        values_combined = conflict_fields_tuple + insert_fields 

    else:
        conflict_join = ', '.join(conflict_fields)
        values_combined = conflict_fields + insert_fields

    insert_join = ', '.join([conflict_join, insert_fields_join])


    if foreign_key:
        with connection.cursor as cur:
            cur.execute(f"""SELECT id FROM {foreign_key_table} WHERE {foreign_key_comparison}""")
            row = cur.fetchone()

            foreign_key_id = row[0]

            if foreign_key_nested:
                cur.execute(f"""SELECT id FROM {foreign_key_nested_table} WHERE {foreign_key_nested_comparison}""")
                row = cur.fetchone()

                if row:
                    foreign_key_nested_id = row[0]
                else:
                    cur.execute(f"""
                                INSERT INTO {foreign_key_nested_table} ({foreign_key_nested_fields}, created_at, updated_at)
                                VALUES ({foreign_key_nested_values}, NOW(), NOW())
                                RETURNING id
                                """)
                    foreign_key_nested_id = cur.fetchone()[0]
                


    #Set if update
    if update_data == None:
        update = 'DO NOTHING'
        update_join = ''

    else:
        update = 'DO UPDATE SET'
        update_list = []
        for item in insert_fields:
            update_list.append(f'{item} = excluded.{item}')
        update_list.append('updated_at = NOW()')
        update_join = ', '.join(update_list)

    now = timezone.now()

    values = []
    if foreign_key_id and not foreign_key_nested_id:
        for item in validated_data:
            values_items = [item[field] for field in values_combined]
            values_items.extend([now, now, foreign_key_id])
            values.append(values_items)

    elif foreign_key_id and foreign_key_nested_id:
        for item in validated_data:
            values_items = [item[field] for field in values_combined]
            values_items.extend([now, now, foreign_key_nested_id])
            values.append(values_items)
    
    else:
        for item in validated_data:
            values_items = [item[field] for field in values_combined]
            values_items.extend([now, now])
            values.append(values_items)

    insert_query=(f"""
        INSERT INTO {table} ({insert_join}, created_at, updated_at)
        VALUES %s
        ON CONFLICT ({conflict_join}) {update} {update_join}
    """)

    with connection.cursor() as cur:
        execute_values(cur, insert_query, values)

def db_save_error(error_code, url, serializer_error=None):
    data_error = {
        'error_code':error_code,
        'url':url,
        'serializer_error':serializer_error
    }

    print(error_code)
    print(serializer_error)

    serializer = ErrorListSerializer(data=data_error)
    if serializer.is_valid():
        serializer.save()
        print('error logged')
    else:
        print('failed to save error log:', serializer.errors)



#def db_safe_timeseries_sql():
#    with open('your_data.json') as f:
#        data = json.load(f)
#
#    meta = data['meta']
#    values = data['values']
#
#    conn = psycopg2.connect()
#    conn.autocomit = True
#    cur = conn.cursor()
#
#    cur.execute("""SELECT id FROM stockslist WHERE symbol = %s AND exchange = %s AND mic_code = %s """,
#                (meta['symbol'], meta['exchange'], meta['mic_code']))
#    row = cur.fetchone()
#
#    stock_id = row[0]
#
#    cur.execute("""SELECT id FROM stockstimeseries WHERE stock_id = %s AND interval = %s""",
#                (stock_id, meta['interval']))
#    row = cur.fetchone()
#
#    if row:
#        series_id = row[0]
#    else:
#        cur.execute("""
#                    INSERT INTO stockstimeseries (stock_id, interval, created_at, updated_at)
#                    VALUES (%s, %s, NOW(), NOW())
#                    RETURNING id
#                    """, (stock_id, meta['interval']))
#        series_id = cur.fetchone()[0]
#    
#    for item in values:
#        datetime = parse_datetime(item['datetime'])
#        if is_naive(datetime):
#            datetime = make_aware(datetime)
#
#        cur.execute("""
#                    INSERT INTO stockstimeseriesdata (
#                    stock_interval_id, datetime, open, high, low, close, volume)
#                    VALUES (%s, %s, %s, %s, %s, %s, %s)
#                    ON CONFLICT DO NOTHING
#                    """, (series_id, datetime, float(item['open']), float(item['high']), float(item['low']), float(item['close']), float(item['volume'])
#                          ))
#
#    cur.close()
#    conn.close()