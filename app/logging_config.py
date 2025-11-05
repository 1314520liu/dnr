"""日志模块：提供标准化日志初始化与 trace_id 支持。"""
import logging
from typing import Optional


def setup_logging(level: str = "INFO") -> None:
    """初始化基础日志配置。

    使用统一的日志格式，并注入可选的 `trace_id` 字段，便于跨请求追踪。
    :param level: 日志级别字符串，如 "INFO"、"DEBUG"。
    """
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format=(
            "%(asctime)s | %(levelname)s | %(name)s | "
            "trace=%(trace_id)s | %(message)s"
        ),
    )


def get_logger(name: str, trace_id: Optional[str] = None) -> logging.LoggerAdapter:
    """获取带有 `trace_id` 上下文的日志适配器。

    :param name: 日志记录器名称（模块名/业务名）。
    :param trace_id: 追踪ID，未提供时使用 "-" 作为占位。
    :return: 带上下文信息的 LoggerAdapter。
    """
    logger = logging.getLogger(name)
    extra = {"trace_id": trace_id or "-"}
    return logging.LoggerAdapter(logger, extra)