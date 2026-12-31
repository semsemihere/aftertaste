import asyncio 
import logging
import random 

from collections.abc import Awaitable, Callable
from typing import Any, TypeVar

logger = logging.getLogger(__name__)

T = TypeVar("T")

RETRYABLE_STATUS_CODES = {500, 502, 503, 504}

async def run_with_retry(
        operation: Callable[[], Awaitable[T]],
        max_attempts: int = 3, 
        base_delay: float = 2.0, 
        timeout: float = 30.0,
) -> T: 
    for attempt in range(max_attempts): 
        try: 
            return await asyncio.wait_for(
                operation(), 
                timeout=timeout, 
            )
        except Exception as error:
            status_code = getattr(
                error, "status_code", None
            )

            retryable = (
                status_code in RETRYABLE_STATUS_CODES 
                or isinstance(
                    error, 
                    (asyncio.TimeoutError, ConnectionError)
                )
            )

            if not retryable or attempt == max_attempts - 1:
                raise

            delay = (
                base_delay * (2 ** attempt)
                + random.uniform(0, 1)
            )

            logger.warning(
                "Request failed: %s. "
                "Retry %d/%d in %.1fs",
                type(error).__name__,
                attempt + 1, 
                max_attempts - 1, 
                delay,
            )

            await asyncio.sleep(delay)

    raise RuntimeError("Unexpected retry state")
