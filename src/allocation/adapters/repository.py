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


class FakeRepository(AbstractRepository):
    def __init__(self, batches: List[model.Batch] = None):
        self._batches = set(batches or [])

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
        """
        Do nothing
        """
        pass


class SqlAlchemyRespository(AbstractRepository):
    def __init__(self, session: Session):
        self._session = session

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
