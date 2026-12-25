from fastapi import APIRouter

from app.auth.service import DB, Admin, Customer

from . import service
from .schemas import Checkout, OrderOut, Status

router = APIRouter(prefix="/orders", tags=["Заказы"])


@router.post(
    "",
    response_model=OrderOut,
    status_code=201,
    summary="Оформить заказ с самовывозом",
    description="Передайте уникальный UUID в request_id. При повторе запроса используйте тот же ключ. Стоимость вычисляет сервер. Подтверждение готовит Celery.",
)
def create(data: Checkout, db: DB, user: Customer):
    return service.checkout(db, user, data)


@router.get("", response_model=list[OrderOut], summary="Посмотреть свои заказы")
def mine(db: DB, user: Customer):
    return service.list_orders(db, user.id)


@router.get(
    "/manage", response_model=list[OrderOut], summary="Все заказы · администратор"
)
def all_orders(db: DB, admin: Admin):
    return service.list_orders(db)


@router.get(
    "/{oid}", response_model=OrderOut, summary="Получить заказ с подтверждением"
)
def detail(oid: int, db: DB, user: Customer):
    return service.read(db, oid, user)


@router.patch(
    "/{oid}", response_model=OrderOut, summary="Изменить статус · администратор"
)
def status(oid: int, data: Status, db: DB, admin: Admin):
    return service.change_status(db, oid, data.status)
