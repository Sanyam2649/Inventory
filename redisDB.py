from config import REDIS_HOST, REDIS_PASSWORD, REDIS_PORT, DECODE_RESPONSES
from redis_om import get_redis_connection

redis = get_redis_connection(
    host=REDIS_HOST,
    port=int(REDIS_PORT),
    password=REDIS_PASSWORD, 
    decode_responses=DECODE_RESPONSES,
)
