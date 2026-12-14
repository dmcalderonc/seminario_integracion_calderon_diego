# tests/test_repositories.py
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from app.domain.entities.category import Category
from app.domain.entities.order import Order, OrderItem
from app.domain.entities.password_reset_token import PasswordResetToken
from app.domain.entities.product import Product
from app.domain.entities.user import User
from app.domain.repositories.category_repository import CategoryFilters
from app.domain.repositories.order_repository import OrderFilters
from app.domain.repositories.product_repository import ProductFilters
from app.domain.repositories.user_repository import UserFilters
from app.infrastructure.persistence.category_repository_impl import SqlAlchemyCategoryRepository
from app.infrastructure.persistence.order_repository_impl import SqlAlchemyOrderRepository
from app.infrastructure.persistence.password_reset_repository_impl import (
    SqlAlchemyPasswordResetRepository,
)
from app.infrastructure.persistence.product_repository_impl import SqlAlchemyProductRepository
from app.infrastructure.persistence.token_blacklist_repository_impl import (
    SqlAlchemyTokenBlacklistRepository,
)
from app.infrastructure.persistence.user_repository_impl import SqlAlchemyUserRepository


def test_category_repository_crud_y_unicidad(db_session):
    repo = SqlAlchemyCategoryRepository(db_session)
    creada = repo.add(Category(id=None, name="Electrónica", slug="electronica"))
    assert creada.id is not None
    assert repo.exists_by_name("Electrónica") is True
    assert repo.exists_by_name("Electrónica", exclude_id=creada.id) is False
    page = repo.list(CategoryFilters(), page=1, page_size=10)
    assert page.total == 1


def test_product_repository_list_available(db_session):
    cat_repo = SqlAlchemyCategoryRepository(db_session)
    cat = cat_repo.add(Category(id=None, name="Hogar", slug="hogar"))

    prod_repo = SqlAlchemyProductRepository(db_session)
    disponible = prod_repo.add(
        Product(id=None, name="Lámpara", price=Decimal("20.00"), category_id=cat.id, stock=5)
    )
    prod_repo.add(
        Product(id=None, name="Agotado", price=Decimal("5.00"), category_id=cat.id, stock=0)
    )

    pagina = prod_repo.list_available(page=1, page_size=10)
    assert pagina.total == 1
    assert pagina.items[0].id == disponible.id

    todos = prod_repo.list(ProductFilters(), page=1, page_size=10)
    assert todos.total == 2
    assert prod_repo.count_active_by_category(cat.id) == 2


def test_user_repository_stats(db_session):
    repo = SqlAlchemyUserRepository(db_session)
    repo.add(
        User(
            id=None,
            username="ana",
            email="ana@test.com",
            hashed_password="x",
            date_joined=datetime.now(timezone.utc),
        )
    )
    repo.add(
        User(
            id=None,
            username="root",
            email="root@test.com",
            hashed_password="x",
            is_staff=True,
            date_joined=datetime.now(timezone.utc),
        )
    )
    stats = repo.get_stats()
    assert stats.total == 2
    assert stats.staff == 1
    assert repo.get_by_username("ana") is not None


def test_order_repository_add_item_y_recalcular_total(db_session):
    user_repo = SqlAlchemyUserRepository(db_session)
    user = user_repo.add(
        User(
            id=None,
            username="cliente",
            email="cliente@test.com",
            hashed_password="x",
            date_joined=datetime.now(timezone.utc),
        )
    )
    cat_repo = SqlAlchemyCategoryRepository(db_session)
    cat = cat_repo.add(Category(id=None, name="Ropa", slug="ropa"))
    prod_repo = SqlAlchemyProductRepository(db_session)
    producto = prod_repo.add(
        Product(id=None, name="Camisa", price=Decimal("15.00"), category_id=cat.id, stock=10)
    )

    order_repo = SqlAlchemyOrderRepository(db_session)
    orden = order_repo.add(Order(id=None, user_id=user.id))
    orden.items.append(
        OrderItem(id=None, order_id=orden.id, product_id=producto.id, quantity=2, unit_price=producto.price)
    )
    orden.recalculate_total()
    actualizada = order_repo.update(orden)

    assert actualizada.total == Decimal("30.00")
    assert actualizada.num_items == 1
    assert order_repo.count_by_user(user.id) == 1


def test_password_reset_repository_valido_y_usado(db_session):
    user_repo = SqlAlchemyUserRepository(db_session)
    user = user_repo.add(
        User(
            id=None,
            username="reset",
            email="reset@test.com",
            hashed_password="x",
            date_joined=datetime.now(timezone.utc),
        )
    )
    repo = SqlAlchemyPasswordResetRepository(db_session)
    ahora = datetime.now(timezone.utc)
    creado = repo.add(
        PasswordResetToken(
            id=None, user_id=user.id, token_hash="hash123", expires_at=ahora + timedelta(hours=1)
        )
    )
    assert repo.get_valid(user.id, "hash123", ahora) is not None
    creado.used_at = ahora
    repo.mark_used(creado)
    assert repo.get_valid(user.id, "hash123", ahora) is None


def test_token_blacklist_repository(db_session):
    repo = SqlAlchemyTokenBlacklistRepository(db_session)
    assert repo.exists("abc") is False
    repo.add("abc")
    assert repo.exists("abc") is True


def test_order_repository_paginacion_con_multiples_items(db_session):
    user_repo = SqlAlchemyUserRepository(db_session)
    user = user_repo.add(
        User(
            id=None,
            username="comprador",
            email="comprador@test.com",
            hashed_password="x",
            date_joined=datetime.now(timezone.utc),
        )
    )
    cat = SqlAlchemyCategoryRepository(db_session).add(
        Category(id=None, name="Tech", slug="tech")
    )
    prod_repo = SqlAlchemyProductRepository(db_session)
    p1 = prod_repo.add(
        Product(id=None, name="Mouse", price=Decimal("10.00"), category_id=cat.id, stock=10)
    )
    p2 = prod_repo.add(
        Product(id=None, name="Teclado", price=Decimal("25.00"), category_id=cat.id, stock=10)
    )

    order_repo = SqlAlchemyOrderRepository(db_session)
    for _ in range(2):
        orden = Order(
            id=None,
            user_id=user.id,
            items=[
                OrderItem(id=None, order_id=None, product_id=p1.id, quantity=1, unit_price=p1.price),
                OrderItem(id=None, order_id=None, product_id=p2.id, quantity=2, unit_price=p2.price),
            ],
        )
        orden.recalculate_total()
        order_repo.add(orden)

    db_session.expire_all()

    pagina1 = order_repo.list(OrderFilters(), page=1, page_size=1)
    pagina2 = order_repo.list(OrderFilters(), page=2, page_size=1)

    assert pagina1.total == 2
    assert len(pagina1.items) == 1
    assert len(pagina1.items[0].items) == 2
    assert len(pagina2.items) == 1
    assert len(pagina2.items[0].items) == 2
    assert pagina1.items[0].id != pagina2.items[0].id


def test_user_repository_ordenamiento_descendente(db_session):
    repo = SqlAlchemyUserRepository(db_session)
    for nombre in ("ana", "zoe"):
        repo.add(
            User(
                id=None,
                username=nombre,
                email=f"{nombre}@test.com",
                hashed_password="x",
                date_joined=datetime.now(timezone.utc),
            )
        )
    pagina = repo.list(UserFilters(ordering="-username"), page=1, page_size=10)
    assert [u.username for u in pagina.items] == ["zoe", "ana"]