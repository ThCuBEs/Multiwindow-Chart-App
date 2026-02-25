from datetime import datetime, timedelta
from decouple import config
from func_api_update_data import api_to_db, api_get_data
from .MAPS import TIME_MAP

def access_earliest_timestamp(data_json):
    timestamp_str = data_json.get('datetime')
    timestamp_date = datetime.strptime(timestamp_str, '%Y-%m-%d')
    time_delta_days = (datetime.now()-timestamp_date).days
    
    return timestamp_str, time_delta_days 

def timeseries_interval_outputsize(interval_type, start_date_days):
    if interval_type == 'standard':
        interval = config.get('interval')
        outputsize = config.get('outputsize')
    else:
        interval = interval_type
        if interval_type == '1min':
            outputsize = start_date_days * 14 * 60
        elif interval_type == '5min':
            outputsize = start_date_days * 14 * 12
        elif interval_type == '15min':
            outputsize = start_date_days * 14 * 4

    return interval, outputsize

def timeseries_large_outputsize(outputsize, start_date):
    start_date_list=[]
    remainder_set=False

    if outputsize > 5000:
        iterations = outputsize // 5000 + 1
        remainder = outputsize % 5000
        remainder_set=True
    
    if remainder_set:
        for i in range(iterations):
            if i == iterations -1:
                start_date_list.append(start_date + timedelta(days=5000*(i+1)) + timedelta(days=remainder))
                break
            start_date_list.append(start_date + timedelta(days=5000*(i+1)))
    else:
        start_date.append(start_date + timedelta(days=outputsize))
    
    return start_date_list

def load_timeseries(model_name, options_values, interval_type='standard'):
    
    data_json_earliest_timestamp = api_get_data('EarliestTimestamp', options_values)
    start_date_earliest_timestamp, start_date_days_earliest_timestamp = access_earliest_timestamp(data_json_earliest_timestamp)

    for item in TIME_MAP:
        config = TIME_MAP.objects.get(item)
        start_date_days = config.get('start_date_days')     
        
        interval, outputsize = timeseries_interval_outputsize(interval_type, start_date_days)
            

        if start_date_days == None:
            start_date = start_date_earliest_timestamp
            outputsize = start_date_days_earliest_timestamp / 30

        elif start_date_days <= start_date_days_earliest_timestamp:
            start_date = (datetime.now()-timedelta(days=start_date_days)).strftime('%Y-%m-%d')

        elif start_date_days > start_date_days_earliest_timestamp and start_date_days_last < start_date_days_earliest_timestamp: 
            start_date = start_date_earliest_timestamp
            
        else:    
            continue
   
        start_date_days_last = start_date_days 
        start_date_list = timeseries_large_outputsize(outputsize, start_date)
        
        for item in start_date_list:

            options_optional_values=[]
            options_optional_values.append(start_date)
            options_optional_values.append(interval)
            options_optional_values.append(outputsize)
            api_to_db(model_name, options_values, options_optional_values)