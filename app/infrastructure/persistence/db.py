"""持久化/数据库模块：异步引擎与会话依赖。"""
from __future__ import annotations

from typing import AsyncIterator, Optional

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.config import settings


class Base(DeclarativeBase):
    """ORM 基类。

    所有实体模型继承该基类以获得 SQLAlchemy 的声明式能力。
    """


engine: Optional[AsyncEngine] = None
session_factory: Optional[async_sessionmaker[AsyncSession]] = None


def init_engine() -> Optional[AsyncEngine]:
    """初始化异步数据库引擎与会话工厂。

    当未配置 `DATABASE_URL` 时返回 `None`，以便系统可在无数据库模式下运行。
    """
    global engine, session_factory
    if settings.DATABASE_URL:
        engine = create_async_engine(settings.DATABASE_URL, echo=False, pool_pre_ping=True)
        session_factory = async_sessionmaker(engine, expire_on_commit=False)
    else:
        engine = None
        session_factory = None
    return engine

async def get_session_optional() -> AsyncIterator[Optional[AsyncSession]]:
    """提供可选的数据库会话依赖。

    未配置数据库时返回 `None`，否则返回异步会话实例。
    """
    if not session_factory:
        # yield None to allow pipeline to continue without DB
        yield None
        return
    async with session_factory() as session:
        yield session