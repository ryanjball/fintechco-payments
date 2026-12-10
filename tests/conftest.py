import pytest
from fastapi.testclient import TestClient

from payments.api.refunds import reset_idempotency
from payments.app import app
from payments.ledger import ledger


@pytest.fixture(autouse=True)
def clean_ledger():
    ledger.reset()
    reset_idempotency()
    yield
    ledger.reset()
    reset_idempotency()


@pytest.fixture
def client():
    return TestClient(app)
