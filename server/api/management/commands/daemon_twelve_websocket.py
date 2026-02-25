import asyncio
import json
import logging
import websockets

from channels.layers import get_channel_layer
from datetime import datetime, timezone
from decouple import config
from django.core.management.base import BaseCommand

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Connects and Subscribes to twelve data WebSocket'
    
    def handle(self, *args, **kwargs):
        asyncio.run(self.start())
    
    async def start(self):
        self.channel_layer = get_channel_layer()
        self.channel_name = await self.channel_layer.new_channel()
        await self.channel_layer.group_add('twelve_daemon', self.channel_name)
        
        await asyncio.gather(
            self.websocket_connection(),
            self.receive()
        )
    
    async def websocket_connection(self):
        uri = f'wss://ws.twelvedata.com/v1/quotes/price?apikey={config('API_KEY')}'

        while True:
            try:
                self.websocket = await websockets.connect(uri)
                self.last_heartbeat = asyncio.get_event_loop().time()
                self.send_heartbeat_task = asyncio.create_task(self.send_heartbeat())
                self.watch_heartbeat_task = asyncio.create_task(self.watch_heartbeat())
                #await self.subscribe_start(self.websocket)
             
                while True:
                    response = await self.websocket.recv()
                    asyncio.create_task(self.message_watcher(response))
                    print(f'Response: {response}')

            except websockets.ConnectionClosed:
                print('Connection closed')
            except Exception as e:
                print(f'WebSocket error: {e}')
            finally:
                self.send_heartbeat_task.cancel()
                self.watch_heartbeat_task.cancel()
                await asyncio.gather(self.send_heartbeat_task, self.watch_heartbeat_task, return_exceptions=True)

            print('Waiting 5 seconds before reconnect...')
            await asyncio.sleep(5)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.handlers = {
            'twelve_subscribe': self.subscribe,
            'twelve_unsubscribe': self.unsubscribe
        }

    async def receive(self):
        while True:
            event = await self.channel_layer.receive(self.channel_name)
            print(f'Twelve got: {event}')
            event_type = event.get('type')
            handler = self.handlers.get(event_type)

            if not handler:
                print(f'No handler for event type: {event_type}')
                return
            
            try:
                print(f'Twelve runs: {event_type}')
                await handler(event)

            except Exception as e:
                print(f'Handler function {event_type} failed: {e}')
    

    async def send_heartbeat(self):
        while True:
            try:
                message = {"action": "heartbeat"}
                await self.websocket.send(json.dumps(message))
                await asyncio.sleep(10)
            except Exception as e:
                print(f'Heartbeat error: {e}')
                break

    async def watch_heartbeat(self):
        while True:
            try:
                await asyncio.sleep(15)
                now = asyncio.get_event_loop().time()
                print(f'heartbeat watcher time difference: {now-self.last_heartbeat}')
                if now-self.last_heartbeat > 25:
                    self.websocket.close()
            except Exception as e:
                print(f'heartbeat watch error: {e}')

    async def subscribe(self, event):
        symbol = event['symbol']
        exchange = event.get('exchange')

        if not exchange:
            params = {'symbols': symbol}
        else:
            params = {'symbols':[{
                'symbol': symbol,
                'exchange': exchange
            }]}
        message = {
            'action': 'subscribe',
            'params': params
        }
        await self.websocket.send(json.dumps(message))
        print(f'Subscribe to {symbol}')
        print('Message: ',message)

    async def unsubscribe(self, event):
        symbol = event['symbol']
        exchange = event.get('exchange')

        if not exchange:
            params = {'symbols': symbol}
        else:
            params = [{
                'symbol': symbol,
                'exchange': exchange
            }]
        
        message = {
            'action': 'unsubscribe',
            'params': params
        }
        await self.websocket.send(json.dumps(message))
        print(f'Unsubscribe to {symbol}')

    async def message_watcher(self, response):
        try:
            data = json.loads(response)
            event = data.get('event')

            if event == 'price':
                symbol = data.get('symbol')
                exchange = data.get('exchange')
                price = data.get('price')
                timestamp = data.get('timestamp')
                dt_timestamp = str(datetime.fromtimestamp(timestamp, timezone.utc))

                groupname = f'{symbol}-{exchange}' if exchange else symbol
                clean_groupname = groupname.replace('/', '-')

                message_react = {
                    'action': 'task_append_live_data',
                    'groupname': clean_groupname,
                    'symbol': symbol,
                    'exchange': exchange,
                    'price': price,
                    'timestamp': dt_timestamp
                }

                await self.channel_layer.group_send(
                    clean_groupname,
                    {
                        'type': 'handle_broadcast_frontend',
                        'group': clean_groupname,
                        'payload': message_react
                    }
                )

                await self.channel_layer.group_send(
                    'redis_daemon',
                    {
                        'type': 'store_live_data',
                        'symbol': symbol,
                        'exchange': exchange,
                        'data': {
                            'price': price,
                            'timestamp': str(timestamp)
                        }
                    }
                )
                print(f'Pushed to {clean_groupname}: {message_react}')
            
            elif event == 'heartbeat':
                status = data.get('status')
                if status == 'ok':
                    self.last_heartbeat = asyncio.get_event_loop().time()
                    print(f'heartbeat check: {self.last_heartbeat}')
                else:
                    await self.websocket.close()
            
            elif event == 'subscribe-status':
                fails = data.get('fails')
                if fails != None:
                    print(f'twelve_subscribe fails: {fails}')
    
        except Exception as e:
            print(f'message_watcher error: {e}')

    async def error_to_db(self):
        pass











# testing code
    async def subscribe_start(self, websocket):
        message = {
            "action": "subscribe", 
            "params": {
                "symbols": [{
                    "symbol": "AAPL",
                    "exchange": "NASDAQ"
                }, {
                    "symbol": "EUR/USD",
                    "type": "Forex"
                }]
            }}
        
        await websocket.send(json.dumps(message))
        print('subscribe')

    async def unsubscribe_start(self, websocket):
        message = {
            "action": "unsubscribe", 
            "params": {
               "symbols": "AAPL,EUR/USD"
        }}

        await websocket.send(json.dumps(message))
        print('unsubscribe')