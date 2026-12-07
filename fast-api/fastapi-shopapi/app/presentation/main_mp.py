# app/presentation/main_mp.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.infrastructure.config_mp import settings_mp
from app.presentation.api.routers import debug_mp, health_mp

app_mp = FastAPI(
    title="ShopAPI · Venta de Motos (FastAPI edition)",
    description=(
        "Concesionaria de motos contratada por el catálogo original "
        "ShopAPI (Django + DRF). Consumida por apps React Native, "
        "Flutter y Kotlin sin modificaciones del lado del cliente. "
        "Implementada con Clean Architecture (Uncle Bob): domain → "
        "application → infrastructure/presentation, con la regla de "
        "dependencia apuntando siempre hacia adentro."
    ),
    version="1.0.0",
    contact={"name": "Equipo ShopAPI", "email": "soporte@motoshopapi.dev"},
)

app_mp.add_middleware(
    CORSMiddleware,
    allow_origins=settings_mp.cors_allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app_mp.include_router(health_mp.router_mp, prefix="/api")
app_mp.include_router(debug_mp.router_mp, prefix="/api")

settings_mp.MEDIA_ROOT.mkdir(parents=True, exist_ok=True)
app_mp.mount(settings_mp.MEDIA_URL, StaticFiles(directory=settings_mp.MEDIA_ROOT), name="media")
