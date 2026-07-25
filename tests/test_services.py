import pytest

from src.allocation.adapters.repository import FakeRepository
from src.allocation.service_layer import services


def test_returns_allocation():
    repo = FakeRepository.for_batch(ref="batch1", sku="TABLE", qty=100, eta=None)

    result = services.allocate("order1", "TABLE", 10, repo)
    assert result == "batch1"


def test_error_for_invalid_sku():
    repo = FakeRepository.for_batch(ref="batch1", sku="TABLE", qty=100, eta=None)

    with pytest.raises(services.InvalidSku, match="Invalid sku NONEXISTENTSKU"):
        services.allocate("order1", "NONEXISTENTSKU", 10, repo)


def test_add_batch():
    repo = FakeRepository([])
    services.add_batch("b1", "TABLE", 100, None, repo)
    assert repo.get("b1") is not None
    assert repo.is_committed
