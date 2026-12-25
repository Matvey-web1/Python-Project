"""Создать администратора из терминала сервера без публичного API."""

from getpass import getpass

from sqlalchemy import select

from app.auth.schemas import Register
from app.auth.service import hasher
from app.db import Session
from app.models import User

if __name__ == "__main__":
    email = input("Почта нового администратора: ").strip().lower()
    password = getpass("Новый пароль (12–128 знаков): ")
    if len(password) < 12:
        raise SystemExit("Пароль слишком короткий.")
    if password != getpass("Повторите пароль: "):
        raise SystemExit("Пароли не совпадают.")
    try:
        data = Register(email=email, password=password)
    except ValueError:
        raise SystemExit("Проверьте почту и длину пароля.") from None
    with Session.begin() as db:
        if db.scalar(select(User.id).filter_by(email=data.email)):
            raise SystemExit(
                "Почта занята. Используйте адрес, который ещё не зарегистрирован."
            )
        db.add(
            User(email=data.email, password_hash=hasher.hash(password), role="admin")
        )
    print("Аккаунт администратора создан.")
