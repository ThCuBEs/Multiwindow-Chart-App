import asyncio
import json
import logging
from channels.consumer import AsyncConsumer
from channels.generic.websocket import AsyncWebsocketConsumer
from core.utils.redis_client import redis_client

logger = logging.getLogger(__name__)

class TwelveCommandConsumer(AsyncConsumer):
    async def start(self):
        await self.channel_layer.group_add('twelve_admin', self.channel_name)
        print(f'Listening on channel: {self.channel_name}')
    
    async def control_message(self, event):
        message = event['message']
        action = message.get('action')
        symbol = message.get('symbol')
        exchange = message.get('exchange')

        print(f'Received control message: {action} {symbol} / {exchange}')

        if action == 'subscribe':
            await self.scope['self_ref'].dynamic_subscribe(symbol, exchange)
        elif action == 'unsubscribe':
            await self.scope['self_ref'].dynamic_unsubscribe(symbol, exchange)

class RedisCommandConsumer(AsyncConsumer):
    async def start(self):
        await self.channel_layer.group_add('redis_admin', self.channel_name)
        print(f'Redis Cache Command listening on channel: {self.channel_name}')
    
    def groupname_builder(self, event):
        message = event['message']
        symbol = message['symbol']
        exchange = message.get('exchange')
        groupname = f'{symbol}-{exchange}' if exchange else symbol
        return groupname, symbol, exchange
    
    async def send_to_redis_daemon(self, payload: dict):
        await self.channel_layer.send(
            self.scope['self_ref'].channel_name,
            payload
        )

    async def fetch_tick(self, event):
        groupname, _, _ = self.groupname_builder(event)
        payload = {
            'type': 'fetch_key_list',
            'key': f'{groupname}-tick'
        }

        await self.send_to_redis_daemon(payload)
    
    async def fetch_live_data(self, event):
        groupname, _, _ = self.groupname_builder(event)
        payload = {
            'type': 'fetch_key_object',
            'parent_key': 'live_data',
            'key': f'{groupname}-live'
        }

        await self.send_to_redis_daemon(payload)

    async def store_live_data(self, event):
        groupname, _, _ = self.groupname_builder(event)
        data = event['message']['data']

        payload= {
            'type': 'store_live_data',
            'key': groupname,
            'data': data
        }

        await self.send_to_redis_daemon(payload)

    async def subscribe(self, event):
        groupname, symbol, exchange = self.groupname_builder(event)
        payload = {
            'type': 'subscribe',
            'groupname': groupname,
            'symbol': symbol,
            'exchange': exchange
        }

        await self.send_to_redis_daemon(payload)

    async def unsubscribe(self, event):
        groupname, symbol, exchange = self.groupname_builder(event)
        payload = {
            'type': 'unsubscribe',
            'groupname': groupname,
            'symbol': symbol,
            'exchange': exchange
        }

        await self.send_to_redis_daemon(payload)

    async def force_disconnect(self, event):
        channel_name = event['channel_name']
        payload = {
            'type': 'forced_disconnect',
            'channel_name': channel_name
        }

        await self.send_to_redis_daemon(payload)   

class HeartbeatConsumer(AsyncConsumer):
    async def start(self):
        await self.channel_layer.group_add('heartbeat_admin', self.channel_name)
        print(f'Heartbeat listening on channel: {self.channel_name}')
        self.heartbeat_controll_task = asyncio.create_task(self.heartbeat_controll())

    async def heartbeat_control(self):
        try:
            while True:
                await self.send_heartbeat()
                await asyncio.sleep(10)
                await self.sweep_statle_connections()
        
        except Exception as e:
            #Log heartbeat
            print('Heartbeatcontroller Error: ', e)

    async def send_heartbeat(self):
        await self.channel_layer.group_send(
            'heartbeat',
            {
                'action': 'heartbeat',
                'status': 'ok'
            }
        )

    async def store_heartbeat(self, event):
        channel_name = event['channel_name']
        await redis_client.set(f'heartbeat:{channel_name}', 1, ex=15)

    async def sweep_statle_connections(self):
        channel_names = await redis_client.smembers('connections')

        for channel_name in channel_names:
            alive = await redis_client.exists(f'heartbeat:{channel_name}')

            if not alive:
                await self.channel_layer.group_send(
                    'redis_admin',
                    {
                        'type': 'force_disconnect',
                        'channel_name': channel_name
                    }
                )

class MainReactConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.running = True

        channel_name = self.channel_name
        await redis_client.sadd('connections', channel_name)
        await redis_client.set(f'heartbeat:{channel_name}', 1, ex=30)
        await self.channel_layer.group_add('heartbeat', channel_name)

        await self.accept()
        await self.send(text_data=json.dumps({'message': f'WebSocket connected: {channel_name}'}))

    async def disconnect(self, close_code):
        if not self.running:
            return
        self.running = False
        print(f'DISCONNECT called with close code: {close_code}')
        await self.cleanup_subscriptions()
    
    async def cleanup_subscriptions(self):
        await self.channel_layer.group_send(
            'redis_admin',
            {
                'type': 'force_disconnect',
                'channel_name': self.channel_name
            }
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.handlers = {
                'internal-sub': self.handle_internal_subscribe,
                'internal-unsub': self.handle_internal_unsubscribe,
                'broadcast': self.handle_broadcast,

                'subscribe_api': self.handle_twelve_subscribe,
                'unsubscribe_api': self.handle_twelve_unsubscribe,
                
                'heartbeat_pong': self.handle_heartbeat,
            }
        
    def require_fields(self, data, *fields):
        missing = [f for f in fields if not data.get(f)]
        if missing:
            raise ValueError(f'Missing required fields: {missing}')

    async def receive(self, text_data):
        try:
            data = json.loads(text_data)
            action = data.get('action')

            if not action:
                return

            handler = self.handlers.get(action)

            if not handler:
                print(f'Unknown action: {action}')
                return
            
            await handler(data)

        except ValueError as e:
            await self.send(text_message=json.dumps({
                'error': str(e)
            }))

        except json.JSONDecodeError:
            print('Invalid JSON received')
            
        except Exception as e:
            print(f'Error in MainReactConsumer receive: {e}')

    async def handle_internal_subscribe(self, data):
        self.require_fields(data, 'group')
        group = data['group']

        #further logic for internal methods

        await self.channel_layer.group_add(group, self.channel_name)
        await self.send(text_message=json.dumps({'message': f'Subscribed to {group}'}))

    async def handle_internal_unsubscribe(self, data):
        self.require_fields(data, 'group')
        group = data['group']

        #further logic for internal methods

        await self.channel_layer.group_discard(group, self.channel_name)
        await self.send(text_message=json.dumps({'message': f'Unsubscribed from {group}'}))

    async def handle_broadcast(self, data):
        self.require_fields(data, 'group', 'message')
        group = data['group']
        message = data['message']

        await self.channel_layer.group_send(
            group,
            {
                'type': 'broadcast_message',
                'group': group,
                'message': message
            }
        )

    async def handle_twelve_subscribe(self, data):
        self.require_fields(data, 'group', 'symbol')
        group = data['group']
        symbol = data['symbol']
        exchange = data.get('exchange')

        await self.channel_layer.group_send(
            'redis_admin',
            {
                'type': 'subscribe_twelve',
                'group': group,
                'symbol': symbol,
                'exchange': exchange
            }
        )

        await self.channel_layer.group_add(group, self.channel_name)
        await self.send(text_message=json.dumps({'message': f'Subscribed to {group}'}))

    async def handle_twelve_unsubscribe(self, data):
        self.require_fields(data, 'group', 'symbol')
        group = data['group']
        symbol = data['symbol']
        exchange = data.get('exchange')

        await self.channel_layer.group_send(
            'redis_admin',
            {
                'type': 'unsubscribe_twelve',
                'group': group,
                'symbol': symbol,
                'exchange': exchange
            }
        )

        await self.channel_layer.group_discard(group, self.channel_name)
        await self.send(text_message=json.dumps({'message': f'Unsubscribed from {group}'}))

    async def handle_heartbeat(self, data):
        self.require_fields(data, 'channel_name')
        channel_name = data['channel_name']

        await self.channel_layer.group_send(
            'heartbeat_admin',
            {
                'type': 'store_heartbeat',
                'channel_name': channel_name
            }
        )