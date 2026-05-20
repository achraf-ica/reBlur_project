"""
reBlur Notification Service — FastAPI application entry point.

Run with:
    uvicorn notifications.main:app --port 5001
"""

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from notifications.routers.alert import router as alert_router
from notifications.routers.queries import router as queries_router
from notifications.routers.registration import router as registration_router

logging.basicConfig(level=logging.INFO)

app = FastAPI(title="reBlur Notification Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(alert_router)
app.include_router(registration_router)
app.include_router(queries_router)


@app.get("/")
def root():
    """Health check."""
    return {"status": "reBlur notification service running"}
