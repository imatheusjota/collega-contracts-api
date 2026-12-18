"""Aplicação FastAPI pública baseada em contratos e Ports & Adapters."""

from dataclasses import dataclass
from typing import Optional
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from ..adapters import DemoClassifierAdapter, DemoReconcilerAdapter
from ..contracts import ClassifierPort, ReconcilerPort
from .routes_classification import router as router_classification
from .routes_reconcile import router as router_reconcile
from .schemas import HealthResponse


@dataclass
class ServiceContainer:
    """Container de injeção para desacoplar a API pública do motor privado."""

    reconciler: ReconcilerPort
    classifier: ClassifierPort
    engine_mode: str = "demo_stub"
    private_intelligence_attached: bool = False


_container: Optional[ServiceContainer] = None


def get_container() -> ServiceContainer:
    global _container
    if _container is None:
        _container = ServiceContainer(
            reconciler=DemoReconcilerAdapter(),
            classifier=DemoClassifierAdapter(),
            engine_mode="demo_stub",
            private_intelligence_attached=False,
        )
    return _container


def create_app(container: Optional[ServiceContainer] = None) -> FastAPI:
    """Factory da aplicação FastAPI (permite injetar adaptadores privados)."""
    global _container
    if container is not None:
        _container = container

    application = FastAPI(
        title="Collega Contracts API — Conciliação Bancária & AgilizaSUAS",
        description=(
            "Camada pública de contratos de domínio, Ports & Adapters e API REST "
            "para conciliação bancária municipal e classificação de despesas do FMAS/SUAS."
        ),
        version="1.0.0",
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @application.get("/health", response_model=HealthResponse, tags=["Sistema"])
    def healthcheck() -> HealthResponse:
        c = get_container()
        return HealthResponse(
            engine_mode=c.engine_mode,
            private_intelligence_attached=c.private_intelligence_attached,
        )

    application.include_router(router_reconcile)
    application.include_router(router_classification)
    return application


app = create_app()
