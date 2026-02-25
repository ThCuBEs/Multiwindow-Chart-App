foo = 'foo_'
bar = 'bar_'
list = [foo, bar]

def use_list(list):
    print(type(list))
    print(list)
    for i in list:
        print(i)

use_list(list)

def false():
    foo = False
    bar = None

    if foo:
        print(foo)

    if bar != None:
        print(bar)

    foo = 'hello'
    print(foo)

false()


def generate_api_to_db_param_list(symbol, exchange, mic_code):
    if exchange == False and mic_code == False:
        list = [symbol]
    elif mic_code == False:
        list = [symbol, exchange]
    else:
        list = [symbol, exchange, mic_code]

    return list

symbol='foo'
exchange='bar'
mic_code=False

print(generate_api_to_db_param_list(symbol, exchange, mic_code))


def if_fakse(foo, bar):
    if not foo and not bar:
        print('eins')
    elif foo and not bar:
        print('zwei')
    else:
        print('drei')

foo ='hallo'
bar = 'db'
if_fakse(foo, bar)


def generate_fetch_data_kwargs(symbol, exchange, mic_code):
    kwargs = [symbol]
    if exchange:
        kwargs.append(exchange)
    if mic_code:
        kwargs.append(mic_code)

    return kwargs