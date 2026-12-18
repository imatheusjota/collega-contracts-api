"""Camada REST FastAPI construída exclusivamente sobre os contratos e Ports."""

from .app import app, create_app

__all__ = ["app", "create_app"]
