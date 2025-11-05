 """持久化/仓储模块：查询与写入封装。"""
from __future__ import annotations

from typing import List

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.persistence.models import (
    Account,
    RecommendationRequestRecord,
    RecommendationResultRecord,
)


async def fetch_accounts_by_config(session: AsyncSession, config: dict, limit: int = 10) -> List[Account]:
    """根据配置参数查询可用账号列表。

    支持按品牌、账号类型与最小绩效分数过滤，并限制返回数量。
    """
    stmt = select(Account).where(Account.available == True)  # noqa: E712
    brand = config.get("brand") or config.get("brand_preference")
    if brand:
        stmt = stmt.where(Account.brand == brand)
    account_type = config.get("account_type")
    if account_type:
        stmt = stmt.where(Account.account_type == account_type)
    min_score = config.get("min_score")
    if isinstance(min_score, (int, float)):
        stmt = stmt.where(Account.performance_score >= float(min_score))
    stmt = stmt.limit(limit)
    result = await session.execute(stmt)
    return list(result.scalars().all())


async def save_recommendation_results(
    session: AsyncSession,
    req: RecommendationRequestRecord,
    picked: List[tuple[Account, float, str]],
) -> None:
    """批量保存推荐结果。

    :param session: 异步会话。
    :param req: 推荐请求记录。
    :param picked: 三元组列表 (账号, 分数, 理由)。
    """
    for account, score, reason in picked:
        session.add(
            RecommendationResultRecord(
                request=req, account_id=account.id, score=score, reason=reason
            )
        )