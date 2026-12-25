import os

from redis import Redis
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

url = os.environ["DATABASE_URL"]
if url.startswith(("postgres://", "postgresql://")):
    url = "postgresql+psycopg://" + url.split("://", 1)[1]
engine = create_engine(url, pool_pre_ping=True)
Session = sessionmaker(engine, expire_on_commit=False)
redis_url = os.environ["REDIS_URL"]
cache = Redis.from_url(redis_url, socket_connect_timeout=3, socket_timeout=3)


def get_db():
    with Session() as db:
        yield db
