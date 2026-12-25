"""Проверка изолированного магазина CI. Создаёт покупателя и один заказ."""

import json
import sys
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from uuid import uuid4

base = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"


def call(path, body=None, token=None):
    headers = {}
    if isinstance(body, dict):
        body = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = "Bearer " + token
    with urlopen(Request(base + path, data=body, headers=headers), timeout=10) as r:
        return json.load(r)


email = f"ci{uuid4().hex}@example.com"
password = uuid4().hex
call("/auth/register", {"email": email, "password": password})
token = call(
    "/auth/login", urlencode({"username": email, "password": password}).encode()
)["access_token"]
item = call("/products")[0]
body = {
    "request_id": str(uuid4()),
    "items": [
        {"product_id": item["id"], "size": next(iter(item["sizes"])), "quantity": 1}
    ],
}
order = call("/orders", body, token)
assert order["total"] == item["price"]
for _ in range(40):
    if call("/orders/" + str(order["id"]), token=token)["confirmation"]:
        print("OK: signup, login, checkout, Celery")
        break
    time.sleep(1)
else:
    raise RuntimeError("За 40 секунд подтверждение не появилось")
