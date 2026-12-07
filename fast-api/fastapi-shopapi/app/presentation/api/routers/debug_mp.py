# app/presentation/api/routers/debug_mp.py
from datetime import datetime, timezone

from fastapi import APIRouter

from app.presentation.api.schemas.user_mp import UserOut_mp

router_mp = APIRouter(tags=["debug"])


@router_mp.get("/_debug/users-sample/", response_model=UserOut_mp)
def users_sample_mp() -> UserOut_mp:
    return UserOut_mp(
        id=999,
        usuario="asesor_demo",
        email="demo@motoshopapi.test",
        nombre="Diego",
        apellido="Calderón",
        es_asesor=True,
        es_activo=True,
        fecha_registro=datetime.now(timezone.utc),
    )
