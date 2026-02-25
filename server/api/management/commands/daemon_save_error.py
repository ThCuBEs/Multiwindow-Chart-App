import asyncio
from channels.layers import get_channel_layer
from django.core.management.base import BaseCommand

from ...serializers import ErrorSerializer

class Command(BaseCommand):
    help = 'Saves Errors to db and sends Email'

    def handle(self, *args, **kwargs):
        asyncio.run(self.start())

    async def start(self):
        print('start')
        self.channel_layer = get_channel_layer()
        self.channel_name = await self.channel_layer.new_channel()
        await self.channel_layer.group_add('save_error', self.channel_name)
        await self.message_watcher()

    async def message_watcher(self):
        print('Message watcher')
        while True:
            message = await self.channel_layer.receive(self.channel_name)
            try:
                print(f'message: {message}')
                error_code = message['error_code']
                error = message['error']
                exception = message['exception']

                await self.db_save_error(error_code, error, exception)
                await self.send_email(error_code, error, exception)

                print('error stored')

            except Exception as e:
                try:
                    error_code = 'save_error failed'
                    error = 'Error in message_watcher'
                    exception = str(e)
                    await self.db_save_error(error_code, error, exception)
                except Exception as e:
                    print(f'TOTAL FAIL EXCEPTION: {e}')

    async def db_save_error(self, error_code, error, exception):
        data_error = {
            'error_code': error_code,
            'error': error,
            'exception': exception
        }
        serializer = ErrorSerializer(data=data_error)

        if serializer.is_valid():
            serializer.save()
            print(f'error logged: {data_error}')
        else:
            print(f'failed to save error: {data_error}')

    async def send_email(self, error_code, error, exception):
        # to do
        pass   