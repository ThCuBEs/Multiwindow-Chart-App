import asyncio
import json
import logging
import time

from channels.layers import get_channel_layer
from datetime import datetime as dt, timedelta
from django.core.management.base import BaseCommand

from core.utils.redis_client import redis_client

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Manages the Redis Cache'

    def handle(self, *args, **kwargs):
        print('Redis start')
        self.redis = redis_client
        asyncio.run(self.start())

    async def start(self):
        self.channel_layer = get_channel_layer()

        self.channel_layer = self.channel_layer
        self.channel_name = await self.channel_layer.new_channel()
        await self.channel_layer.group_add('redis_daemon', self.channel_name)
        
        await asyncio.gather(
            #flush redis cache on startup
            self.redis.flushdb(),
            #self.redis.delete('subscriptions'),
            self.receive(),
            #self.redis_clear_key_timed()
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.handlers = {
            'fetch_tick_data': self.fetch_tick_data,
            'store_tick_data': self.set_tick_data,
            'fetch_live_data': self.fetch_live_data,
            'store_live_data': self.set_live_data,

            'subscribe_twelve': self.subscribe_twelve,
            'unsubscribe_twelve': self. unsubscribe_twelve,
            'force_cleanup_twelve': self.force_cleanup_twelve_subscriptions
        }

    async def receive(self):
        while True:
            event = await self.channel_layer.receive(self.channel_name)
            print(f'Redis got: {event}')
            event_type = event.get('type')
            handler = self.handlers.get(event_type)

            if not handler:
                print(f'No handler for event type: {event_type}')
                return
            
            try:
                print(f'Redis runs: {event_type}')
                await handler(event)
            
            except Exception as e:
                print(f'Handler function {event_type} failed: {e}')

    def groupname_builder(self, event):
        symbol = event['symbol']
        exchange = event.get('exchange')
        groupname = f'{symbol}-{exchange}' if exchange else symbol
        return groupname

    async def clear_key(self, key):
        await self.redis.delete(key)

    async def clear_key_range(self):        
        now = dt.now()
        start_ts = now - timedelta(minutes=11)

        all_keys = self.redis.hkeys('subscriptions')
        print('redis subscription all keys: ', all_keys)

        for key in all_keys: 
            raw_list = await self.redis.lrange(key, 0, -1)
            filtered = [
                entry for entry in raw_list
                if not (start_ts <= entry['timestamp'])
            ]

            await self.redis.delete(key)
            for item in filtered:
                await self.redis.rpush(key, json.dumps(item))

    async def redis_clear_key_timed(self):
        while True:
            try:
                await asyncio.sleep(60)
                await self.clear_key_range()
            except Exception as e:
                print(f'Error in redis clear key timed: {e}')

    async def fetch_tick_data(self, event):
        key = self.groupname_builder(event)
        raw_list = await self.redis.zrange(f'{key}-tick', 0, -1)
        redis_tick_data = [json.loads(item) for item in raw_list]
        return redis_tick_data
    
    async def fetch_live_data(self, event):
        key = self.groupname_builder(event)
        parent_key = 'live_data'
        raw = await self.redis.hget(parent_key, key)
        redis_live_data = json.loads(raw) if raw else []
        return redis_live_data

    async def set_live_data(self, event):
        key = self.groupname_builder(event)
        data = event['data']
        redis_data = await self.fetch_key_object('live_data', key)

        datetime_server = dt.now().isoformat()
        timestamp = data['timestamp']
        price = data['price']
        day_volume = data.get('day_volume')
        bid = data.get('bid')
        ask = data.get('ask')

        
        last_entry = redis_data[-1] if redis_data != [] else {}
        
        if last_entry.get('timestamp') == timestamp:
            if last_entry['high'] < price:
                last_entry['high'] = price
            elif last_entry['low'] > price:
                last_entry['low'] = price

            last_entry['close'] = price
            last_entry['day_volume'] = day_volume
            last_entry['bid'] = bid
            last_entry['ask'] = ask

        else: 
            redis_data.append({
            'datetime_server': datetime_server,
            'timestamp': timestamp,
            'open': price,
            'high': price,
            'low': price, 
            'close': price,
            'day_volume': day_volume,
            'bid': bid,
            'ask': ask
            })

            redis_data = [entry for entry in redis_data if int(entry['timestamp']) > int(timestamp) - 900]

        await self.redis.hset('live_data', key, json.dumps(redis_data))

        print(f'redis live_data for {key}: {redis_data}')
        


    async def set_tick_data(self, event):
        groupname = self.groupname_builder(event)
        key = f'{groupname}-tick'
        data = event['data']
        datetime_server = dt.now().isoformat()
        timestamp = data.get('timestamp')
        price = data.get('price')
        
        tick ={
                'datetime_server': datetime_server,
                'timestamp': timestamp,
                'price': price
        }

        tick_json = json.dumps(tick)
        await self.redis.zadd(key, {tick_json: timestamp})

        cutoff = int(time.time()) - 900
        await self.redis.zremrangebyscore(key, 0, cutoff)

        raw_list = await self.redis.zrange(key, 0, -1)
        print(f'redis tick_data: {raw_list}')

    ### Handle Twelve API ###
    async def subscribe_twelve(self, event):
        groupname = self.groupname_builder(event)
        symbol = event.get('symbol')
        exchange = event.get('exchange')

        new_count = await self.redis.incr(f'subscriptions_count:{groupname}')

        if new_count == 1:
            print('redis subscribe to :', groupname)
            await self.send_twelve_daemon('twelve_subscribe', symbol, exchange)
        
        print(f'redis current subscriptions for {groupname}: {new_count}')

    async def unsubscribe_twelve(self, event):
        groupname = self.groupname_builder(event)
        symbol = event.get('symbol')
        exchange = event.get('exchange')

        new_count = await self.redis.decr(f'subscriptions_count:{groupname}')

        if new_count == 0:
            print('redis unsubscribe from:', groupname)
            await self.send_twelve_daemon('twelve_unsubscribe', symbol, exchange)

        elif new_count < 0:
            await self.redis.delete(f'subscriptions:{groupname}')

        print(f'redis current subscriptions for {groupname}: {new_count}')

    async def force_cleanup_twelve_subscriptions(self, event):
        channel_names = event.get('channel_name')

        if not channel_names:
            return
        
        if not isinstance(channel_names, list):
            channel_names = [channel_names]

        for channel_name in channel_names:
            await self.cleanup_twelve_subscriptions(channel_name)

    async def cleanup_twelve_subscriptions(self, channel_name):
        subscriptions = list(await self.redis.smembers(f'subscriptions:{channel_name}'))
        
        pipeline = self.redis.pipeline()
        for subscription_group in subscriptions:
            new_count = pipeline.decr(f'subscount:{subscription_group}')

        pipeline.delete(f'subscriptions:{channel_name}')
        pipeline.zrem('active_connections', channel_name)
        results = await pipeline.execute()

        for subscription_group, new_count in zip(subscriptions, results[:len(subscriptions)]):
            if new_count == 0:
                symbol, _, exchange = subscription_group.partition('-')
                exchange = exchange or None
                await self.send_twelve_daemon('twelve_unsubscribe', symbol, exchange)
            elif new_count < 0:
                await self.redis.delete(f'subcount:{subscription_group}')


    async def send_twelve_daemon(self, type, symbol, exchange):
            await self.channel_layer.group_send(
                'twelve_daemon',
                {
                    'type': type,
                    'symbol': symbol,
                    'exchange': exchange
                }  
            )