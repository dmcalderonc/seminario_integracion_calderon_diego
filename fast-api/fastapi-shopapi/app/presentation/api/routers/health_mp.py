# app/presentation/api/routers/health_mp.py
from fastapi import APIRouter

router_mp = APIRouter(tags=["health"])


@router_mp.get("/health/")
def health_check_mp() -> dict[str, str]:
    """Endpoint de salud de la concesionaria — versión Venta de Motos."""
    return {"status": "ok", "version": "1.0-motos"}
