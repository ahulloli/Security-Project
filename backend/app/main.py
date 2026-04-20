from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.database import init_db
from app.core.elasticsearch import init_es, close_es
from app.api.logs import router as logs_router
from app.api.alerts import router as alerts_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    await init_es()
    yield
    await close_es()


app = FastAPI(
    title="Security Event Detection & Response",
    description="Ingests security logs, detects threats, and drives automated response.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(logs_router)
app.include_router(alerts_router)


@app.get("/health")
async def health():
    return {"status": "ok"}
