"""异常模块：统一应用异常类型与错误响应转换。"""
from __future__ import annotations

from typing import Any, Dict


class BaseAppError(Exception):
    status_code = 500
    code = "internal_error"

    def __init__(self, message: str, *, details: Dict[str, Any] | None = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}

    """应用基础异常类型。

    携带通用 `status_code`、`code` 与可选的 `details` 字典，便于统一错误处理与响应映射。
    """


class ValidationError(BaseAppError):
    status_code = 400
    code = "validation_error"


class ExternalServiceError(BaseAppError):
    status_code = 502
    code = "external_service_error"


class DownloadError(BaseAppError):
    status_code = 502
    code = "download_error"


class ParseError(BaseAppError):
    status_code = 422
    code = "parse_error"


class ModelProcessingError(BaseAppError):
    status_code = 502
    code = "model_processing_error"


class DatabaseError(BaseAppError):
    status_code = 500
    code = "database_error"


def to_error_response(exc: BaseAppError, trace_id: str) -> Dict[str, Any]:
    """将应用异常转换为统一的错误响应字典。

    :param exc: 应用异常实例。
    :param trace_id: 当前请求的追踪ID。
    :return: 统一格式的错误响应字典。
    """
    return {
        "code": exc.code,
        "message": exc.message,
        "details": exc.details,
        "trace_id": trace_id,
    }