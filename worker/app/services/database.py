from sqlalchemy.orm.session import Session

import os

from sqlalchemy import URL, Engine, create_engine
from sqlalchemy.orm import sessionmaker


class Database:

    def __init__(self):
        url: URL = URL.create(
            "postgresql+psycopg",
            username=os.environ["POSTGRES_USER"],
            password=os.environ.get("POSTGRES_PASSWORD", ""),
            host=os.environ["POSTGRES_HOST"],
            port=int(os.environ.get("POSTGRES_PORT", "5432")),
            database=os.environ["POSTGRES_DB"],
        )
        self.engine: Engine = create_engine(url, pool_pre_ping=True)
        self.session: Session = sessionmaker[Session](self.engine)


_database = None


def get_database():

    global _database

    if _database is None:
        _database = Database()

    return _database