from __future__ import annotations

import hashlib

from django.conf import settings
from django.core.cache import cache


def client_ip(request) -> str:
    if getattr(settings, "USE_X_FORWARDED_FOR", False):
        forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
        if forwarded:
            return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR") or "unknown"


def _cache_key(namespace: str, value: str) -> str:
    digest = hashlib.sha256(value.encode("utf-8")).hexdigest()[:32]
    return f"rl:{namespace}:{digest}"


def is_rate_limited(*, namespace: str, value: str, limit: int, window_seconds: int) -> bool:
    """
    Fixed-window counter. Returns True when the caller should be blocked.
    Uses Django's cache backend (configure Redis/Memcached in production).
    """
    if limit <= 0:
        return False

    key = _cache_key(namespace, value)
    try:
        current = cache.get(key)
        if current is None:
            cache.set(key, 1, timeout=window_seconds)
            return False
        if int(current) >= limit:
            return True
        try:
            cache.incr(key)
        except ValueError:
            cache.set(key, int(current) + 1, timeout=window_seconds)
        return False
    except Exception:
        # Fail open on cache errors so the site keeps accepting leads.
        return False
