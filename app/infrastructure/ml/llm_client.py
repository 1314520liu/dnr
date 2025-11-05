"""大模型客户端占位：根据文本生成推荐配置。"""
from __future__ import annotations

from typing import Dict

from app.config import settings
from app.logging_config import get_logger
from app.utils.random import RandomController


async def process_with_llm(
    *, merged_text: str, random_state: int | str | None, trace_id: str
) -> Dict:
    """使用大模型（占位实现）生成推荐配置参数。

    根据文本长度与随机种子产生可重现的配置，后续可替换为真实LLM调用。"""
    # Placeholder for future LLM integration.
    # Produce deterministic pseudo-config derived from text length and seed.
    logger = get_logger("llm.process", trace_id)
    rc = RandomController(random_state, default=settings.RANDOM_SEED_DEFAULT)

    base_score = min(len(merged_text) / 1000.0, 1.0)
    score = rc.jitter(base_score, scale=0.05)

    brand = None
    if "品牌" in merged_text:
        brand = "auto"

    config = {
        "brand_preference": brand,
        "account_type": "general",
        "limit": 5,
        "min_score": round(score * 80, 2),
    }
    logger.info(f"llm config={config}")
    return config