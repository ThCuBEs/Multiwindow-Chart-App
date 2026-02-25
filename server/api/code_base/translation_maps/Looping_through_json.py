data = {
  "cash_flow": [
    {
      "fiscal_date": "2023-09-30",
      "cash_flow_from_operating_activities": {
        "net_income_from_continuing_operations": 96995000000,
        "operating_cash_flow": 110543000000,
      }}]}

def explaining_loop():
    for index, item in enumerate(data["cash_flow"]):
        print(f"Entry #{index + 1}")

        # Print the top 4 keys
        for key in list(item.keys())[:4]:
            print(f"Key: {key}")
            # Print key inside top key
            try:
                # Check if the key corresponds to a dictionary and print its content
                if isinstance(item[key], dict):
                    for sub_key, sub_item in item[key].items():
                        print(f"  Sub-key: {sub_key}, Value: {sub_item}")
                # If the key corresponds to a list or other iterable, print its items
                elif isinstance(item[key], list):
                    for sub_item in item[key]:
                        print(f"  Item: {sub_item}")
                # For any other value types (int, str, etc.), print the value directly
                else:
                    print(f"  Value: {item[key]}")
            except Exception as e:
                print(f"Error processing key {key}: {e}")


def json_loop_write_translation_map(mapname, data, data_key):
    print(f'MAP_{mapname} = '+'{')
    for item in data[f'{data_key}']:
        for key in list(item.keys()):
            print(f"    '{key}': "+'{')
            print(f"        'reference':{None},")
            print(f"        'us':'{key.replace('_', ' ')}',")
            print("        'ger':''")
            print("    },")
            if isinstance(item[key], dict):
                for sub_key in item[key].keys():
                    print(f"    '{sub_key}': "+'{')
                    print(f"        'reference':'{key}.{sub_key}'")
                    print(f"        'us':'{sub_key.replace('_', ' ')}',")
                    print("        'ger':''")
                    print("    },")
    print('}')

sp4='    '
sp4_count=2


def json_loop_write_plain_jsx_component(map, name, lang, data, data_key):
    print(f'import use{name} from "../../../hooks/api/use{name}"')
    print()
    print(f'export default function {name}(symbol, lang) '+'{')
    print(sp4+f'const data = use{name}(symbol)')
    print()
    print(sp4+'return (')
    print(sp4*2+f'<div className="{name}">')
    print(sp4*3+f'<h2>{name}</h2>')
    for item in data[f'{data_key}']:
        for key in list(item.keys()):
            print(sp4*3+f'<div className="{key}">')
            if isinstance(item[key], dict):
                print(sp4*4+f'<h3>{map.get(key).get(lang)}</h3>')
                
                for sub_key in item[key].keys():
                    print(sp4*4+f'<span className="label">{map.get(sub_key).get(lang)}: </span>')
                    print(sp4*4+f'<span className="value">{key}.{sub_key}</span>')
            else:
                print(sp4*4+f'<span className="label">{map.get(key).get(lang)}: </span>')
                print(sp4*4+f'<span className="value">{key}</span>')
            print(sp4*3+'</div>')
    print(sp4*2+'</div>')
    print(sp4+')')
    print('}')

def json_loop_write_loop_jsx_component():
    pass

import json
from TRANSLATION_MAPS import (
    MAP_EARNINGS,
    MAP_CASH_FLOW_CONSOLIDATED,
)

def get_map_keys(map, key, lang=None):
    text = map.get(key, 'not found').get(lang, 'not found either')
    print(text)

def open_json(json_name):
    with open(f'server/api/code_base/translation_maps/{json_name}.json', 'r') as f: 
        data = json.load(f)
    
    return data

#get_map_keys(MAP_CASH_FLOW_CONSOLIDATED, 'operating_cash_flow', 'us')

json_name = 'earnings'
data = open_json(json_name)
#json_loop_write_translation_map('EARNINGS', data, 'earnings')
json_loop_write_plain_jsx_component(MAP_EARNINGS, 'Earnings', 'us', data, 'earnings')