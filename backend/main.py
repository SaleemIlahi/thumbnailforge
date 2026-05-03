import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from core.database import create_table
from fastapi.middleware.cors import CORSMiddleware
from routes.image_route import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_table()
    yield


app = FastAPI(title="Thumbnail generator API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    # all_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)
