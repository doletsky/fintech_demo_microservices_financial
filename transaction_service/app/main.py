from contextlib import asynccontextmanager
import structlog

from fastapi import FastAPI

from app.database import engine, Base
from app.routers import transactions, paypal

structlog.configure(
    processors=[
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer(),
    ],
    wrapper_class=structlog.stdlib.BoundLogger,
    logger_factory=structlog.stdlib.LoggerFactory(),
)

logger = structlog.get_logger("main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("transaction_service_starting")
    Base.metadata.create_all(bind=engine)
    logger.info("database_tables_created")
    yield
    logger.info("transaction_service_stopping")


app = FastAPI(
    title="Transaction Service",
    description="Microservice for financial transactions with mock PayPal",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(transactions.router)
app.include_router(paypal.router)


@app.get("/health")
def health():
    return {"status": "ok", "service": "transaction_service"}
