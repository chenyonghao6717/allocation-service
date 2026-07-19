Learning Session Summary – Allocation Service (Chapters 1 & 2)
Project Context
We are building an Inventory & Order Allocation Service in Python, following the book Architecture Patterns with Python (Cosmic Python). The goal is to learn DDD, TDD, and event‑driven architecture by producing a portfolio‑grade project.

Current Status: We have completed the full domain model from Chapter 1, including all tests, custom types, domain exceptions, and a domain service. We are about to start Chapter 2 (Repository Pattern).

Project Setup
Directory Structure
text
allocation-service/
├── src/
│ └── allocation/
│ ├── domain/
│ │ └── model.py # Domain model (Chapter 1 – complete)
│ ├── adapters/ # Repository, ORM, etc. (Chapter 2 – to be implemented)
│ └── service_layer/ # Service layer (Chapter 4 – later)
├── tests/
│ ├── test_batches.py # Full test suite for domain model
│ └── conftest.py # Pytest fixtures (shared)
├── README.md
├── pyproject.toml # Project metadata and dependencies
├── allocation_service.egg-info/ # Created by pip install -e .
└── .git/
Dependencies (installed via pip install -e ".[dev]")
Flask, SQLAlchemy, Redis, python‑dotenv

Pytest, pytest‑cov, black, ruff, mypy, pre‑commit

Domain Model (Chapter 1 – Complete)
File: src/allocation/domain/model.py
Concepts implemented:

Custom Types (aliases):

OrderReference = str

ProductReference = str

Quantity = int

Value Object: OrderLine

Immutable (@dataclass(frozen=True))

Attributes: orderid, sku, qty

Equality based on all attributes (value equality)

Domain Exception: OutOfStock

Raised by the domain service when no batch can allocate a line

Entity: Batch

Identity: reference (used in **eq** and **hash**)

State: sku, \_purchased_quantity, eta, \_allocations (set of OrderLine)

Methods:

allocate(line) – adds line if can_allocate() is true

deallocate(line) – removes line if present

can_allocate(line) – checks SKU match and available_quantity >= line.qty

allocated_quantity – property summing allocated quantities

available_quantity – property: \_purchased_quantity - allocated_quantity

Comparisons: @functools.total_ordering with **eq** and **gt** (or **lt**)

Ordering rule: in‑stock (eta is None) comes first, then earliest eta

Domain Service: allocate(line, batches) -> str

Sorts batches (in‑stock first, then earliest ETA)

Allocates the line to the first batch that can handle it

Returns the batch reference

Raises OutOfStock if no batch can allocate

File: tests/test_batches.py
Test coverage (12 tests):

Batch allocation (basic and edge cases)

can_allocate() conditions (SKU mismatch, insufficient quantity, exact match)

Deallocation (only removes previously allocated lines)

Idempotency (multiple allocations of same line don't double‑subtract)

Domain service:

Prefers in‑stock batches over future shipments

Prefers earliest ETA among future shipments

Returns the allocated batch reference

Raises OutOfStock when no batch can allocate

All tests pass.

Design Principles Covered (From the Introduction)
Layered Architecture vs. Big Ball of Mud
Why business logic needs to be separated from infrastructure.

Dependency Inversion Principle (DIP)
High‑level modules (domain) should not depend on low‑level modules (database). Both should depend on abstractions.

Entities vs. Value Objects
Entities have identity (Batch). Value objects are defined by their attributes (OrderLine).

Domain Services
Operations that don't naturally belong to a single entity or value object.

Ubiquitous Language
Using business‑aligned terms (Batch, OrderLine, allocate) in code.

What We Have Not Yet Covered
Repository pattern (Chapter 2) – next step

Classical ORM mapping (SQLAlchemy)

Service Layer pattern (Chapter 4)

Unit of Work (Chapter 6)

Event‑driven architecture (Part 2)

How to Continue in a New Session
If you open a new chat, paste this entire summary and say:

"We have completed Chapter 1. Please continue with Chapter 2 (Repository pattern). Do not give me the code – only the behavior specification and tests. I will write the implementation."

The assistant will pick up from that exact point.

Current Commit (Reference)
If your repo has been committed, the latest commit message is:

text
Chapter 1: full domain model with tests passing (including total_ordering)
Next Step: Chapter 2 – Repository Pattern
Once you confirm that this summary is correct, we will begin Chapter 2. I will:

Give you the design briefing for the Repository pattern.

Provide the test suite for a SQLAlchemy‑based repository.

Ask you to implement the repository and the ORM mapping.

Then we will refactor together.
