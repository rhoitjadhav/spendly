import arq
import arq.connections
from config import REDIS_URL


async def get_redis() -> arq.ArqRedis:
    return await arq.create_pool(
        arq.connections.RedisSettings.from_dsn(REDIS_URL)
    )
