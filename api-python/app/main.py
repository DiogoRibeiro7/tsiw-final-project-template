"""FastAPI application. The OpenAPI specification is at /openapi.json and the docs at /docs."""

from fastapi import FastAPI

from app.api.routes import router

app = FastAPI(title="TSIW final project", version="0.1.0")
app.include_router(router)
