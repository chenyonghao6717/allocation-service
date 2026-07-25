"""
Compared with declarative style, imperative code used here is more verbose, but it also
reverses the dependency. Instead of defining models by using SqlAlchemy, SqlAlchemy tables
can be defined by using models. So domain models are decoupled from repositories and stays
pure.
"""

from sqlalchemy import Table, Column, Integer, String, MetaData, Date, ForeignKey
from sqlalchemy.orm import registry, relationship

from src.allocation.domain import model

metadata = MetaData()

order_lines = Table(
    "order_lines",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("orderid", String(255), nullable=False),
    Column("sku", String(255), nullable=False),
    Column("qty", Integer, nullable=False),
)

batches = Table(
    "batches",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("reference", String(255), unique=True),
    Column("sku", String(255), nullable=False),
    Column("_purchased_quantity", Integer, nullable=False),
    Column("eta", Date, nullable=True),
)

allocations = Table(
    "allocations",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("orderline_id", ForeignKey("order_lines.id"), nullable=False),
    Column("batch_id", ForeignKey("batches.id"), nullable=False),
)


mapper_registry = registry()


def start_mappers():
    mapper_registry.map_imperatively(model.OrderLine, order_lines)

    mapper_registry.map_imperatively(
        model.Batch,
        batches,
        properties={
            "_allocations": relationship(
                model.OrderLine,
                secondary=allocations,
                collection_class=set,
            )
        },
    )
