from fastapi import HTTPException
from sqlalchemy import select

from app.models import Product


def products(db, include_hidden=False):
    query = select(Product).order_by(Product.id)
    if not include_hidden:
        query = query.where(Product.active)
    return db.scalars(query).all()


def get(db, pid, editing=False):
    item = db.get(Product, pid, with_for_update=editing)
    if not item or (not editing and not item.active):
        raise HTTPException(404, "Товар не найден")
    return item


def create(db, data):
    product = Product(**data.model_dump())
    db.add(product)
    db.commit()
    return product


def edit(db, pid, data):
    product = get(db, pid, True)
    if product.version != data.version:
        raise HTTPException(409, "Остатки изменились. Обновите каталог и повторите.")
    for key, value in data.model_dump(exclude={"version"}).items():
        setattr(product, key, value)
    product.version += 1
    db.commit()
    return product


def archive(db, pid):
    product = get(db, pid, True)
    product.active = False
    product.version += 1
    db.commit()
