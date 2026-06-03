import os
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from src.settings.config import settings


def make_engine(db_path: str | None = None):
    path = db_path or settings.db_path
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    url = f"sqlite+aiosqlite:///{path}"
    return create_async_engine(url, echo=False)


def make_session_factory(db_path: str | None = None) -> async_sessionmaker[AsyncSession]:
    engine = make_engine(db_path)
    return async_sessionmaker(engine, expire_on_commit=False)
