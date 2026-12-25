import os

from sqlalchemy import select

from app.auth.schemas import Register
from app.auth.service import hasher
from app.db import Session
from app.models import Product, User

rows = [
    (
        "Кепка Core",
        "Чёрный",
        2990,
        "Головные уборы",
        "Плотный хлопок с эффектом стирки. Изогнутый козырёк, вышивка и регулируемая застёжка.",
    ),
    (
        "Футболка Offset",
        "Белый",
        3490,
        "Одежда",
        "Свободный крой со спущенным плечом. Плотный хлопковый трикотаж и контрастный принт.",
    ),
    (
        "Очки Narrow",
        "Чёрный",
        2490,
        "Очки",
        "Узкая глянцевая оправа и затемнённые линзы. Имиджевый аксессуар без диоптрий.",
    ),
    (
        "Шапка Signal",
        "Красный",
        2190,
        "Головные уборы",
        "Объёмная вязка в рубчик, широкий отворот и тканая бирка. Мягкая смесовая пряжа.",
    ),
    (
        "Бомбер Garage",
        "Графит",
        10990,
        "Одежда",
        "Укороченный силуэт, объёмный рукав и два боковых кармана. Плотный хлопок на подкладке.",
    ),
    (
        "Панама Orbit",
        "Графит",
        2790,
        "Головные уборы",
        "Мягкая форма и простроченные поля. Хлопковая саржа с контрастной вышивкой.",
    ),
    (
        "Худи Static",
        "Серый",
        6490,
        "Одежда",
        "Свободный силуэт, двойной капюшон и карман кенгуру. Хлопковый футер с начёсом.",
    ),
    (
        "Кепка Star",
        "Молочный",
        2990,
        "Головные уборы",
        "Вышитая звезда, металлическая пряжка и мягкий хлопок. Посадка регулируется.",
    ),
    (
        "Футболка Mono",
        "Бордовый",
        3290,
        "Одежда",
        "Небольшой принт на груди, широкая горловина и расслабленный крой. Хлопок.",
    ),
]


def seed():
    with Session.begin() as db:
        if not db.scalar(select(Product.id).limit(1)):
            for idx, (name, color, price, category, desc) in enumerate(rows):
                sizes = (
                    {"XS": 2, "S": 5, "M": 7, "L": 4, "XL": 2}
                    if category == "Одежда"
                    else {"ONE SIZE": 12}
                )
                db.add(
                    Product(
                        name=name,
                        color=color,
                        price=price,
                        sizes=sizes,
                        image=f"p{idx}",
                        category=category,
                        description=desc,
                    )
                )
        if os.getenv("ADMIN_EMAIL") or os.getenv("ADMIN_PASSWORD"):
            data = Register(
                email=os.environ["ADMIN_EMAIL"], password=os.environ["ADMIN_PASSWORD"]
            )
            email = data.email.lower()
            existing = db.scalar(select(User).where(User.email == email))
            if existing and existing.role != "admin":
                raise RuntimeError(
                    "Почта занята покупателем. Задайте другую почту администратора."
                )
            if not existing:
                db.add(
                    User(
                        email=email,
                        password_hash=hasher.hash(data.password),
                        role="admin",
                    )
                )


if __name__ == "__main__":
    seed()
