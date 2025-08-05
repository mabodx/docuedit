from app.models.permission import DocumentPermission, PermissionType
from app.storage.permission_store import permission_store
from app.storage.document_store import document_store
from app.exceptions.errors import PermissionDeniedError, DocumentNotFoundError

class PermissionManager:
    """权限控制管理器"""
    
    def __init__(self):
        self.perm_store = permission_store
        self.doc_store = document_store
    
    def check_permission(self, doc_id: str, user_id: str, operation: str) -> bool:
        """检查用户对文档的权限"""
        # 检查文档是否存在
        if not self.doc_store.exists(doc_id):
            raise DocumentNotFoundError(f"Document {doc_id} not found")
        
        # 获取文档信息
        document = self.doc_store.get(doc_id)
        
        # 文档所有者拥有所有权限
        if document.owner_id == user_id:
            return True
        
        # 检查显式权限
        permission = self.perm_store.get_by_document_and_user(doc_id, user_id)
        if not permission:
            return False
        
        # 根据操作类型检查权限
        if operation == "read":
            return permission.permission_type in [PermissionType.READ, PermissionType.WRITE, PermissionType.ADMIN]
        elif operation == "write":
            return permission.permission_type in [PermissionType.WRITE, PermissionType.ADMIN]
        elif operation == "admin":
            return permission.permission_type == PermissionType.ADMIN
        
        return False
    
    def grant_permission(self, doc_id: str, user_id: str, permission_type: PermissionType, granted_by: str) -> DocumentPermission:
        """授予权限"""
        # 检查授权者是否有admin权限
        if not self.check_permission(doc_id, granted_by, "admin"):
            raise PermissionDeniedError(f"User {granted_by} does not have admin permission for document {doc_id}")
        
        # 检查是否已有权限，如有则更新
        existing_perm = self.perm_store.get_by_document_and_user(doc_id, user_id)
        if existing_perm:
            # 撤销旧权限
            self.perm_store.revoke(doc_id, user_id)
        
        # 创建新权限
        permission = DocumentPermission(
            document_id=doc_id,
            user_id=user_id,
            permission_type=permission_type
        )
        
        return self.perm_store.create(permission)
    
    def revoke_permission(self, doc_id: str, user_id: str, granted_by: str) -> bool:
        """撤销权限"""
        # 检查授权者是否有admin权限
        if not self.check_permission(doc_id, granted_by, "admin"):
            raise PermissionDeniedError(f"User {granted_by} does not have admin permission for document {doc_id}")
        
        return self.perm_store.revoke(doc_id, user_id)
    
    def list_document_permissions(self, doc_id: str, user_id: str) -> list:
        """列出文档权限"""
        # 检查用户是否有admin权限
        if not self.check_permission(doc_id, user_id, "admin"):
            raise PermissionDeniedError(f"User {user_id} does not have admin permission for document {doc_id}")
        
        return self.perm_store.list_by_document(doc_id)

# 服务单例
permission_manager = PermissionManager()