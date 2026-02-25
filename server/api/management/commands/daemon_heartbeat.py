import asyncio
import logging
from datetime import datetime

from channels.layers import get_channel_layer
from core.utils.redis_client import redis_client
from django.core.management.base import BaseCommand

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Manages the Heartbeat'

    def handle(self, *args, **kwargs):
        print('Heartbeat start')
        asyncio.run(self.start())

    async def start(self):
        self.channel_layer = get_channel_layer()
        self.channel_name = await self.channel_layer.new_channel()
        await self.channel_layer.group_add('heartbeat_daemon', self.channel_name)
        print(f'Heartbeat listening on channel: {self.channel_name}')
        
        self.redis = redis_client

        await asyncio.gather(
            self.heartbeat_commands(),
            self.send_heartbeat_loop(),
            self.sweep_stale_connections_loop()
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.handlers = {
            'store_heartbeat': self.store_heartbeat
        }

    async def receive(self, event):
        while True:
            event = await self.channel_layer.receive(self.channel_name)
            event_type = event.get('type')
            handler = self.handlers.get(event_type)

            if not handler:
                print(f'No handler for event type: {event_type}')
                return
            
            try:
                await handler(event)

            except Exception as e:
                print(f'Handler function {event_type} failed: {e}')
        

    async def heartbeat_commands(self):
        while True:
            message = await self.channel_layer.receive(self.channel_name)
            handler_type = message.get('type')

            handler = getattr(self, handler_type, None)

            if handler:
                await handler(message)
            else:
                print(f'No handler for message type: {handler_type}')

    async def send_heartbeat_loop(self):
        while True:
            start = asyncio.get_event_loop().time()
            print(f'heartbeat sent: {datetime.now()}')
            await self.channel_layer.group_send(
                'heartbeat',
                {
                    'type': 'handle_broadcast_frontend',
                    'payload': {
                        'action': 'heartbeat_ping',
                        'status': 'ok'
                    }
                }
            )
            
            elapsed = asyncio.get_event_loop().time() - start
            await asyncio.sleep(max(0, 10 - elapsed))

    async def store_heartbeat(self, event):
        channel_name = event['channel_name']
        await self.redis.set(f'heartbeat:{channel_name}', 1, ex=15)

    async def sweep_stale_connections_loop(self):
        while True:
            try:
                print(f'sweep stale connections: {datetime.now()}')
                start = asyncio.get_event_loop().time()

                channel_names = await self.redis.smembers('connections')
                dead_channel_names = []
        
                for channel_name in channel_names:
                    alive = await self.redis.exists(f'heartbeat:{channel_name}')
        
                    if not alive:
                        dead_channel_names.append(channel_name)

                if dead_channel_names != []:        
                    await self.channel_layer.group_send(
                        'redis_daemon',
                        {
                            'type': 'force_cleanup_twelve',
                            'channel_name': dead_channel_names
                        }
                    )

                elapsed = asyncio.get_event_loop().time() - start
                await asyncio.sleep(max(0, 60 - elapsed))

            except Exception as e:
                #Log Heartbeat sweep stale connections error
                print(f'Heartbeat sweep stale connections error: {e}')
