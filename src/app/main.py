from __future__ import annotations

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.app.database import init_db
from src.app.routes import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    db_path = os.environ.get("DATABASE_URL", "bookmarks.db")
    init_db(db_path)
    yield


app = FastAPI(title="Bookmark API", lifespan=lifespan)
app.include_router(router)


@app.get("/health")
def health():
    return {"status": "ok"}
