import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes.image_route import router
from routes.auth_route import router as auth_router
from routes.plan_route import router as plan_router
import models


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(title="Thumbnail generator API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)
app.include_router(plan_router)
app.include_router(auth_router)
