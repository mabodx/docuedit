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

class PermissionDeniedError(DocumentServiceError):
    """权限被拒绝异常"""
    pass

class InvalidUserIdError(DocumentServiceError):
    """无效用户ID异常"""
    pass