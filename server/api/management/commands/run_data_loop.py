import asyncio
import json
from channels.layers import get_channel_layer
from django.core.management.base import BaseCommand

class Command(BaseCommand):
    help = 'Runs the data changing loop'

    def handle(self, *args, **kwargs):
        asyncio.run(self.data_loop())

    async def data_loop(self):
        channel_layer = get_channel_layer()
        i = 0
        while True:
            i += 1
            message = json.dumps({'symbol':'counter', 'timestamp': i, 'price': i})
            await channel_layer.group_send(
                'updates_group',
                {
                    'type': 'broadcast_message',
                    'group': 'updates_group',
                    'message': message
                }
            )
            print(i)
            await asyncio.sleep(1)
            