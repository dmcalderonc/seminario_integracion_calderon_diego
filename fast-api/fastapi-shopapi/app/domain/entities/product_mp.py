# app/domain/entities/product_mp.py
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from app.domain.entities.category_mp import Category_mp

TAX_RATE_mp = Decimal("0.15")


@dataclass
class Product_mp:
    id: int | None
    modelo: str
    precio: Decimal
    categoria_id: int
    descripcion: str = ""
    stock: int = 0
    es_activo: bool = True
    imagen: str | None = None
    categoria: Category_mp | None = None
    creado_en: datetime | None = None
    actualizado_en: datetime | None = None

    @property
    def precio_con_iva(self) -> float:
        """Regla de negocio: IVA del 15 % sobre el precio base."""
        return float(round(self.precio * (1 + TAX_RATE_mp), 2))

    @property
    def en_stock(self) -> bool:
        return self.stock > 0
