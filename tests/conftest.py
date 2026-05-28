import pytest


@pytest.fixture(scope="session")
def base_url() -> str:
    return "http://localhost:8080/index.html"
