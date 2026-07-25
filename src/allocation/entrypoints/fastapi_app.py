import logging
from typing import Annotated, Optional
import datetime

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel
from starlette.responses import JSONResponse

from src.allocation.entrypoints.dependencies import get_repository
from src.allocation.adapters.repository import AbstractRepository
from src.allocation.domain import model
from src.allocation.service_layer import services

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Allocation Service",
    description="Inventory allocation service with DDD, event-driven architecture, and TDD",
    version="0.1.0",
)


class AllocateRequest(BaseModel):
    orderid: str
    sku: str
    qty: int


class AllocateResponse(BaseModel):
    batchref: str


class AddBatchRequest(BaseModel):
    ref: str
    sku: str
    qty: int
    eta: Optional[str]


class ErrorResponse(BaseModel):
    message: str


@app.exception_handler(model.OutOfStock)
async def out_of_stock_handler(request, exc):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"message": str(exc)},
    )


@app.exception_handler(services.InvalidSku)
async def invalid_sku_handler(request, exc):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"message": str(exc)},
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={"message": exc.detail},
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"message": "Validation error", "details": exc.errors()},
    )


@app.post(
    "/allocate", response_model=AllocateResponse, status_code=status.HTTP_201_CREATED
)
async def allocate_endpoint(
    request: AllocateRequest,
    repo: Annotated[AbstractRepository, Depends(get_repository)],
):
    batchref = services.allocate(request.orderid, request.sku, request.qty, repo)
    return AllocateResponse(batchref)


@app.post("/add", status_code=status.HTTP_201_CREATED)
async def add_batch(
    request: AddBatchRequest,
    repo: Annotated[AbstractRepository, Depends(get_repository)],
):
    eta = request.eta
    if eta is not None:
        eta = datetime.fromisoformat(eta).date()
    services.add_batch(request.ref, request.sku, request.qty, eta, repo)
