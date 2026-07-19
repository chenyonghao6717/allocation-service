from sqlalchemy import text

import pytest
from sqlalchemy.orm import Session

from src.allocation.domain import model
from src.allocation.adapters import repository

# ----------------------------------------------------------------------
# Tests for FakeRepository
# ----------------------------------------------------------------------


def test_fake_repository_can_add_and_get():
    repo = repository.FakeRepository()
    batch = model.Batch("batch1", "TABLE", 100, eta=None)

    repo.add(batch)
    assert repo.get("batch1") == batch


def test_fake_repository_can_list_all():
    batch1 = model.Batch("batch1", "TABLE", 100, eta=None)
    batch2 = model.Batch("batch2", "CHAIR", 90, eta=None)

    repo = repository.FakeRepository([batch1, batch2])
    batches = repo.list()

    assert len(batches) == 2
    assert batch1 in batches
    assert batch2 in batches


def test_fake_repository_raises_key_error_on_missing_batch():
    repo = repository.FakeRepository()

    with pytest.raises(KeyError, match="unknown-batch"):
        repo.get("unknown-batch")


# ----------------------------------------------------------------------
# Tests for SqlAlchemyRepository
# ----------------------------------------------------------------------


def test_repository_can_save_a_batch(session: Session):
    batch = model.Batch("batch1", "TABLE", 100, eta=None)

    repo = repository.SqlAlchemyRespository(session)
    repo.add(batch)
    session.commit()

    rows = session.execute(
        text('SELECT reference, sku, _purchased_quantity, eta FROM "batches"')
    )
    assert rows.all() == [("batch1", "TABLE", 100, None)]


def test_repository_can_retrieve_a_batch_with_allocations(session: Session):
    order_id = "order1"
    batch_ref = "batch1"
    sku = "TABLE"
    stock = 100
    order_quantity = 10

    session.execute(
        text(
            "INSERT INTO order_lines (orderid, sku, qty) VALUES (:order_id, :sku, :order_quantity)",
        ).params(order_id=order_id, sku=sku, order_quantity=order_quantity),
    )
    [[orderline_id]] = session.execute(
        text(
            "SELECT id from order_lines WHERE orderid=:orderid AND sku=:sku",
        ).params(orderid=order_id, sku=sku)
    )

    session.execute(
        text(
            "INSERT INTO batches (reference, sku, _purchased_quantity, eta) VALUES (:batch_ref, :sku, :stock, NULL)",
        ).params(batch_ref=batch_ref, sku=sku, stock=stock)
    )
    [[batch_id]] = session.execute(
        text("SELECT id FROM batches WHERE reference=:ref").params(ref=batch_ref)
    )

    session.execute(
        text(
            "INSERT INTO allocations (orderline_id, batch_id) VALUES (:orderline_id, :batch_id)",
        ).params(orderline_id=orderline_id, batch_id=batch_id)
    )

    repo = repository.SqlAlchemyRespository(session)
    retrieved = repo.get(batch_ref)

    expected = model.Batch(batch_ref, sku, stock, eta=None)
    assert retrieved == expected  # Batch.__eq__ only compares reference
    assert retrieved.sku == expected.sku
    assert retrieved._purchased_quantity == expected._purchased_quantity
    assert retrieved._allocations == {model.OrderLine(order_id, sku, order_quantity)}


def test_repository_raises_error_on_get_for_missing_batch(session: Session):
    repo = repository.SqlAlchemyRespository(session)

    with pytest.raises(model.BatchNotFound):
        repo.get("unknown-batch")
