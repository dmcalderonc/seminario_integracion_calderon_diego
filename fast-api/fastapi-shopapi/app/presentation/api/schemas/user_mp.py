# app/presentation/api/schemas/user_mp.py
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class UserOut_mp(BaseModel):
    id: int
    usuario: str
    email: str
    nombre: str
    apellido: str
    es_asesor: bool
    es_activo: bool
    fecha_registro: datetime

    model_config = ConfigDict(from_attributes=True)
