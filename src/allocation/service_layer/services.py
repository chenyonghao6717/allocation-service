from typing import Optional
from datetime import date

from src.allocation.domain import model
from src.allocation.adapters.repository import AbstractRepository


class InvalidSku(Exception):
    pass


def is_valid_sku(sku, batches):
    return sku in {b.sku for b in batches}


def add_batch(
    ref: str, sku: str, qty: str, eta: Optional[date], repo: AbstractRepository
) -> None:
    repo.add(model.Batch(ref, sku, qty, eta))
    repo.commit()


def allocate(orderid: str, sku: str, qty: int, repo: AbstractRepository) -> str:
    batches = repo.list()
    if not is_valid_sku(sku, batches):
        raise InvalidSku(f"Invalid sku {sku}")
    line = model.OrderLine(orderid, sku, qty)
    batchref = model.allocate(line, batches)
    repo.commit()
    return batchref
