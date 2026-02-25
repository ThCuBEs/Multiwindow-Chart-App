from datetime import datetime, timedelta, time
from .MAPS import MODEL_SERIALIZER_MAP 


update_periods=[None, 'minutely', 'daily', 'monday', 'weekly', 'monthly', 'quarterly']

def check_for_last_update(list_name, table_name, symbol, exchange, mic_code):
    list = MODEL_SERIALIZER_MAP.objects.get(list_name)
    data_type = MODEL_SERIALIZER_MAP.objects.get(table_name)
    try:
        if exchange == None and mic_code == None:
            stock = list.objects.get(symbol=symbol)
        elif mic_code == None:
            stock = list.objects.get(symbol=symbol, exchange=exchange)
        else:
            stock = list.objects.get(symbol=symbol, exchange=exchange, mic_code=mic_code)
        
        data = data_type.objects.filter(stock=stock).latest('updated_at')
        last_update = data.updated_at
        
    except data_type.DoesNotExist:
        last_update = None

    return last_update

def determine_if_update(table_name, last_update):
    
    data_type = MODEL_SERIALIZER_MAP.objects.get(table_name)
    update_period = data_type.objects.get('update_period')
    
    if last_update == None:
        update=True
    else:
        now = datetime.now()
        
        if update_period == 'minutely' and now - last_update > timedelta(minutes=1):
            update = True
        elif update_period == 'daily' and now - last_update > timedelta(days=1):
            update = True
        elif update_period == 'monday' and datetime.combine(now.date(), time.min) - timedelta(days=datetime.weekday(now))  > last_update:
             update = True
        elif update_period == 'weekly' and now -last_update > timedelta(days=7):
             update = True
        elif update_period == 'monthly' and now - last_update > timedelta(days=28):
            update = True
        elif update_period == 'quarterly' and now - last_update > timedelta(days=90):
            update = True
        else:
            update = False  

    return update

#Final Function
def check_if_update(list_name, table_name, symbol, exchange=None, mic_code=None):
    last_update = check_for_last_update(list_name, table_name, symbol)
    update = determine_if_update(table_name, last_update)

    return update, last_update