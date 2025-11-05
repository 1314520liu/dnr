"""外部文件服务客户端：geturl 调用与文件下载。"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

import httpx

from app.config import settings
from app.logging_config import get_logger
from app.utils.exceptions import DownloadError, ExternalServiceError


async def get_file_url(
    *,
    docid: str,
    request_sign: str = "",
    request_source: str = "api",
    trace_id: str,
) -> str:
    """调用外部文件服务获取下载URL。

    请求 `/rest/file/geturl` 接口，并将相对路径转换为完整URL。
    失败时抛出 `ExternalServiceError`。
    """
    logger = get_logger("file_service.get_url", trace_id)
    url = settings.FILE_SERVICE_BASE_URL.rstrip("/") + settings.FILE_SERVICE_GETURL_PATH
    import time
    payload = {
        "request_sign": request_sign,
        "docid": docid,
        "request_time": int(time.time()),
        "request_source": request_source,
    }
    try:
        async with httpx.AsyncClient(timeout=settings.REQUEST_TIMEOUT_SECONDS) as client:
            resp = await client.post(url, json=payload)
        logger.info(f"geturl status={resp.status_code}")
        if resp.status_code != 200:
            raise ExternalServiceError(
                f"geturl http {resp.status_code}", details={"response_text": resp.text}
            )
        data = resp.json()
        if str(data.get("code")) != "200" or not data.get("url"):
            raise ExternalServiceError("geturl failed", details=data)
        file_url = data["url"]
        if file_url.startswith("/"):
            file_url = settings.FILE_SERVICE_BASE_URL.rstrip("/") + file_url
        return file_url
    except ExternalServiceError:
        raise
    except Exception as e:  # noqa: BLE001
        logger.exception("geturl exception")
        raise ExternalServiceError("geturl exception", details={"error": str(e)})


async def download_file(*, file_url: str, trace_id: str) -> Path:
    """下载文件到本地临时目录。

    校验文件扩展名与大小限制，失败时抛出 `DownloadError` 并清理临时文件。
    """
    logger = get_logger("file_service.download", trace_id)
    ext = file_url.split("?")[0].split(".")[-1].lower()
    if settings.ALLOWED_FILE_EXTENSIONS and (f".{ext}" not in settings.ALLOWED_FILE_EXTENSIONS):
        raise DownloadError(f"file type .{ext} not allowed")

    dest_dir: Path = settings.FILE_DOWNLOAD_DIR
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_path = dest_dir / f"download_{os.getpid()}_{abs(hash(file_url))}.{ext}"

    try:
        async with httpx.AsyncClient(timeout=settings.REQUEST_TIMEOUT_SECONDS) as client:
            async with client.stream("GET", file_url) as resp:
                if resp.status_code != 200:
                    raise DownloadError(f"download http {resp.status_code}")
                total = 0
                with dest_path.open("wb") as f:
                    async for chunk in resp.aiter_bytes():
                        f.write(chunk)
                        total += len(chunk)
                        if total > settings.MAX_FILE_SIZE_MB * 1024 * 1024:
                            raise DownloadError("file too large")
        logger.info(f"downloaded size={total} to {dest_path}")
        return dest_path
    except DownloadError:
        # cleanup
        if dest_path.exists():
            try:
                dest_path.unlink()
            except Exception:  # noqa: BLE001
                pass
        raise
    except Exception as e:  # noqa: BLE001
        logger.exception("download exception")
        if dest_path.exists():
            try:
                dest_path.unlink()
            except Exception:  # noqa: BLE001
                pass
        raise DownloadError("download exception", details={"error": str(e)})