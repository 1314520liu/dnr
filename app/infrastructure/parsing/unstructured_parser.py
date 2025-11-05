"""解析模块：基于 unstructured 的文档解析。"""
from __future__ import annotations

from pathlib import Path
from typing import Dict

from unstructured.partition.auto import partition

from app.logging_config import get_logger
from app.utils.exceptions import ParseError


def _elements_to_text(elements) -> str:
    parts = []
    for e in elements:
        text = getattr(e, "text", None)
        if text:
            parts.append(text)
    return "\n".join(parts)


async def parse_document(*, file_path: Path, trace_id: str) -> Dict[str, str]:
    """解析下载好的文档，提取纯文本。

    基于 `unstructured.partition.auto` 进行自动解析，聚合元素中的文本。
    解析失败抛出 `ParseError`。"""
    # unstructured APIs are synchronous; call in thread if necessary, but here keep simple
    logger = get_logger("parser.parse", trace_id)
    try:
        elements = partition(filename=str(file_path))
        text = _elements_to_text(elements)
        logger.info(f"parsed elements={len(elements)} chars={len(text)}")
        return {"text": text}
    except Exception as e:  # noqa: BLE001
        logger.exception("parse exception")
        raise ParseError("document parse failed", details={"error": str(e), "path": str(file_path)})