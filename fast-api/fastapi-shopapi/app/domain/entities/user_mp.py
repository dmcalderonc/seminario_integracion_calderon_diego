# app/domain/entities/user_mp.py
from dataclasses import dataclass
from datetime import datetime


@dataclass
class User_mp:
    """Entidad de dominio. No sabe nada de SQLAlchemy, Pydantic ni de dónde
    se sirven los archivos de media — eso es un detalle de infraestructura
    (ver `app/presentation/api/mappers.py`), no una regla de negocio.
    """

    id: int | None
    usuario: str
    email: str
    password_hash: str
    nombre: str = ""
    apellido: str = ""
    es_asesor: bool = False
    es_activo: bool = True
    fecha_registro: datetime | None = None
    avatar: str | None = None
