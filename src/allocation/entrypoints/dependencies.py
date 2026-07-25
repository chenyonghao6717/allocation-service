from typing import Generator

from fastapi import Depends
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session


from src.allocation.adapters.orm import metadata
from src.allocation.adapters.repository import SqlAlchemyRespository


def get_session() -> Generator[Session, None, None]:
    engine = create_engine("sqlite:///:memory:")
    metadata.create_all(engine)

    session_maker = sessionmaker(bind=engine)
    session = session_maker()

    try:
        yield session
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
        engine.dispose()


def get_repository(session: Session = Depends(get_session)) -> SqlAlchemyRespository:
    return SqlAlchemyRespository(session)
