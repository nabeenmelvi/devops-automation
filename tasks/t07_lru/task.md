Create a Python module `lru.py` with a class `LRUCache` (do NOT use `functools.lru_cache`):
- `LRUCache(capacity: int)`: raise `ValueError` if capacity is not a positive int
- `get(key)` returns the value, or `None` if the key is missing; a successful get marks the key as most recently used
- `put(key, value)` inserts or updates; updating also marks the key as most recently used; if the cache is over capacity, evict the least recently used key
- `__len__` returns the number of stored keys; `__contains__` checks a key WITHOUT changing its recency
- `keys()` returns the keys as a list ordered from least recently used to most recently used
