from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm

from . import schemas, service

router = APIRouter(prefix="/auth", tags=["Аккаунт"])


@router.post(
    "/register",
    response_model=schemas.Profile,
    status_code=201,
    summary="Создать аккаунт покупателя",
)
def register(data: schemas.Register, db: service.DB):
    return service.register(db, data)


@router.post(
    "/login",
    response_model=schemas.Token,
    dependencies=[Depends(service.limit_login)],
    summary="Войти по почте и паролю",
    description="В поле username укажите email. Лимит 10 попыток в минуту на IP.",
)
def login(form: Annotated[OAuth2PasswordRequestForm, Depends()], db: service.DB):
    return service.login(db, form.username, form.password)


@router.get("/me", response_model=schemas.Profile, summary="Посмотреть свой профиль")
def me(user: service.Customer):
    return user
