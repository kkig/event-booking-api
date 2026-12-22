import pytest
from django.core.cache import cache


@pytest.fixture(autouse=True)
def clear_throttle_cache():
    """Clear the throttle cache before each test to ensure a clean state."""
    cache.clear()
    yield
    cache.clear()
