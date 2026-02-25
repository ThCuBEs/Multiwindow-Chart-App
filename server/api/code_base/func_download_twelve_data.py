import requests
from datetime import datetime as dt
from decouple import config
from typing import Optional

from .MAPS import MODEL_SERIALIZER_MAP
from ..serializers import ErrorListSerializer

#bulk save chunks
from functools import partial
from multiprocessing import Pool

#sql query
from psycopg2.extras import execute_values
from django.db import connection
from django.utils import timezone


#insert serializer error save

#Base function
def db_download_twelve_data(model_name, safe_type=None, options_values: Optional[list]=None, options_optional_values: Optional[list]=None, update_data=None, asset_id=None):
    model = MODEL_SERIALIZER_MAP.get(model_name)
    serializer_class = model.get('serializer')

    url = api_routing(model, options_values, options_optional_values)
    print('url: ', url)
    now = dt.now()
    data_json = api_download_data(url)
    download_time = dt.now()-now
    print(f'downloadtime {model_name}: {download_time}')
    status = data_json['status']

    if status == 'ok':
        pre_adjusted_data, many = return_data_struct(model, data_json)
        try:
            if safe_type == None:
                validated_data = []
                asset_type = model.get('asset_type')
                for item in pre_adjusted_data:
                    serializer = serializer_class(data=item, context={'asset_type':f'{asset_type}'}) if asset_type else serializer_class(data=item)
                    if serializer.is_valid:
                        validated_data.append(serializer.validated_data)
                    else:
                        print('serializer error safetype none: ', serializer.errors)
                        error_code = 'serializer_error'
                        db_save_error(error_code, url, str(serializer.error))
                
                serializer.save(validated_data)
                
            elif safe_type == 'upsert_serial':
                db_bulk_upsert_serializer(pre_adjusted_data, model, options_values, serializer_class, update_data, asset_id)
            elif safe_type == 'upsert_serial_chunks':
                db_bulk_upsert_serializer_chunks(pre_adjusted_data, model, options_values, serializer_class, update_data, asset_id)
            elif safe_type == 'upsert_fast': 
                db_bulk_upsert_fast(pre_adjusted_data, model, options_values, update_data, asset_id)
            elif safe_type == 'upsert_fast_chunks':
                print('item count: ', len(pre_adjusted_data))
                db_bulk_upsert_fast_chunks(pre_adjusted_data, model, options_values, update_data, asset_id)
            else: 
                error_code = 'safe_type_error'
                db_save_error(error_code, url, safe_type)
        except Exception as e:
            print('serializer error download twelve: ', e)
            error_code = 'serializer_error'
            db_save_error(error_code, url, str(e))
            retry = False
            return retry
    else:
        error_code = 'json_status_error'
        db_save_error(error_code, url)
        retry = False
        return retry
    
    retry = True
    return retry, download_time
            
def api_routing(model, options_values, options_optional_values): 
    url_type = model['url']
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
    
    return url

def api_download_data(url):
    r = requests.get(url)
    data_json = r.json()

    return data_json

def return_data_struct(model, data_json):
    depth_name = model.get('depth_name')

    if not depth_name:
        many = False
    else:
        for key in depth_name:
            data_json = data_json[key]
        many = True

    return data_json, many

def db_save_error(error_code, url, serializer_error=None):
    data_error = {
        'error_code': error_code,
        'url': url,
        'serializer_error': serializer_error
    }
    serializer = ErrorListSerializer(data=data_error)
    if serializer.is_valid():
        serializer.save()
        print('error logged')
    else:
        print('failed to save error log:', serializer.errors)

#update Methods
def db_bulk_upsert_serializer(data_json, model, options_values, serializer_class, update_data, asset_id):
    validated_data = []
    asset_type = model.get('asset_type')
    for item in data_json:
        serializer = serializer_class(data=item, context={'asset_type':f'{asset_type}'}) if asset_type else serializer_class(data=item)
        if serializer.is_valid():
            validated_data.append(serializer.validated_data)
        else: print(serializer.errors)
    db_bulk_upsert_list(validated_data, model, options_values, update_data, asset_id)

def db_bulk_upsert_serializer_chunks(data_json, model, options_values, serializer_class, update_data, asset_id):
    chunks = [data_json[i:1+10000] for i in range(0, len(data_json), 10000)]
    partial_func = partial(bulk_upsert_serializer_chunk, model=model, options_values=options_values, serializer_class=serializer_class, update_data=update_data, asset_id=asset_id)
    with Pool(processes=4) as pool:
        pool.map(partial_func, chunks)

def bulk_upsert_serializer_chunk(chunk, model, options_values, serializer_class, update_data, asset_id):
    validated_data = []
    asset_type = model.get('asset_type')
    for item in chunk:
        serializer = serializer_class(data=item, context={'asset_type':f'{asset_type}'}) if asset_type else serializer_class(data=item)
        if serializer.is_valid():
            validated_data.append(serializer.validated_data)
        else: print(serializer.errors)
    db_bulk_upsert_list(validated_data, model, options_values, update_data, asset_id)


