import json
import logging
import fakeredis
import hashlib

logger = logging.getLogger(__name__)


class SleepCache:
    def __init__(self):
        self.client = fakeredis.FakeRedis(decode_responses=True)

    def make_key(self, limit):
        return f"records:limit:{limit}"

    def get(self, limit):
        key = self.make_key(limit)
        cached = self.client.get(key)

        if cached is None:
            logger.debug("Cache MISS: %s", key)
            return None

        logger.debug("Cache HIT: %s", key)
        return json.loads(cached)

    def set(self, limit, response):
        key = self.make_key(limit)
        self.client.set(key, json.dumps(response), ex=90)

    def invalidate(self):
        self.client.flushdb()
        logger.debug("Invalidated sleep cache")


    def make_param_key(self, endpoint, params):
        """Key includes every parameter that changes the result."""
        clean = {k: v for k, v in params.items() if v is not None}
        digest = hashlib.sha256(
            json.dumps(clean, sort_keys=True, default=str).encode()
        ).hexdigest()[:16]
        return f"sleep:{endpoint}:{digest}"

    def get_params(self, endpoint, params):
        key = self.make_param_key(endpoint, params)
        cached = self.client.get(key)

        if cached is None:
            logger.debug("Cache MISS: %s", key)
            return None

        logger.debug("Cache HIT: %s", key)
        return json.loads(cached)

    def set_params(self, endpoint, params, response):
        key = self.make_param_key(endpoint, params)
        self.client.set(key, json.dumps(response), ex=90)

