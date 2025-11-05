"""持久化/模型模块：ORM 实体定义。"""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.persistence.db import Base


class Account(Base):
    __tablename__ = "accounts"
    """可推荐的账号实体。

    包含账号名称、类型、品牌、标签、是否可用与绩效评分等字段。
    """
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    account_type: Mapped[str | None] = mapped_column(String(64))
    brand: Mapped[str | None] = mapped_column(String(128))
    tags: Mapped[str | None] = mapped_column(Text)  # comma-separated
    available: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    performance_score: Mapped[float | None] = mapped_column(Float)


class RecommendationRequestRecord(Base):
    __tablename__ = "recommendation_requests"
    """一次推荐请求的记录实体。

    保存需求名称、客户主体、`docid`、随机种子与创建时间等信息。
    """
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    demand_name: Mapped[str] = mapped_column(String(255))
    customer_entity: Mapped[str] = mapped_column(String(255))
    docid: Mapped[str] = mapped_column(String(255))
    random_state: Mapped[int | None] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    results: Mapped[list[RecommendationResultRecord]] = relationship(
        back_populates="request", cascade="all, delete-orphan"
    )


class RecommendationResultRecord(Base):
    __tablename__ = "recommendation_results"
    """推荐结果记录实体。

    关联推荐请求与账号，并保存评分、理由与时间戳。"""
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    request_id: Mapped[int] = mapped_column(ForeignKey("recommendation_requests.id"))
    account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"))
    score: Mapped[float] = mapped_column(Float, nullable=False)
    reason: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    request: Mapped[RecommendationRequestRecord] = relationship(back_populates="results")