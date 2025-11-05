"""用例模块：账号推荐编排主流程。"""
from __future__ import annotations

from typing import List
from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.logging_config import get_logger
from app.infrastructure.persistence.models import RecommendationRequestRecord
from app.infrastructure.persistence.repository import (
    fetch_accounts_by_config,
    save_recommendation_results,
)
from app.interfaces.http.schemas import (
    RecommendationRequest,
    RecommendedAccount,
    RecommendationResponse,
)
from app.utils.exceptions import DatabaseError
from app.infrastructure.external.file_client import download_file, get_file_url
from app.infrastructure.ml.llm_client import process_with_llm
from app.infrastructure.parsing.unstructured_parser import parse_document


async def recommend_pipeline(
    *, req: RecommendationRequest, session: AsyncSession | None
) -> RecommendationResponse:
    """推荐编排主流程。

    步骤：
    1. 调用外部文件服务获取下载URL
    2. 下载文件至本地临时目录
    3. 使用 `unstructured` 解析文档内容
    4. 合并解析文本与询价要求，交给LLM（占位实现）生成配置
    5. 在数据库事务中记录请求并根据配置查询候选账号、保存结果
    6. 清理临时文件并返回标准响应

    当数据库未配置时，跳过事务与查询，仍返回结构化响应。
    """
    trace_id = str(uuid4())
    logger = get_logger("recommender.pipeline", trace_id)
    logger.info("start pipeline")

    # 1) 获取 file URL
    file_url = await get_file_url(docid=req.docid, trace_id=trace_id)

    # 2) 下载 file
    file_path = await download_file(file_url=file_url, trace_id=trace_id)

    # 3) 解析 document
    parsed = await parse_document(file_path=file_path, trace_id=trace_id)

    # 4) 
    merged_text = (req.inquiry_requirements or "") + "\n\n" + parsed.get("text", "")

    # 5) change
    config = await process_with_llm(
        merged_text=merged_text, random_state=req.random_state, trace_id=trace_id
    )

    # 6) 数据库、推荐、排序、返回、清理临时文件
    picked: List[RecommendedAccount] = []
    if session is not None:
        try:
            async with session.begin():
                req_rec = RecommendationRequestRecord(
                    demand_name=req.demand_name,
                    customer_entity=req.customer_entity,
                    docid=req.docid,
                    random_state=(
                        req.random_state if isinstance(req.random_state, int) else None
                    ),
                )
                session.add(req_rec)

                accounts = await fetch_accounts_by_config(
                    session, config, limit=int(config.get("limit", 5))
                )

                picked_raw: List[tuple] = []
                for a in accounts:
                    score = float(a.performance_score or 50.0)
                    reason = "performance_score"
                    picked.append(
                        RecommendedAccount(
                            id=a.id,
                            name=a.name,
                            account_type=a.account_type,
                            brand=a.brand,
                            score=score,
                            reasons=[reason],
                        )
                    )
                    picked_raw.append((a, score, reason))

                await save_recommendation_results(session, req_rec, picked_raw)
        except Exception as e:  
            logger.exception("db transaction failed")
            raise DatabaseError("transaction failed", details={"error": str(e)})
        finally:
            try:
                # 清除下载文件
                file_path.unlink(missing_ok=True)
            except Exception: 
                pass

    return RecommendationResponse(
        data=picked,
        trace_id=trace_id,
        random_state=(req.random_state if isinstance(req.random_state, int) else None),
        config_summary=config,
        version=settings.VERSION,
    )