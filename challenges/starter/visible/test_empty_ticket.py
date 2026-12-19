import pytest

from model_client import ModelClient
from tests.support.fake_model import FakeModel
from triage import Triager


def test_an_empty_ticket_sends_nothing():
    with FakeModel() as model:
        triager = Triager(ModelClient(base_url=model.url, api_key="test"), [])
        with pytest.raises(ValueError):
            triager.triage("")
        assert model.requests == []
