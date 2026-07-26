from typing import Generator
import time
from pathlib import Path
import uuid


import pytest
import requests
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session, clear_mappers
from sqlalchemy.exc import OperationalError
from tenacity import retry, stop_after_delay


from src.allocation import config
from src.allocation.adapters.orm import metadata, start_mappers


@pytest.fixture(scope="function")
def session() -> Generator[Session, None, None]:
    clear_mappers()

    engine = create_engine("sqlite:///:memory:")
    metadata.create_all(engine)
    start_mappers()

    session_maker = sessionmaker(bind=engine)
    session = session_maker()

    yield session

    # Clean up
    session.rollback()
    engine.dispose()
    clear_mappers()


@retry(stop=stop_after_delay(10))
def wait_for_webapp_to_come_up():
    return requests.get(config.get_api_url())


@pytest.fixture
def restart_api():
    (Path(__file__).parent / "../src/allocation/entrypoints/fastapi_app.py").touch()
    time.sleep(0.5)
    wait_for_webapp_to_come_up()


def random_suffix():
    """Generate a random 4-character suffix for identifiers."""
    return uuid.uuid4().hex[:4].upper()


def random_sku(name=""):
    """Generate a random SKU (Stock Keeping Unit) identifier.

    Args:
        name: Optional prefix for the SKU.

    Returns:
        A unique SKU string like "SKU-4F2A" or "other-7B1C".
    """
    prefix = name if name else "SKU"
    return f"{prefix}-{random_suffix()}"


def random_batchref(name=""):
    """Generate a random batch reference number.

    Args:
        name: Optional prefix for the batch reference.

    Returns:
        A unique batch reference like "BATCH-3D9E" or "import-8A5F".
    """
    prefix = name if name else "BATCH"
    return f"{prefix}-{random_suffix()}"


def random_orderid(name=""):
    """Generate a random order ID.

    Args:
        name: Optional prefix for the order ID.

    Returns:
        A unique order ID like "ORDER-6C4E" or "web-9B2D".
    """
    prefix = name if name else "ORDER"
    return f"{prefix}-{random_suffix()}"


def wait_for_sqlite_to_come_up(engine):
    deadline = time.time() + 10
    while time.time() < deadline:
        try:
            return engine.connect()
        except OperationalError:
            time.sleep(0.5)
    pytest.fail("Sqlite never came up")


@pytest.fixture(scope="session")
def sqlite_db():
    engine = create_engine("sqlite:///:memory:")
    wait_for_sqlite_to_come_up(engine)
    metadata.create_all(engine)
    return engine


@pytest.fixture
def sqlite_session(sqlite_db):
    start_mappers()
    yield sessionmaker(bind=sqlite_db)()
    clear_mappers()


@pytest.fixture
def add_stock(sqlite_session):
    batches_added = set()
    skus_added = set()

    def _add_stock(lines):
        for ref, sku, qty, eta in lines:
            sqlite_session.execute(
                "INSERT INTO batches (reference, sku, _purchased_quantity, eta)"
                " VALUES (:ref, :sku, :qty, :eta)",
                dict(ref=ref, sku=sku, qty=qty, eta=eta),
            )
            [[batch_id]] = sqlite_session.execute(
                "SELECT id FROM batches WHERE reference=:ref AND sku=:sku",
                dict(ref=ref, sku=sku),
            )
            batches_added.add(batch_id)
            skus_added.add(sku)
        sqlite_session.commit()

    yield _add_stock

    for batch_id in batches_added:
        sqlite_session.execute(
            "DELETE FROM allocations WHERE batch_id=:batch_id",
            dict(batch_id=batch_id),
        )
        sqlite_session.execute(
            "DELETE FROM batches WHERE id=:batch_id",
            dict(batch_id=batch_id),
        )
    for sku in skus_added:
        sqlite_session.execute(
            "DELETE FROM order_lines WHERE sku=:sku",
            dict(sku=sku),
        )
        sqlite_session.commit()


@pytest.fixture
def in_memory_db():
    engine = create_engine("sqlite:///:memory:")
    wait_for_sqlite_to_come_up(engine)
    metadata.create_all(engine)
    return engine


@pytest.fixture
def session_factory(in_memory_db):
    start_mappers()
    yield sessionmaker(bind=in_memory_db)
    clear_mappers()
