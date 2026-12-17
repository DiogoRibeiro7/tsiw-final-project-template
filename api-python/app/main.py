"""Aplicação FastAPI. A especificação OpenAPI fica em /openapi.json e a documentação em /docs."""

from fastapi import FastAPI

from app.api.rotas import router

app = FastAPI(title="Projeto final TSIW", version="0.1.0")
app.include_router(router)
