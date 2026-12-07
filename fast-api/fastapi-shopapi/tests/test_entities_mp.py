# tests/test_entities_mp.py
from decimal import Decimal

from app.domain.entities.order_mp import OrderItem_mp, Order_mp
from app.domain.entities.product_mp import Product_mp


def test_product_price_with_tax_mp():
    product = Product_mp(id=1, modelo="Yamaha MT-03", precio=Decimal("10.00"), categoria_id=1)
    assert product.precio_con_iva == 11.5


def test_product_in_stock_mp():
    assert Product_mp(id=1, modelo="A", precio=Decimal("1"), categoria_id=1, stock=0).en_stock is False
    assert Product_mp(id=1, modelo="A", precio=Decimal("1"), categoria_id=1, stock=5).en_stock is True


def test_order_recalculate_total_sums_items_mp():
    order = Order_mp(id=1, user_id=1)
    order.items = [
        OrderItem_mp(id=1, order_id=1, product_id=1, quantity=2, unit_price=Decimal("10.00")),
        OrderItem_mp(id=2, order_id=1, product_id=2, quantity=1, unit_price=Decimal("5.50")),
    ]
    order.recalculate_total()
    assert order.total == Decimal("25.50")
    assert order.num_items == 2


def test_order_find_item_by_product_mp():
    order = Order_mp(id=1, user_id=1)
    item = OrderItem_mp(id=1, order_id=1, product_id=42, quantity=1, unit_price=Decimal("1"))
    order.items = [item]
    assert order.find_item_by_product(42) is item
    assert order.find_item_by_product(99) is None


def test_order_item_subtotal_mp():
    item = OrderItem_mp(id=1, order_id=1, product_id=1, quantity=3, unit_price=Decimal("4.00"))
    assert item.subtotal == 12.0
