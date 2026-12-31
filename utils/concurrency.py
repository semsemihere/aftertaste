import asyncio

from collections import defaultdict
from contextlib import asynccontextmanager 


class ConcurrencyManager:

    def __init__(self, max_concurrent: int = 2):
        self._thread_locks = defaultdict(asyncio.Lock)
        self._semaphore = asyncio.Semaphore(max_concurrent) 

    @asynccontextmanager
    async def acquire(self, thread_id: int):
        async with self._thread_locks[thread_id]:
            async with self._semaphore:
                yield


concurrency = ConcurrencyManager(max_concurrent=2)