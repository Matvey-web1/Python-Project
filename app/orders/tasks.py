from celery import Celery
from sqlalchemy import select
from sqlalchemy.exc import OperationalError

from app.db import Session, redis_url
from app.models import Order

celery = Celery("besspredel", broker=redis_url)
celery.conf.update(
    task_ignore_result=True,
    broker_connection_retry_on_startup=True,
    broker_transport_options={"max_retries": 1, "socket_connect_timeout": 2},
    beat_schedule={"recover": {"task": "orders.recover", "schedule": 60.0}},
)


@celery.task(
    name="orders.confirm", autoretry_for=(OperationalError,), retry_backoff=True
)
def confirm(order_id):
    """Формируем подтверждение в личном кабинете один раз после фиксации заказа."""
    with Session.begin() as db:
        order = db.get(Order, order_id, with_for_update=True)
        if order and order.confirmation is None:
            count = sum(i.quantity for i in order.items)
            order.confirmation = (
                f"Заказ №{order.id} принят. Количество товаров — {count}. "
                f"Сумма — {order.total} ₽. Способ получения — самовывоз."
            )


@celery.task(name="orders.recover")
def recover():
    # Повторно ставим пропущенные задания, если брокер был недоступен при заказе.
    with Session() as db:
        ids = db.scalars(
            select(Order.id).where(Order.confirmation.is_(None)).limit(100)
        ).all()
    for order_id in ids:
        confirm.delay(order_id)
