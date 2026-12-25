import logging

from fastapi import HTTPException
from kombu.exceptions import OperationalError
from redis.exceptions import RedisError
from sqlalchemy import select

from app.models import Item, Order, Product, User

from .tasks import confirm


def list_orders(db, user_id=None):
    query = select(Order).order_by(Order.id.desc())
    if user_id is not None:
        query = query.where(Order.user_id == user_id)
    return db.scalars(query).all()


def read(db, oid, user):
    order = db.get(Order, oid)
    if not order or (order.user_id != user.id and user.role != "admin"):
        raise HTTPException(404, "Заказ не найден")
    return order


def lock_products(db, lines):
    ids = {line.product_id for line in lines}
    query = (
        select(Product)
        .where(Product.id.in_(ids))
        .order_by(Product.id)
        .with_for_update()
    )
    return {p.id: p for p in db.scalars(query)}


def checkout(db, user, data):
    # Два запроса одного покупателя с одним ключом создают только один заказ.
    db.execute(select(User.id).where(User.id == user.id).with_for_update())
    key = str(data.request_id)
    existing = db.scalar(select(Order).filter_by(user_id=user.id, request_id=key))
    if existing:
        return existing
    products = lock_products(db, data.items)
    order = Order(user_id=user.id, request_id=key, total=0)
    for line in data.items:
        product = products.get(line.product_id)
        if not product or not product.active:
            raise HTTPException(409, "Товар больше не продаётся")
        stock = product.sizes.get(line.size, 0)
        if stock < line.quantity:
            raise HTTPException(
                409, f"{product.name}, {line.size} — доступно {stock} шт."
            )
        product.sizes = {**product.sizes, line.size: stock - line.quantity}
        product.version += 1
        order.items.append(
            Item(
                **line.model_dump(),
                name=product.name,
                image=product.image,
                price=product.price,
            )
        )
        order.total += product.price * line.quantity
    db.add(order)
    db.commit()
    try:
        confirm.delay(order.id)
    except (OperationalError, RedisError, OSError):
        logging.exception("Отложена отправка подтверждения заказа %s", order.id)
    return order


def change_status(db, oid, status):
    order = db.get(Order, oid, with_for_update=True)
    if not order:
        raise HTTPException(404, "Заказ не найден")
    allowed = {"new": {"ready", "cancelled"}, "ready": {"completed", "cancelled"}}
    if status not in allowed.get(order.status, set()):
        raise HTTPException(409, "Этот переход статуса недоступен")
    if status == "cancelled":
        products = lock_products(db, order.items)
        for i in order.items:
            p = products[i.product_id]
            p.sizes = {**p.sizes, i.size: p.sizes.get(i.size, 0) + i.quantity}
            p.version += 1
    order.status = status
    db.commit()
    return order
