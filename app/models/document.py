from datetime import datetime
from pydantic import BaseModel, Field
import uuid

class Document(BaseModel):
    """文档实体模型"""
    id: str = Field(default_factory=lambda: f"doc_{uuid.uuid4().hex}")
    content: str
    owner_id: str
    version: int = Field(default=1, ge=1)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    last_editor_id: str
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat() + "Z"
        }

class CreateDocumentRequest(BaseModel):
    """创建文档请求模型"""
    content: str = Field(..., min_length=1, max_length=1048576)  # 1MB限制
    user_id: str = Field(..., min_length=1)

class UpdateDocumentRequest(BaseModel):
    """更新文档请求模型"""
    content: str = Field(..., min_length=1, max_length=1048576)
    base_version: int = Field(..., ge=1)
    user_id: str = Field(..., min_length=1)

class DocumentResponse(BaseModel):
    """文档响应模型"""
    id: str
    content: str
    owner_id: str
    version: int
    created_at: datetime
    updated_at: datetime
    last_editor_id: str