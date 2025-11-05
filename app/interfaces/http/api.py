"""HTTP 接口模块：路由定义、异常处理与健康检查。"""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse

from app.config import settings
from app.infrastructure.persistence.db import get_session_optional
from app.application.usecases.recommend import recommend_pipeline
from app.interfaces.http.schemas import RecommendationRequest
from app.utils.exceptions import BaseAppError, to_error_response


router = APIRouter()


@router.exception_handler(BaseAppError)
async def app_error_handler(request: Request, exc: BaseAppError):
    """统一的应用异常处理。

    将内部异常转换为标准 JSON 响应，并携带 `trace_id` 方便排查。
    """
    trace_id = request.headers.get("X-Trace-ID", "-")
    return JSONResponse(status_code=exc.status_code, content=to_error_response(exc, trace_id))


@router.post("/api/recommend")
async def recommend(
    payload: RecommendationRequest,
    session=Depends(get_session_optional),
) -> Any:
    """推荐接口。

    接受一次推荐请求，调用应用层用例完成编排并返回推荐结果。
    """
    resp = await recommend_pipeline(req=payload, session=session)
    return resp.model_dump()


@router.get("/health")
async def health() -> dict:
    """健康检查端点。"""
    return {"status": "ok", "version": settings.VERSION}