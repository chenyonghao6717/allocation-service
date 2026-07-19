from typing import Generator

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session, clear_mappers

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
