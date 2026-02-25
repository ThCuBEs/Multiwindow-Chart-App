from django.http import JsonResponse
from .MAPS import MODEL_SERIALIZER_MAP


def fetch_data(model_name, symbol, exchange=None, mic_code=None):
    model = MODEL_SERIALIZER_MAP.objects.get(model_name)
    table_name = model.objects.get('table')
    serializer_name = model.objects.get('serializer')
    foreign_key_field = model.objects.get('foreign_key')

    if exchange == None and mic_code == None:
        data = table_name.objects.filter(symbol=symbol)
    elif mic_code == None:
        data = table_name.objects.filter(symbol=symbol, exchange=exchange)
    else:
        data = table_name.objects.filter(symbol=symbol, exchange=exchange, mic_code=mic_code) 

    model_fields = MODEL_SERIALIZER_MAP.objects.get(model_name)
    parent_table = model_fields.objects.get('parentstable')
    table = model_fields.objects.get('table')
    serializer_name = model_fields.objects.get('serializer')
    foreign_key_field = model_fields.objects.get('foreign_key')
    
    foreign_key_value = parent_table.objects.get(symbol=symbol)
    data = table(**{foreign_key_field: foreign_key_value})

    serializer = serializer_name(data)
    return JsonResponse(serializer.data)