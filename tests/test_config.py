import pytest

from factoryvision.config import DEFAULT_SECRET_KEY, Settings


def test_production_settings_reject_default_secret():
    with pytest.raises(ValueError, match='SECRET_KEY'):
        Settings(environment='production', secret_key=DEFAULT_SECRET_KEY)


def test_production_settings_reject_unbounded_token_lifetime():
    with pytest.raises(ValueError, match='ACCESS_TOKEN_TTL_SECONDS'):
        Settings(environment='production', secret_key='a' * 64, access_token_ttl_seconds=3601)
