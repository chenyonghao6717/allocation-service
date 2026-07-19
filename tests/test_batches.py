import pytest
from datetime import date, timedelta
from src.allocation.domain.model import (
    Batch,
    OrderLine,
    allocate,
    OutOfStock,
    LineNotAllocated,
)

today = date.today()
tomorrow = today + timedelta(days=1)
later = tomorrow + timedelta(days=1)


# ----------------------------------------------------------------------
# Tests for Batch
# ----------------------------------------------------------------------


def test_allocating_to_a_batch_reduces_the_available_quantity():
    batch = Batch("batch-001", "TABLE", 20, eta=date.today())
    line = OrderLine("order-ref", "TABLE", 2)

    batch.allocate(line)

    assert batch.available_quantity == 18


def test_can_allocate_if_available_greater_than_required():
    batch = Batch("batch-001", "LAMP", 20, eta=today)
    line = OrderLine("order-123", "LAMP", 2)

    assert batch.can_allocate(line) is True


def test_can_allocate_if_available_equal_to_required():
    batch = Batch("batch-001", "LAMP", 2, eta=today)
    line = OrderLine("order-123", "LAMP", 2)

    assert batch.can_allocate(line) is True


def test_cannot_allocate_if_skus_do_not_match():
    batch = Batch("batch-001", "CHAIR", 2, eta=today)
    line = OrderLine("order-123", "LAMP", 2)

    assert batch.can_allocate(line) is False


def test_can_only_deallocate_allocated_lines():
    batch = Batch("batch-001", "TABLE", 20, eta=today)
    line = OrderLine("order-123", "TABLE", 2)

    batch.allocate(line)
    assert batch.available_quantity == 18

    batch.deallocate(line)
    assert batch.available_quantity == 20


def test_allocation_is_idempotent():
    batch = Batch("batch-001", "TABLE", 20, eta=today)
    line = OrderLine("order-123", "TABLE", 2)

    batch.allocate(line)
    batch.allocate(line)

    assert batch.available_quantity == 18


# ----------------------------------------------------------------------
# Tests for Domain Service: allocate()
# ----------------------------------------------------------------------
def test_prefers_current_stock_batches_to_shipments():
    in_stock_batch = Batch("in-stock-batch", "TABLE", 100, eta=None)
    shipment_batch = Batch("shipment-batch", "TABLE", 100, eta=tomorrow)
    line = OrderLine("order-123", "TABLE", 10)

    allocate(line, [in_stock_batch, shipment_batch])

    assert in_stock_batch.available_quantity == 90
    assert shipment_batch.available_quantity == 100


def test_prefers_earlier_batches():
    earliest = Batch("batch-001", "TABLE", 100, eta=today)
    medium = Batch("batch-002", "TABLE", 100, eta=tomorrow)
    latest = Batch("batch-003", "TABLE", 100, eta=later)
    line = OrderLine("order-123", "TABLE", 10)

    allocate(line, [medium, earliest, latest])

    assert earliest.available_quantity == 90
    assert medium.available_quantity == 100
    assert latest.available_quantity == 100


def test_returns_allocated_batch_ref():
    in_stock_batch = Batch("in-stock-batch", "TABLE", 100, eta=None)
    shipment_batch = Batch("shipment-batch", "TABLE", 100, eta=tomorrow)
    line = OrderLine("order-123", "TABLE", 10)

    allocation = allocate(line, [in_stock_batch, shipment_batch])

    assert allocation == in_stock_batch.reference


def test_raises_out_of_stock_exception_if_cannot_allocate():
    batch = Batch("batch", "TABLE", 10, eta=today)
    order1 = OrderLine("order1", "TABLE", 10)
    order2 = OrderLine("order1", "TABLE", 10)
    allocate(order1, [batch])

    with pytest.raises(OutOfStock, match="TABLE"):
        allocate(order2, [batch])


def test_deallocating_an_unallocated_line_raises_error():
    batch = Batch("batch-001", "TABLE", 20, eta=today)
    line = OrderLine("order-123", "TABLE", 2)

    with pytest.raises(LineNotAllocated):
        batch.deallocate(line)
