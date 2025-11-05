"""HTTP 契约模块：请求与响应数据模型定义。"""
from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field, ConfigDict


class RecommendationRequest(BaseModel):
    """推荐请求的输入模型。

    支持中文字段别名，描述一次账号推荐的业务上下文与文件 `docid`。
    可选提供 `random_state` 以实现结果的可重现性。
    """
    model_config = ConfigDict(populate_by_name=True)

    demand_name: str = Field(..., alias="需求单名称")
    purchaser: Optional[str] = Field(None, alias="项目采购人员")
    data_engineer: Optional[str] = Field(None, alias="数据工程师人员")
    salesperson: Optional[str] = Field(None, alias="销售人员")
    cc: Optional[List[str]] = Field(default=None, alias="抄送人")
    customer_entity: str = Field(..., alias="客户主体")
    customer_type: Optional[str] = Field(None, alias="客户类型")
    feedback_time: Optional[datetime] = Field(None, alias="客户要求反馈时间")
    docid: str = Field(..., alias="文件上传")
    brands: Optional[List[str]] = Field(default=None, alias="询价品牌")
    budget: Optional[float] = Field(default=None, alias="客户预算")
    inquiry_requirements: Optional[str] = Field(default=None, alias="询价要求")
    random_state: Optional[int | str] = Field(default=None)


# change
class RecommendedAccount(BaseModel):
    """单个推荐账号的结构。

    包含账号标识、名称、类型、品牌、评分与理由列表。
    """
    id: int
    name: str
    account_type: Optional[str] = None
    brand: Optional[str] = None
    score: float
    reasons: List[str] = []


# change
class RecommendationResponse(BaseModel):
    """推荐接口的响应模型。

    标准响应格式包含消息、状态码、推荐列表、`trace_id`、随机种子、配置摘要与版本号。
    """
    msg: str = "成功！"
    code: str = "200"
    data: List[RecommendedAccount]
    trace_id: str
    random_state: Optional[int] = None
    config_summary: dict = {}
    version: str