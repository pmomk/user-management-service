import os
from slowapi import Limiter
from slowapi.util import get_remote_address

def _key_func(request):
    # In tests, isolate by a header so each test can have a unique key
    if os.getenv("ENVIRONMENT") == "test":
        return request.headers.get("X-Test-Client", "test-default")
    return get_remote_address(request)

limiter = Limiter(key_func=_key_func)