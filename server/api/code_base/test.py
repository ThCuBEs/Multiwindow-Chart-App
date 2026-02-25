def check(options):
    print('hallo')
    print(type(options))
    for item in options:
        print(item)

check(['a', 'b', 'c'])
check(('nur eins',))


from datetime import datetime, timedelta, time
update_periods=[None, 'minutely', 'daily', 'monday', 'weekly', 'monthly', 'quarterly']

def update(last_update, update_period):
    if update_period == None:
        update = True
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


last_update= datetime.now() - timedelta(hours=60)
update_period='monday'
now=datetime.now()

print(last_update)
print(now.time())
print(now)
print(datetime.combine(now.date(), time.min))
print(update(last_update, update_period))
print(datetime.now()-now)
print(datetime.weekday(datetime.now()))


def type_test():
    x = ['symbol']
    y = ['symbol',]

    print(type(x))
    print(type(y))

type_test()


def test_func_import():
    symbol = 'symbol'
    exchange = 'exchange'
    mic_code = 'mic_code'

    return symbol, exchange, mic_code


symbol, exchange, _ = test_func_import()

def prints(symbol, exchange=None, mic_code=None):
    print(symbol)
    if exchange is not None:
        print(exchange)
    if mic_code is not None:
        print(mic_code)

prints(symbol, exchange=exchange, mic_code=None)
