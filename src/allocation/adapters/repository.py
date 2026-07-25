import abc
from typing import List

from sqlalchemy.orm import Session

from src.allocation.domain import model


class AbstractRepository(abc.ABC):
    @abc.abstractmethod
    def add(self, batch: model.Batch) -> None:
        raise NotImplementedError

    @abc.abstractmethod
    def get(self, reference: model.Reference) -> None:
        raise NotImplementedError

    @abc.abstractmethod
    def list(self) -> List[model.Batch]:
        raise NotImplementedError

    @abc.abstractmethod
    def commit(self):
        raise NotImplementedError

    @abc.abstractmethod
    def is_committed(self):
        raise NotImplementedError


class FakeRepository(AbstractRepository):
    @staticmethod
    def for_batch(ref, sku, qty, eta=None):
        return FakeRepository(
            [
                model.Batch(ref, sku, qty, eta),
            ]
        )

    def __init__(self, batches: List[model.Batch] = None):
        self._batches = set(batches or [])
        self.committed = False

    def add(self, batch: model.Batch) -> None:
        self._batches.add(batch)

    def get(self, reference: model.Reference) -> model.Batch:
        for b in self._batches:
            if b.reference == reference:
                return b
        raise KeyError(f"Batch {reference} not found")

    def list(self) -> List[model.Batch]:
        return list(self._batches)

    def commit(self):
        self.commit = True

    def is_committed(self):
        return self._committed


class SqlAlchemyRespository(AbstractRepository):
    def __init__(self, session: Session):
        self._session = session
        self._committed = False

    def add(self, batch: model.Batch) -> None:
        self._session.add(batch)

    def get(self, reference: model.Reference) -> model.Batch:
        batch = self._session.query(model.Batch).filter_by(reference=reference).first()
        if batch is None:
            raise model.BatchNotFound(f"Batch {reference} not found")
        return batch

    def list(self) -> List[model.Batch]:
        return self._session.query(model.Batch).all()

    def commit(self):
        self._session.commit()
        self._committed = True

    def is_committed(self):
        return self._committed
