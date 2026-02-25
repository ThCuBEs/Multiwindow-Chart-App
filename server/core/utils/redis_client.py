from decouple import config
from redis import asyncio as redis

redis_client = redis.Redis(
    host=config('REDIS_HOST'),
    port=config('REDIS_PORT'),
    db = 1,
    decode_responses=True
)