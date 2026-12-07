# app/domain/entities/order_mp.py
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal

from app.domain.entities.product_mp import Product_mp
from app.domain.entities.user_mp import User_mp

ESTADO_PEDIDO_CHOICES_mp = ["pendiente", "confirmado", "enviado", "entregado", "cancelado"]


@dataclass
class OrderItem_mp:
    id: int | None
    order_id: int | None
    product_id: int
    quantity: int
    unit_price: Decimal
    product: Product_mp | None = None

    @property
    def subtotal(self) -> float:
        return float(self.unit_price) * self.quantity


@dataclass
class Order_mp:
    id: int | None
    user_id: int
    status: str = "pendiente"
    total: Decimal = Decimal("0")
    created_at: datetime | None = None
    updated_at: datetime | None = None
    user: User_mp | None = None
    items: list[OrderItem_mp] = field(default_factory=list)

    @property
    def num_items(self) -> int:
        return len(self.items)

    def recalculate_total(self) -> None:
        """Regla de negocio: el total SIEMPRE se deriva de los ítems,
        nunca se acepta un total enviado por el cliente."""
        self.total = sum((item.unit_price * item.quantity for item in self.items), Decimal("0"))

    def find_item_by_product(self, product_id: int) -> OrderItem_mp | None:
        return next((item for item in self.items if item.product_id == product_id), None)
