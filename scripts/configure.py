"""Однократная локальная настройка перед первым стартом."""

import os
import re
import secrets
from getpass import getpass
from pathlib import Path

path = Path(__file__).resolve().parents[1] / ".env"
if path.exists():
    raise SystemExit("Файл .env уже есть. Измените его вручную, сохранив секреты.")
email = input("Почта администратора: ").strip().lower()
if not re.fullmatch(r"[a-z0-9._+-]+@[a-z0-9.-]+\.[a-z]{2,}", email):
    raise SystemExit("Введите почту в формате name@example.com")
pw = getpass("Пароль администратора (12–128 знаков): ")
if not 12 <= len(pw) <= 128 or any(c in pw for c in "'\\\r\n"):
    raise SystemExit(
        "Проверьте длину пароля. Исключите апостроф и обратную косую черту."
    )
domain = input(
    "Домен VPS без https:// (для локального запуска нажмите Enter): "
).strip()
if domain and not re.fullmatch(r"[a-z0-9.-]+\.[a-z]{2,}", domain):
    raise SystemExit("Нужен домен без пути и номера порта")
with os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "w") as f:
    print("POSTGRES_PASSWORD=" + secrets.token_hex(24), file=f)
    print("JWT_SECRET=" + secrets.token_hex(48), file=f)
    print("ADMIN_EMAIL=" + email, file=f)
    print("ADMIN_PASSWORD='" + pw + "'", file=f)
    if domain:
        print("DOMAIN=" + domain, file=f)
print("Создан .env. Не публикуйте его.")
