from apps.api.main import app as deployed_app
from factoryvision.api import app


def test_deployed_api_entrypoint_exports_factoryvision_app():
    assert deployed_app is app
