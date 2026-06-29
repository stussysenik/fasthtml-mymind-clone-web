"""Test configuration. Set env *before* anything imports app.config, which reads
it at import time. No real mymind-api or network is ever touched — the seam's
httpx layer is mocked with respx.
"""

import os

os.environ.setdefault("MYMIND_API_BASE", "http://testserver")
os.environ.setdefault("INSECURE_COOKIES", "1")
os.environ.setdefault("SESSION_SECRET", "test-secret-not-for-production")

API_BASE = os.environ["MYMIND_API_BASE"]
