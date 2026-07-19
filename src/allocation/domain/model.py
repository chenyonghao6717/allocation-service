import functools
from dataclasses import dataclass
from datetime import date
from typing import List, Optional, Set, NewType

Quantity = NewType("Quantity", int)
Sku = NewType("Sku", str)
Reference = NewType("Reference", str)


class DomainError(Exception):
    pass


class OutOfStock(DomainError):
    pass


class LineNotAllocated(DomainError):
    pass


class BatchNotFound(DomainError):
    pass


@dataclass(eq=True, frozen=False)
class OrderLine:
    orderid: str
    sku: str
    qty: int

    def __hash__(self):
        return hash((self.orderid, self.sku, self.qty))


@functools.total_ordering
class Batch:
    def __init__(self, ref: str, sku: str, qty: int, eta: Optional[date]):
        self.reference = ref
        self.sku = sku
        # None means already in stock.
        self.eta = eta
        self._purchased_quantity = qty
        self._allocations: Set[OrderLine] = set()

    def allocate(self, line: OrderLine):
        if self.can_allocate(line):
            self._allocations.add(line)

    def deallocate(self, line: OrderLine):
        if line not in self._allocations:
            raise LineNotAllocated(
                f"Order line {line.orderid} is not in the allocations of batch: {self.reference}"
            )
        self._allocations.discard(line)

    def can_allocate(self, line: OrderLine) -> bool:
        return line.sku == self.sku and line.qty <= self.available_quantity

    @property
    def available_quantity(self) -> int:
        return self._purchased_quantity - self.allocated_quantity

    @property
    def allocated_quantity(self) -> int:
        return sum(line.qty for line in self._allocations)

    def __eq__(self, other):
        if not isinstance(other, Batch):
            return False
        return other.reference == self.reference

    def __hash__(self):
        return hash(self.reference)

    def __lt__(self, other):
        if self.eta is None:
            return True
        if other.eta is None:
            return False
        return self.eta < other.eta


def allocate(line: OrderLine, batches: List[Batch]) -> Reference:
    try:
        batch = next(b for b in sorted(batches) if b.can_allocate(line))
        batch.allocate(line)
        return batch.reference
    except StopIteration:
        raise OutOfStock(f"Out of stock for sku: {line.sku}")
