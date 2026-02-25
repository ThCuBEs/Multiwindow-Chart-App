def values(validated_data, now):
    values = [
            (
                item['symbol'], item['name'], item['currency'], now, now
            )
            for item in validated_data
        ]

def rewrite_values_func(validated_data, now):
    values_list = ('symbol', 'name', 'currency')
    values = []
    for item in validated_data:
        values_items = []
        for i in values_list:

            values_items.append(item[f'{i}'])
        for i in range(2):
            values_items.append(now)
        values.append(values_items)

values_list = ('symbol', 'name', 'currency')
insert_fields = ('hello', 'what', 'is')

text_val = ', '.join(values_list)
text_field = ', '.join(insert_fields)
text_all = ', '.join([text_val, text_field])
print(text_val,',',text_field) 
print(text_all)

total_values = []
for item in values_list:
    total_values.append(f'{item} = excluded.{item}')

total_values.append('updated_at = NOW')
print(', '.join(total_values),', updated_at = NOW()')

combinded_list = values_list + insert_fields
print(combinded_list)

data0 = [{'sym':3}, {'sym':4}]
data1 = {'data': [{'sym':3}, {'sym':4}]}
data2 = {'result':{'data': [{'sym':3}, {'sym':4}]}}

MAP = {
    'data0':{
        'depth':0
    },
    'data1':{
        'depth':1,
        'depth_name':'data'
    },
    'data2':{
        'depth':2,
        'depth_name':('result', 'data')
    }
}

def return_data_struct(MAP, data_name, data):
    model = MAP.get(data_name)
    depth = model.get('depth')
    depth_name = model.get('depth_name')

    if depth == 0:
        return data
            
    elif depth == 1:
        return data[f'{depth_name}']
    elif depth == 2:
        return data[f'{depth_name[0]}'][f'{depth_name[1]}']
    else:
        print('No depth')


def return_data_struct2(MAP, data_name, data):
    model = MAP.get(data_name)
    depth = model.get('depth', 0)
    depth_name = model.get('depth_name', [])

    if depth == 0:
        return data

    # Ensure depth_name is iterable
    if isinstance(depth_name, str):
        depth_name = [depth_name]

    try:
        for key in depth_name:
            data = data[key]
        return data
    except (KeyError, TypeError):
        print("Invalid path or structure")
        return None

data = return_data_struct(MAP, 'data2', data2)
data_2 =return_data_struct2(MAP, 'data2', data2)
print(data)
print(data_2)

for item in data:
    print(item['sym'])