def db_bulk_upsert_fast(data_json, model, options_values, update_data, asset_id):
    db_bulk_upsert_list(data_json, model, options_values, update_data, asset_id)

def db_bulk_upsert_fast_chunks(data_json, model, options_values, update_data, asset_id):
    chunks = [data_json[i:i+10000] for i in range(0, len(data_json), 10000)]
    partial_func = partial(db_bulk_upsert_list, model=model, options_values=options_values, update_data=update_data, asset_id=asset_id)
    with Pool(processes=4) as pool:
        pool.map(partial_func, chunks)

def db_bulk_upsert_list(validated_data, model, options_values, update_data=None, asset_id=None):
    connection.close()
    structure = model.get('structure')

    if structure == 'asset_list':
        asset_type = model['asset_type']

        sql_table = model['sql_table']
        sql_insert_fields = model['sql_fields']
        sql_insert_join = model['sql_fields_str']
        sql_conflict_fields = sql_insert_fields[:]
        sql_conflict_join = model['sql_conflict_str']
        sql_conflict_where = model['sql_conflict_where']
        sql_update_fields = model.get('sql_update')

        sql_foreign_key = model['sql_foreign_key']
        sql_foreign_key_table = model['sql_foreign_key_table']
        sql_foreign_key_insert_fields = model['sql_foreign_key_fields']
        sql_foreign_key_insert_join = model['sql_foreign_key_fields_str']

        with connection.cursor() as cur:
            now = dt.now()
            seen = set()
            sql_values = []
            for item in validated_data:
                exchange = item.get('exchange')
                if not exchange:
                    exchange = item.get('available_exchanges')
                    if exchange:
                        exchange = ', '.join(exchange)

                key = (item['symbol'], exchange, item.get('mic_code'), asset_type, now, now)
                if key not in seen:
                    seen.add(key)
                    sql_values.append(key)
                else:
                    print(f'double entry: {key}')

            if sql_update_fields:
                update_list = [f'{field} = EXCLUDED.{field}' for field in sql_update_fields]
                update_list.append('updated_at = NOW()')
                update_str = ', '.join(update_list)
            else: 
                update_str = 'updated_at = NOW()'

            insert_query = (f"""
                    INSERT INTO {sql_table} ({sql_insert_join}, created_at, updated_at)
                    VALUES %s
                    ON CONFLICT ({sql_conflict_join}) WHERE ({sql_conflict_where})
                    DO UPDATE SET {update_str}
            """)

            execute_values(cur, insert_query, sql_values)

            symbol_list = [item['symbol'] for item in validated_data]
            cur.execute(f"""
                    SELECT * 
                    FROM {sql_table}
                    WHERE asset_type = %s
                    AND symbol = ANY(%s)
                """,
                [asset_type, symbol_list]    
            )

            asset_map = {(row[3], row[4], row[6], row[5]): row[0] for row in cur.fetchall()}

            sql_foreign_key_values = []
            for item in validated_data:
                exchange = item.get('exchange')
                if not exchange:
                    exchange = item.get('available_exchanges')
                    if exchange:
                        exchange = ', '.join(exchange)

                key =(item['symbol'], exchange, item.get('mic_code'), asset_type)
                asset_id = asset_map[key]

                row_values = [asset_id]
                for field in sql_foreign_key_insert_fields:
                    row_values.append(item.get(field))
                sql_foreign_key_values.append(tuple(row_values))
                
                update_list = [f'{field} = EXCLUDED.{field}' for field in sql_foreign_key_insert_fields]
                update_join = ', '.join(update_list)

            insert_query = (f"""
                    INSERT INTO {sql_foreign_key_table} ({sql_foreign_key}, {sql_foreign_key_insert_join})
                    VALUES %s
                    ON CONFLICT ({sql_foreign_key}) DO UPDATE SET {update_join}
            """)

            execute_values(cur, insert_query, sql_foreign_key_values)
    
    elif asset_id:
        print('asset_id true: ', asset_id)
        interval = options_values[2]
        print('interval: ', interval)
        sql_table = model['sql_table']
        sql_insert_fields = model['sql_insert_fields']
        sql_update_fields = model['sql_update_fields']
        sql_insert_join = model['sql_insert_fields_str']
        
        if update_data == None:
            update = 'DO NOTHING'
            update_join = ''
            conflict_join = ''
        else:
            update = 'DO UPDATE SET'
            update_list = []
            for item in sql_update_fields:
                update_list.append(f'{item} = excluded.{item}')

            update_list.append('updated_at=NOW()')
            update_join = ', '.join(update_list)
            conflict_join = model['sql_conflict_fields_str']
        
        values = []
        now = timezone.now()
        extra_fields = [interval, asset_id, now, now]
        for item in validated_data:
            if not 'volume' in item:
                item['volume'] = None
            values_items = [item[field] for field in sql_insert_fields]
            values_items.extend(extra_fields)
            values.append(values_items)

        insert_query = (f"""
                    INSERT INTO {sql_table} ({sql_insert_join}, created_at, updated_at)
                    VALUES %s
                    ON CONFLICT {conflict_join} {update} {update_join}    
            """)
            
        with connection.cursor() as cur:
            execute_values(cur, insert_query, values)

    else:
        sql_table = model['sql_table']
        if structure == 1:
            sql_fields = model['sql_fields']
            sql_foreign_key = model['sql_foreign_key']

            sql_insert_fields = model['sql_foreign_key_fields']
            sql_insert_join = model['sql_foreign_key_fields_str']
            sql_conflict_fields = model['sql_foreign_key_conflict']
            sql_update_fields = model['sql_foreign_key_update']

            options = model['options']
        if structure == 2:
            pass
            #write for nested tables
            #sql_foreign_key_nested = model['sql_foreign_key_nested']
            #sql_foreign_key_nested_table = model['sql_foreign_key_nested_table']

    
        print(f'sql_foreign_key: {sql_foreign_key}')
        option_map = dict(zip(options, options_values))
        table_comparison_values = [option_map[field] for field in sql_fields]

        table_comparison_string = ' and '.join(
            f"{opt}='{val}'" if isinstance(val, str) else f"{opt}={val}"
            for opt, val in zip(sql_fields, table_comparison_values)
        )

        print(f'table comparison string: {table_comparison_string}')

        with connection.cursor() as cur:
            cur.execute(f"""SELECT id FROM {sql_table} WHERE {table_comparison_string}""")
            row = cur.fetchone()
            foreign_key_id = row[0]
            print(f'foreign_key_id: {foreign_key_id}')
        
    #    if sql_foreign_key_nested:
    #        print('foreign_key_nested if start')
    #        foreign_key_comparison_values = [option_map[field] for field in sql_foreign_key_comparison]
    #        print(f'foreign_key_comparison_values: {foreign_key_comparison_values}')
    #        foreign_key_comparison_values.append(foreign_key_id)
    #        print(f'foreign_key_comparison_values 2: {foreign_key_comparison_values}')
