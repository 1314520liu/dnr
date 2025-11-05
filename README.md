# dnr-recommender

## 概述
异步AI推荐服务，采用分层架构：
- 接口层（interfaces/http）：HTTP 路由与 Pydantic 契约
- 应用层（application/usecases）：业务编排用例（如推荐流程）
- 基础设施层（infrastructure）：持久化（DB/ORM/Repository）、外部服务适配（文件服务）、解析与LLM客户端
- 跨层（config、logging、exceptions、random）：配置与通用能力
接收外部JSON请求，获取并下载文件，使用 `unstructured` 解析文档，合并询价信息，调用占位LLM生成配置，再据此查询数据库返回账号推荐。

## 运行
1. 创建并激活虚拟环境，安装依赖：
   - `pip install -r requirements.txt`
2. 配置环境变量（示例）：
   - `FILE_SERVICE_BASE_URL=http://localhost:8000`
   - `DATABASE_URL=mysql+aiomysql://user:pass@host:3306/dbname`
   - 其他可选：`LOG_LEVEL=INFO`, `MAX_FILE_SIZE_MB=30`
3. 启动服务：
   - `uvicorn app.main:app --reload`

## API
- `POST /api/recommend`：传入含中文字段的JSON（见 `app/interfaces/http/schemas.py`），返回推荐结果。

## 注意
- 数据库与大模型集成留有接口，当前LLM为占位实现，可替换。
- Windows下如解析图片需OCR支持，可按需安装相关依赖。