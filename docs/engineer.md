# 文档编辑服务 - 技术实现文档

## 1. 技术栈选型

### 1.1 核心技术栈
- **编程语言**: Python 3.10+
- **Web框架**: FastAPI (高性能、现代化、自动文档生成)
- **异步运行时**: uvicorn (ASGI服务器)
- **数据验证**: Pydantic (类型安全、自动验证)
- **测试框架**: pytest + pytest-asyncio
- **代码格式化**: black + isort
- **类型检查**: mypy

### 1.2 技术选型理由
- **FastAPI**: 原生支持异步、自动生成OpenAPI文档、高性能
- **Pydantic**: 与FastAPI无缝集成、强类型支持
- **异步编程**: 提高并发处理能力、优化I/O密集型操作

## 2. 项目结构

```
docsedit/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI应用入口
│   ├── models/              # 数据模型
│   │   ├── __init__.py
│   │   └── document.py      # Document实体定义
│   ├── services/            # 业务逻辑层
│   │   ├── __init__.py
│   │   ├── document_service.py
│   │   └── version_manager.py
│   ├── storage/             # 存储层
│   │   ├── __init__.py
│   │   └── document_store.py
│   ├── api/                 # API路由
│   │   ├── __init__.py
│   │   └── documents.py
│   ├── exceptions/          # 自定义异常
│   │   ├── __init__.py
│   │   └── errors.py
│   └── utils/               # 工具函数
│       ├── __init__.py
│       └── validators.py
├── tests/                   # 测试代码
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_api/
│   ├── test_services/
│   └── test_concurrent/
├── requirements.txt         # 项目依赖
├── requirements-dev.txt     # 开发依赖
├── pytest.ini              # pytest配置
├── .env.example            # 环境变量示例
└── README.md               # 项目说明

```

## 3. 核心模块实现

### 3.1 数据模型 (models/document.py)

```python
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
import uuid

class Document(BaseModel):
    """文档实体模型"""
    id: str = Field(default_factory=lambda: f"doc_{uuid.uuid4().hex}")
    content: str
    version: int = Field(default=1, ge=1)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat() + "Z"
        }

class CreateDocumentRequest(BaseModel):
    """创建文档请求模型"""
    content: str = Field(..., min_length=1, max_length=1048576)  # 1MB限制

class UpdateDocumentRequest(BaseModel):
    """更新文档请求模型"""
    content: str = Field(..., min_length=1, max_length=1048576)
    base_version: int = Field(..., ge=1)

class DocumentResponse(BaseModel):
    """文档响应模型"""
    id: str
    content: str
    version: int
    created_at: datetime
    updated_at: datetime
```

### 3.2 存储层 (storage/document_store.py)

```python
import threading
from typing import Dict, Optional
from app.models.document import Document
from app.exceptions.errors import DocumentNotFoundError

class DocumentStore:
    """线程安全的文档存储"""
    
    def __init__(self):
        self._documents: Dict[str, Document] = {}
        self._lock = threading.RLock()
    
    def create(self, document: Document) -> Document:
        """创建文档"""
        with self._lock:
            self._documents[document.id] = document
            return document
    
    def get(self, doc_id: str) -> Document:
        """获取文档"""
        with self._lock:
            document = self._documents.get(doc_id)
            if not document:
                raise DocumentNotFoundError(f"Document {doc_id} not found")
            return document.copy(deep=True)
    
    def update(self, doc_id: str, document: Document) -> Document:
        """更新文档"""
        with self._lock:
            if doc_id not in self._documents:
                raise DocumentNotFoundError(f"Document {doc_id} not found")
            self._documents[doc_id] = document
            return document
    
    def exists(self, doc_id: str) -> bool:
        """检查文档是否存在"""
        with self._lock:
            return doc_id in self._documents

# 全局单例实例
document_store = DocumentStore()
```

### 3.3 版本管理器 (services/version_manager.py)

```python
from app.exceptions.errors import VersionConflictError, InvalidVersionError

class VersionManager:
    """版本控制管理器"""
    
    @staticmethod
    def validate_version(current_version: int, base_version: int) -> None:
        """验证版本一致性"""
        if base_version < 1:
            raise InvalidVersionError(
                f"Invalid base version: {base_version}. Version must be >= 1"
            )
        
        if current_version != base_version:
            raise VersionConflictError(
                f"Document version mismatch. Current version: {current_version}, "
                f"provided version: {base_version}"
            )
    
    @staticmethod
    def increment_version(version: int) -> int:
        """递增版本号"""
        return version + 1
```

