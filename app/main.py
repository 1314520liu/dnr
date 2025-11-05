"""应用入口模块：初始化、路由聚合与启动钩子。"""
from __future__ import annotations

import logging
from typing import Any

from fastapi import FastAPI

from .config import settings
from app.infrastructure.persistence.db import init_engine
from app.logging_config import setup_logging
from app.interfaces.http.api import router as http_router


setup_logging(settings.LOG_LEVEL)
logger = logging.getLogger("app")

app = FastAPI(title=settings.APP_NAME, version=settings.VERSION)


@app.on_event("startup")
async def on_startup() -> None:
    """应用启动钩子。

    初始化数据库引擎，并打印提示信息（未配置数据库时给出警告）。
    """
    engine = init_engine()
    if engine:
        logger.info("Database engine initialized")
    else:
        logger.warning("Database not configured. Set DATABASE_URL to enable DB operations.")


app.include_router(http_router)