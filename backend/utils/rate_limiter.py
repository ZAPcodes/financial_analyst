"""
Rate Limiter — manages Gemini API rate limits for free-tier usage.

Free tier limit: 5 requests per minute per model.
The pipeline makes 3 LLM calls + 1 embedding call, so we throttle
to stay within quota by spacing calls ~15s apart.
"""
import asyncio
import time
import functools
from typing import Callable, Any

# Minimum seconds between consecutive Gemini API calls
_MIN_CALL_INTERVAL = 15.0
_last_call_time = 0.0
_lock = None

def get_lock():
    global _lock
    if _lock is None:
        _lock = asyncio.Lock()
    return _lock

async def rate_limited_call(fn: Callable, *args, **kwargs) -> Any:
    """
    Execute a blocking Gemini API call with rate limiting.
    """
    global _last_call_time
    lock = get_lock()
    print("[rate-limiter] Attempting to acquire lock...", flush=True)
    try:
        async with lock:
            print("[rate-limiter] Lock acquired!", flush=True)
            now = time.monotonic()
            elapsed = now - _last_call_time
            if elapsed < _MIN_CALL_INTERVAL:
                wait = _MIN_CALL_INTERVAL - elapsed
                print(f"[rate-limiter] Waiting {wait:.1f}s before next Gemini call...", flush=True)
                await asyncio.sleep(wait)
            _last_call_time = time.monotonic()
            print("[rate-limiter] Releasing lock, starting thread...", flush=True)
    except Exception as e:
        print("[rate-limiter] Exception acquiring lock:", e, flush=True)
        raise

    # Run the blocking call in a thread
    return await asyncio.to_thread(fn, *args, **kwargs)
