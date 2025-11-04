from contextlib import asynccontextmanager

from typing import Union
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI
from api.db.session import init_db
from api.events import router as events_router

@asynccontextmanager
async def lifespan(app:FastAPI):
    #before app start
    init_db()
    yield

app = FastAPI(lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_heaers=["*"],

)
app.include_router(events_router, prefix="/api/events")

@app.get("/")
def read_root():
    return {"Hello": "World beena"}


@app.get("/items/{item_id}")
def read_item(item_id: int, q: Union[str, None] = None):
    return {"item_id": item_id, "q": q}


@app.get("/healthz")
def read_api_health():
    return {"status": "ok"}