from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.database.db import init_db
from app.routers.items import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="WarehouseIS — API қойма жүйесі",
    description="Қоймадағы тауарларды, санаттарды, жеткізушілерді және қозғалыстарды басқару REST API.",
    version="2.0.0",
    lifespan=lifespan,
)

app.include_router(router)


@app.get("/", tags=["Жүйе"])
def home():
    return {
        "message": "WarehouseIS API жұмыс істеп тұр!",
        "project": "Warehouse Information System",
        "docs": "/docs",
    }


@app.get("/health", tags=["Жүйе"])
def health():
    return {"status": "ok"}
