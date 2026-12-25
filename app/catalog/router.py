from fastapi import APIRouter

from app.auth.service import DB, Admin

from . import service
from .schemas import Edit, ProductData, ProductOut

router = APIRouter(prefix="/products", tags=["Каталог"])


@router.get("", response_model=list[ProductOut], summary="Посмотреть каталог")
def products(db: DB):
    return service.products(db)


@router.get(
    "/manage",
    response_model=list[ProductOut],
    summary="Все товары, включая скрытые · администратор",
)
def manage(db: DB, admin: Admin):
    return service.products(db, True)


@router.get("/{pid}", response_model=ProductOut, summary="Посмотреть товар")
def product(pid: int, db: DB):
    return service.get(db, pid)


@router.post(
    "",
    response_model=ProductOut,
    status_code=201,
    summary="Добавить товар · администратор",
)
def create(data: ProductData, db: DB, admin: Admin):
    return service.create(db, data)


@router.put(
    "/{pid}",
    response_model=ProductOut,
    summary="Обновить товар и остатки · администратор",
)
def edit(pid: int, data: Edit, db: DB, admin: Admin):
    return service.edit(db, pid, data)


@router.delete(
    "/{pid}", status_code=204, summary="Скрыть товар с витрины · администратор"
)
def archive(pid: int, db: DB, admin: Admin):
    service.archive(db, pid)
