from sqlalchemy.orm import Session

from src.allocation.domain import model
from src.allocation.adapters.repository import AbstractRepository


class InvalidSku(Exception):
    pass


def is_valid_sku(sku, batches):
    return sku in {b.sku for b in batches}


def allocate(orderid: str, sku: str, qty: int, repo: AbstractRepository) -> str:
    batches = repo.list()
    if not is_valid_sku(sku, batches):
        raise model.BatchNotFound(f"No sku {sku} found")
    line = model.OrderLine(orderid, sku, qty)
    batchref = model.allocate(line, batches)
    repo.commit()
    return batchref