#
    #        foreign_key_comparison_string = ' and '.join(
    #            f"{opt}='{val}'" if isinstance(val, str) else f"{opt}={val}"
    #            for opt, val in zip(sql_foreign_key_comparison, foreign_key_comparison_values)
    #        )
    #        print(f'foreign_key_comparison_string: {foreign_key_comparison_string}')
#
    #        foreign_key_values = ', '.join(
    #            f"'{val}'" if isinstance(val, str) else f"{val}"
    #            for val in foreign_key_comparison_values
    #        )
#
    #        print(f'foreign_key_comparison_values 3: {foreign_key_comparison_values}')
#
    #        
#
    #        with connection.cursor() as cur:
    #            print('foreign_key_nested_id start')
    #            cur.execute(f"""SELECT id FROM {sql_foreign_key_table} WHERE {foreign_key_comparison_string}""")
    #            row = cur.fetchone()
    #            if row:
    #                foreign_key_nested_id = row[0]
    #                print(f'foreign_key_nested_id: {foreign_key_nested_id}')
    #            else:
    #                print('generate sql_foreign_key table entry')
    #                query = (f"""
    #                            INSERT INTO {sql_foreign_key_table} ({sql_foreign_key_fields}, created_at, updated_at)
    #                            VALUES ({foreign_key_values}, NOW(), NOW())
    #                            RETURNING id
    #                        """)
    #                print(f'foreign key table query: {query}')
    #                cur.execute(query)
    #                cur.execute(f"""SELECT id FROM {sql_foreign_key_table} WHERE {foreign_key_comparison_string}""")
    #                foreign_key_nested_id = cur.fetchone()[0]
    #                print(f'foreign_key_nested_id')
    #
        print('1')
        if update_data == None:
            update = 'DO NOTHING'
            update_join = ''
        else:
            update = 'DO UPDATE SET'
            update_list = []
            for item in sql_update_fields:
                update_list.append(f'{item} = excluded.{item}')

            update_list.append('updated_at=NOW()')
            update_join = ', '.join(update_list)

        now = timezone.now()
        print('2')
        values = []

        conflict_join = ', '.join(sql_conflict_fields)

        print('3')
        if foreign_key_id: #and not foreign_key_nested_id:
            table = sql_foreign_key_table
            extra_fields = [foreign_key_id, now, now]
        #else: 
        #    table = sql_foreign_key_nested_table
        #    extra_fields = [foreign_key_nested_id, now, now]

        print('4')
        for item in validated_data:
            values_items = [item[field] for field in sql_insert_fields]
            values_items.extend(extra_fields)
            values.append(values_items)

        insert_query = (f""" 
                        INSERT INTO {table} ({sql_insert_join}, created_at, updated_at)
                        VALUES %sql_conflict_fields
                        ON CONFLICT ({conflict_join}) {update} {update_join}
                        """)

        print(f'insert_query: {insert_query}')
        with connection.cursor() as cur:
            execute_values(cur, insert_query, values)