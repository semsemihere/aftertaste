import asyncio
import time

from utils.concurrency import ConcurrencyManager


manager = ConcurrencyManager(max_concurrent=2)

start = time.monotonic()


async def fake_request(thread_id, name, duration):

    async with manager.acquire(thread_id):

        print(
            f"{time.monotonic() - start:.1f}s "
            f"| START {name}"
        )

        await asyncio.sleep(duration)

        print(
            f"{time.monotonic() - start:.1f}s "
            f"| END   {name}"
        )


async def main():

    await asyncio.gather(
        fake_request(1, "A1", 3),
        fake_request(1, "A2", 2),
        fake_request(2, "B1", 2),
        fake_request(3, "C1", 1),
    )


if __name__ == "__main__":
    asyncio.run(main())