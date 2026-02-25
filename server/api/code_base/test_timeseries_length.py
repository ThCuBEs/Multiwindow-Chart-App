TIME_MAP= {
    '1d':{
        'interval':'1min',
        'outputsize':1440,
        'start_date_days':0
    },
    '5d':{
        'interval':'5min',
        'outputsize':1440,
        'start_date_days':6
    },
    '1m':{
        'interval':'30min',
        'outputsize':1440,
        'start_date_days':29
    },
    '3m':{
        'interval':'1h',
        'outputsize':2160,
        'start_date_days':89
        },
    '6m':{
        'interval':'2h',
        'outputsize':2160,
        'start_date_days':179
        },
    '1y':{
        'interval':'1day',
        'outputsize':364,
        'start_date_days':364
        },
    '5y':{
        'interval':'1week',
        'outputsize':260,
        'start_date_days':1824
        },
    'all':{
        'interval':'1month',
        'outputsize':None,
        'start_date_days':None

    }
}

def timeseries_key_list(time_delta_days):
    length_list=[]
    start_date_last = 0
    for item in TIME_MAP:
        config = TIME_MAP.get(item)
        start_date_days = config.get('start_date_days')

        if start_date_last >= time_delta_days:
            length_list.append('all')
            break
        else:
            length_list.append(item)

        start_date_last = start_date_days
    
    return length_list

timeseries_key_list(25)