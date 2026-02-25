from django.http import JsonResponse
from .func_api_check_for_update import check_if_update
from .func_api_update_data import db_save_data
from .func_db_fetch_data import fetch_data

def generate_api_to_db_param_list(symbol, exchange, mic_code):
    if exchange == None and mic_code == None:
        list = [symbol]
    elif mic_code == None:
        list = [symbol, exchange]
    else:
        list = [symbol, exchange, mic_code]

    return list

def handle_get_request(list_name, model_name, symbol, exchange=None, mic_code=None):
    
    update, last_update = check_if_update(list_name, model_name, symbol)
    
    if last_update != None:
        fetch_data(model_name, symbol, exchange, mic_code)
    
    if update:
        param_list = generate_api_to_db_param_list(symbol, exchange, mic_code)
        db_save_data(model_name, 'data', param_list)

        if last_update != None:
            return JsonResponse({'status':'stale'}, status=202)
        else:
            return JsonResponse({'status':'pending'}, status=202)
    
    return JsonResponse({'status':'fresh'}, status=200)


class hallo():
    pass