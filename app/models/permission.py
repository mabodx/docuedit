from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field
import uuid

class PermissionType(Enum):
    """权限类型枚举"""
    READ = "read"
    WRITE = "write"
    ADMIN = "admin"

class DocumentPermission(BaseModel):
    """文档权限实体模型"""
    id: str = Field(default_factory=lambda: f"perm_{uuid.uuid4().hex}")
    document_id: str
    user_id: str
    permission_type: PermissionType
    granted_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat() + "Z"
        }

class GrantPermissionRequest(BaseModel):
    """授予权限请求模型"""
    user_id: str = Field(..., min_length=1)
    permission_type: PermissionType
    granted_by: str = Field(..., min_length=1)

class PermissionResponse(BaseModel):
    """权限响应模型"""
    id: str
    document_id: str
    user_id: str
    permission_type: PermissionType
    granted_at: datetime