### 3.4 文档服务 (services/document_service.py)

```python
from datetime import datetime
from app.models.document import Document
from app.storage.document_store import document_store
from app.services.version_manager import VersionManager
from app.exceptions.errors import DocumentNotFoundError

class DocumentService:
    """文档业务逻辑服务"""
    
    def __init__(self):
        self.store = document_store
        self.version_manager = VersionManager()
    
    async def create_document(self, content: str) -> Document:
        """创建新文档"""
        document = Document(content=content)
        return self.store.create(document)
    
    async def read_document(self, doc_id: str) -> Document:
        """读取文档"""
        return self.store.get(doc_id)
    
    async def update_document(
        self, 
        doc_id: str, 
        content: str, 
        base_version: int
    ) -> Document:
        """更新文档（带版本控制）"""
        # 获取当前文档
        current_doc = self.store.get(doc_id)
        
        # 验证版本
        self.version_manager.validate_version(
            current_doc.version, 
            base_version
        )
        
        # 创建更新后的文档
        updated_doc = current_doc.copy(
            update={
                "content": content,
                "version": self.version_manager.increment_version(current_doc.version),
                "updated_at": datetime.utcnow()
            }
        )
        
        # 保存更新
        return self.store.update(doc_id, updated_doc)

# 服务单例
document_service = DocumentService()
```

### 3.5 异常定义 (exceptions/errors.py)

```python
from typing import Optional, Dict, Any

class DocumentServiceError(Exception):
    """文档服务基础异常"""
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}

class DocumentNotFoundError(DocumentServiceError):
    """文档不存在异常"""
    pass

class VersionConflictError(DocumentServiceError):
    """版本冲突异常"""
    def __init__(self, message: str, current_version: int = None, provided_version: int = None):
        details = {}
        if current_version is not None:
            details["current_version"] = current_version
        if provided_version is not None:
            details["provided_version"] = provided_version
        super().__init__(message, details)

class InvalidVersionError(DocumentServiceError):
    """无效版本号异常"""
    pass
```

### 3.6 API路由 (api/documents.py)

```python
from fastapi import APIRouter, HTTPException, status
from app.models.document import (
    CreateDocumentRequest,
    UpdateDocumentRequest,
    DocumentResponse
)
from app.services.document_service import document_service
from app.exceptions.errors import (
    DocumentNotFoundError,
    VersionConflictError,
    InvalidVersionError
)

router = APIRouter(prefix="/documents", tags=["documents"])

@router.post("/", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def create_document(request: CreateDocumentRequest):
    """创建新文档"""
    document = await document_service.create_document(request.content)
    return DocumentResponse(**document.dict())

@router.get("/{doc_id}", response_model=DocumentResponse)
async def read_document(doc_id: str):
    """读取文档"""
    try:
        document = await document_service.read_document(doc_id)
        return DocumentResponse(**document.dict())
    except DocumentNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "error": "DocumentNotFoundError",
                "message": str(e)
            }
        )

@router.put("/{doc_id}", response_model=DocumentResponse)
async def update_document(doc_id: str, request: UpdateDocumentRequest):
    """更新文档"""
    try:
        document = await document_service.update_document(
            doc_id,
            request.content,
            request.base_version
        )
        return DocumentResponse(**document.dict())
    except DocumentNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "error": "DocumentNotFoundError",
                "message": str(e)
            }
        )
    except VersionConflictError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={
                "error": "VersionConflictError",
                "message": str(e),
                "details": e.details
            }
        )
    except InvalidVersionError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "error": "InvalidVersionError",
                "message": str(e)
            }
        )
```

### 3.7 应用主入口 (main.py)

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import documents

