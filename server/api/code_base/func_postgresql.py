import psycopg2
from psycopg2.errors import DatabaseError
from psycopg2.extras import execute_values
import json
from decouple import config

def connect():
    
    conn = psycopg2.connect(f'dbname={config('DB_NAME')} user={config('DB_USER')} password={config('DB_PASSWORD')} host={config('DB_HOST')}')
    cur= conn.cursor()

    return conn, cur

def disconnect(conn, cur):

    cur.close()
    conn.close()

def primary_key_str(table):

    if table == 'api_stocklist':
        keys = ['symbol', 'exchange', 'mic_code']
    elif table == 'api_chartdata':
        keys = ['symbol', 'exchange', 'mic_code', 'datetime']
    else:
        primary_key_str = 'id'
        return primary_key_str
    
    primary_key_str = f'id_{'_'.join(keys)}'
    
    return primary_key_str

def primary_key_value(row, table):
    
    if table == 'api_stocklist':
        keys = ['symbol', 'exchange', 'mic_code']
    elif table == 'api_chartdata':
        keys = ['symbol', 'exchange', 'mic_code', 'datetime']

    primary_key_list = f'id_{'_'.join(str(row.get(key)) for key in keys)}'

    return primary_key_list

def loadjson(dataname, table, array_name):
    with open(dataname +'.json', encoding='utf-8') as f:
        data = json.load(f)
    
    conn, cur = connect()

    key_data = data[array_name][0].keys()
    
    if array_name == 'data':
        key_data = data[array_name][0].keys()
        keys = [f'{primary_key_str(table)}']+list(key_data)+['created_at', 'updated_at']
        keys_str = ','.join(keys)

        values = []
        for row in data[array_name]:
            values.append([
                primary_key_value(row, table)] + [
                row[key] for key in key_data] + [
                #time_utc_now(),
                #time_utc_now()
            ])
    elif array_name == 'values':
        key_data = data[array_name][0].keys()
        key_data_meta = ['symbol', 'exchange', 'mic_code']
        keys = [f'{primary_key_str(table)}']+['symbol_exchange_mic_code']+list(key_data)+['created_at', 'updated_at']
        keys_str = ','.join(keys)

        values = []
        meta = [str(data['meta'][key]) for key in key_data_meta]

        for row in data[array_name]:
            values.append([
                f'{'_'.join(meta + [row['datetime']])}',
                f'{'_'.join(meta)}'] + [
                row[key] for key in key_data] + [
                #time_utc_now(),
                #time_utc_now()
            ])

    set_clause = ",\n   ".join(
        f'{key} = EXCLUDED.{key}' for key in key_data
    )

    where_clause = ' OR\n    '.join(
        f'{table}.{key} IS DISTINCT FROM EXCLUDED.{key}' for key in key_data
    )

    query = f"""INSERT INTO {table} ({keys_str}) 
                VALUES %s
                ON CONFLICT ({primary_key_str(table)})
                DO UPDATE SET
                    {set_clause},
                    updated_at = EXCLUDED.updated_at
                WHERE
                    {where_clause};
                """

    try:
        execute_values(cur, query, values)
        conn.commit()

    except DatabaseError as e:
        print("Error code:", e.pgcode)
        print("Message:", e.pgerror)
        print("Detail:", e.diag.message_detail)
        print("Table:", e.diag.table_name)
        print("Constraint:", e.diag.constraint_name)
        print("Column:",e.diag.column_name)
    
    finally:
        disconnect(conn, cur)

#dataname1='timeseries_apple'
#dataname2='stock_list'
#table1='api_chartdata'
#table2='api_stocklist'
#array_name1='values'
#array_name2='data'
#
#from datetime import datetime
#start = datetime.now()
#loadjson(dataname2, table2, array_name2)
#print(datetime.now()-start)

def calldata():
    conn, cur = connect()

    cur.execute("SELECT * FROM ")

    disconnect(conn, cur)