import json
import logging

from channels.layers import get_channel_layer
from channels.generic.websocket import AsyncWebsocketConsumer
from core.utils.redis_client import redis_client

logger = logging.getLogger(__name__)

class MainReactConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.running = True
        self.redis = redis_client
        
        await self.accept()
        await self.channel_layer.group_add('heartbeat', self.channel_name)

        payload = {
            'payload':{ 
                'action': 'info',
                'message': f'Websocket connected: {self.channel_name}'
        }}
        await self.handle_broadcast_frontend(payload)

        await self.redis.sadd('active_connections', self.channel_name)
        await self.redis.set(f'heartbeat:{self.channel_name}', 1, ex=30)

    async def disconnect(self, close_code):
        if not self.running:
            return
        self.running = False
        print(f'DISCONNECT called with close code: {close_code}')
        await self.redis.srem('active_connections', self.channel_name)
        await self.cleanup_subscriptions()
    
    async def cleanup_subscriptions(self):
        await self.channel_layer.group_send(
            'redis_admin',
            {
                'type': 'force_disconnect_twelve',
                'channel_name': self.channel_name
            }
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.handlers = {
                'internal-sub': self.handle_internal_subscribe,
                'internal-unsub': self.handle_internal_unsubscribe,

                'broadcast-message-group': self.handle_broadcast_group,
                'handle_broadcast_frontend': self.handle_broadcast_frontend,

                'subscribe-api': self.handle_twelve_subscribe,
                'unsubscribe-api': self.handle_twelve_unsubscribe,
                
                'heartbeat-pong': self.receive_heartbeat,
            }
        
    def require_fields(self, data, *fields):
        missing = [f for f in fields if not data.get(f)]
        if missing:
            raise ValueError(f'Missing required fields: {missing}')

    async def receive(self, text_data):
        print(f'text_data: {text_data}')
        try:
            data = json.loads(text_data)
            event_action = data.get('action')
            event_type = data.get('type')

            if event_action:
                task = event_action
            elif event_type:
                task = event_type
            else:
                return

            handler = self.handlers.get(task)

            if not handler:
                print(f'Unknown event_type: {task}')
                return
            
            try:
                await handler(data)

            except Exception as e:
                print(f'Handler function {task} failed: {e}')

        except ValueError as e:
            print(f'ValueError receive consumer: {e}')
            payload = {
                'payload':{
                    'action': 'error',
                    'message': f'Consumer received ValueError: {str(e)}'
            }}
            await self.handle_broadcast_frontend(payload)

        except json.JSONDecodeError:
            print('Invalid JSON received')
            
        except Exception as e:
            print(f'Error in MainReactConsumer receive: {e}')

    async def handle_internal_subscribe(self, data):
        self.require_fields(data, 'group')
        group = data['group']

        #further logic for internal methods

        await self.channel_layer.group_add(group, self.channel_name)
        
        payload = {
            'payload': {
                'action': 'info',
                'message': f'Subscribed to {group}'
            }}
        await self.handle_broadcast_frontend(payload)

    async def handle_internal_unsubscribe(self, data):
        self.require_fields(data, 'group')
        group = data['group']

        #further logic for internal methods

        await self.channel_layer.group_discard(group, self.channel_name)

        payload = {
            'payload': {
                'action': 'info',
                'message': f'Unsubscribed from {group}'
            }}
        await self.handle_broadcast_frontend(payload)

    async def handle_broadcast_group(self, data):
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

    async def handle_broadcast_frontend(self, event):
        print(f'handle broadcast frontend received: {event}')
        payload = event.get('payload')
        if not payload:
            print(f'No payload in handle_broadcast_frontend: {event}')
            return
        await self.send(text_data=json.dumps(payload))

    async def handle_twelve_subscribe(self, data):
        self.require_fields(data, 'group', 'symbol')
        group = data['group']
        symbol = data['symbol']
        exchange = data.get('exchange')

        await self.redis.sadd(f'subscriptions:{self.channel_name}', group)

        await self.channel_layer.group_send(
            'redis_daemon',
            {
                'type': 'subscribe_twelve',
                'group': group,
                'symbol': symbol,
                'exchange': exchange
            }
        )

        await self.channel_layer.group_add(group, self.channel_name)

        payload = {
            'payload':{ 
                'action': 'info',
                'message': f'Subscribed to {group}'
        }}
        await self.handle_broadcast_frontend(payload)

    async def handle_twelve_unsubscribe(self, data):
        self.require_fields(data, 'group', 'symbol')
        group = data['group']
        symbol = data['symbol']
        exchange = data.get('exchange')

        await self.redis.srem(f'subscriptions:{self.channel_name}', group)

        await self.channel_layer.group_send(
            'redis_daemon',
            {
                'type': 'unsubscribe_twelve',
                'group': group,
                'symbol': symbol,
                'exchange': exchange
            }
        )

        await self.channel_layer.group_discard(group, self.channel_name)

        payload = {
            'payload':{
                'action': 'info',
                'message': f'Unsubscribed from {group}'
        }}
        await self.handle_broadcast_frontend(payload)
        
    async def receive_heartbeat(self, data):
        await self.channel_layer.group_send(
            'heartbeat_daemon',
            {
                'type': 'store_heartbeat',
                'channel_name': self.channel_name
            }
        )