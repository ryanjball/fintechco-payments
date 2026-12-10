import pytest
from fastapi.testclient import TestClient

from payments.app import app
from payments.ledger import ledger


@pytest.fixture(autouse=True)
def clean_ledger():
    ledger.reset()
    yield
    ledger.reset()


@pytest.fixture
def client():
    return TestClient(app)
