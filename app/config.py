"""配置模块：集中管理应用配置项与默认值。"""
from __future__ import annotations

import os
from pathlib import Path
from typing import List, Optional


class Settings:
    """应用全局配置。

    包含服务名称与版本、外部文件服务地址与接口路径、下载目录与大小限制、
    HTTP 请求超时与重试次数、MySQL 数据库连接串、日志级别以及默认随机种子等。
    """
    APP_NAME: str = os.getenv("APP_NAME", "dnr-recommender")
    VERSION: str = os.getenv("APP_VERSION", "0.1.0")

    # External file service
    FILE_SERVICE_BASE_URL: str = os.getenv("FILE_SERVICE_BASE_URL", "http://localhost:8000")
    FILE_SERVICE_GETURL_PATH: str = os.getenv("FILE_SERVICE_GETURL_PATH", "/rest/file/geturl")

    # Downloads
    PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent
    FILE_DOWNLOAD_DIR: Path = Path(os.getenv("FILE_DOWNLOAD_DIR", str(PROJECT_ROOT / "var" / "tmp")))
    MAX_FILE_SIZE_MB: int = int(os.getenv("MAX_FILE_SIZE_MB", "30"))
    ALLOWED_FILE_EXTENSIONS: List[str] = os.getenv("ALLOWED_FILE_EXTENSIONS", ".pdf,.docx,.txt,.eml,.jpg,.png").split(",")

    # HTTP
    REQUEST_TIMEOUT_SECONDS: float = float(os.getenv("REQUEST_TIMEOUT_SECONDS", "20"))
    HTTP_RETRY_ATTEMPTS: int = int(os.getenv("HTTP_RETRY_ATTEMPTS", "2"))

    # Database (MySQL)
    # Example: mysql+aiomysql://user:password@host:3306/dbname
    DATABASE_URL: Optional[str] = os.getenv("DATABASE_URL")

    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    # Random
    RANDOM_SEED_DEFAULT: int = int(os.getenv("RANDOM_SEED_DEFAULT", "42"))


settings = Settings()

# Ensure directories exist
settings.FILE_DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)