app = FastAPI(
    title="文档编辑服务",
    description="支持乐观并发控制的文档编辑服务API",
    version="1.0.0"
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(documents.router)

@app.get("/health")
async def health_check():
    """健康检查端点"""
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
```

## 4. 并发测试实现

### 4.1 并发更新测试 (tests/test_concurrent/test_concurrent_update.py)

```python
import asyncio
import pytest
from httpx import AsyncClient
from app.main import app

@pytest.mark.asyncio
async def test_concurrent_update_conflict():
    """测试并发更新冲突"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        # 创建文档
        create_response = await client.post(
            "/documents",
            json={"content": "initial content"}
        )
        doc_id = create_response.json()["id"]
        
        # 两个用户同时读取文档
        read_response = await client.get(f"/documents/{doc_id}")
        document = read_response.json()
        base_version = document["version"]
        
        # 模拟两个用户同时更新
        async def update_user_a():
            return await client.put(
                f"/documents/{doc_id}",
                json={
                    "content": "content by user A",
                    "base_version": base_version
                }
            )
        
        async def update_user_b():
            await asyncio.sleep(0.1)  # 稍微延迟以确保A先更新
            return await client.put(
                f"/documents/{doc_id}",
                json={
                    "content": "content by user B",
                    "base_version": base_version
                }
            )
        
        # 并发执行更新
        results = await asyncio.gather(
            update_user_a(),
            update_user_b(),
            return_exceptions=True
        )
        
        # 验证结果
        assert results[0].status_code == 200  # A成功
        assert results[1].status_code == 409  # B冲突
        
        # 验证冲突响应
        conflict_response = results[1].json()
        assert conflict_response["detail"]["error"] == "VersionConflictError"
        assert "current_version" in conflict_response["detail"]["details"]
        assert "provided_version" in conflict_response["detail"]["details"]
```

## 5. 性能优化策略

### 5.1 内存优化
```python
# 文档大小限制
MAX_DOCUMENT_SIZE = 1048576  # 1MB

# 文档数量限制
MAX_DOCUMENTS = 10000

# 定期清理策略
async def cleanup_old_documents():
    """清理超过24小时未更新的文档"""
    pass
```

### 5.2 并发优化
- 使用读写锁优化读多写少场景
- 细粒度锁控制，减少锁竞争
- 异步处理提高吞吐量

### 5.3 监控指标
```python
# 性能指标收集
class MetricsCollector:
    def __init__(self):
        self.request_count = 0
        self.error_count = 0
        self.version_conflict_count = 0
        self.response_time_sum = 0
    
    def record_request(self, duration: float, error: bool = False):
        self.request_count += 1
        self.response_time_sum += duration
        if error:
            self.error_count += 1
    
    def record_version_conflict(self):
        self.version_conflict_count += 1
    
    def get_metrics(self):
        return {
            "total_requests": self.request_count,
            "error_rate": self.error_count / max(self.request_count, 1),
            "conflict_rate": self.version_conflict_count / max(self.request_count, 1),
            "avg_response_time": self.response_time_sum / max(self.request_count, 1)
        }
```

## 6. 部署配置

### 6.1 Docker配置 (Dockerfile)
```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 6.2 环境变量配置 (.env.example)
```bash
# 应用配置
APP_NAME=document-edit-service
APP_ENV=production
LOG_LEVEL=INFO

# 服务配置
HOST=0.0.0.0
PORT=8000
WORKERS=4

# 限制配置
MAX_DOCUMENT_SIZE=1048576
MAX_DOCUMENTS=10000
CLEANUP_INTERVAL=3600
```

## 7. 开发指南

### 7.1 本地开发环境设置
```bash
# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
pip install -r requirements-dev.txt

# 运行服务
python -m app.main

# 运行测试
pytest -v

# 类型检查
mypy app/

# 代码格式化
black app/ tests/
isort app/ tests/
```

### 7.2 API文档
服务启动后访问：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### 7.3 测试覆盖率
```bash
pytest --cov=app --cov-report=html
```

## 8. 故障排查

### 8.1 常见问题
1. **版本冲突频繁**
   - 检查客户端是否正确处理版本号
   - 实现客户端重试机制

2. **内存使用过高**
   - 检查文档大小限制
   - 启用定期清理任务

3. **并发性能问题**
   - 调整线程池大小
   - 优化锁粒度

### 8.2 日志配置
```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

## 9. 安全最佳实践

### 9.1 输入验证
- 使用Pydantic自动验证
- 限制文档大小
- 防止内存溢出攻击

### 9.2 错误处理
- 不泄露系统内部信息
- 统一错误响应格式
- 记录安全相关事件

## 10. 后续优化方向

1. **持久化存储**
   - 集成Redis/PostgreSQL
   - 实现数据持久化

2. **分布式部署**
   - 使用Redis实现分布式锁
   - 多实例负载均衡

3. **实时协作**
   - WebSocket支持
   - 操作转换算法(OT)

4. **性能监控**
   - 集成Prometheus
   - 添加Grafana面板