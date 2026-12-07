# app/domain/entities/category_mp.py
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Category_mp:
    id: int | None
    nombre: str
    slug: str
    descripcion: str = ""
    es_activo: bool = True
    creado_en: datetime | None = None
