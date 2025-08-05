import threading
from typing import Dict, List, Optional
from app.models.permission import DocumentPermission, PermissionType
from app.exceptions.errors import PermissionDeniedError

class PermissionStore:
    """线程安全的权限存储"""
    
    def __init__(self):
        self._permissions: Dict[str, DocumentPermission] = {}
        self._doc_permissions: Dict[str, List[str]] = {}  # doc_id -> [permission_ids]
        self._lock = threading.RLock()
    
    def create(self, permission: DocumentPermission) -> DocumentPermission:
        """创建权限"""
        with self._lock:
            self._permissions[permission.id] = permission
            
            # 维护文档权限索引
            if permission.document_id not in self._doc_permissions:
                self._doc_permissions[permission.document_id] = []
            self._doc_permissions[permission.document_id].append(permission.id)
            
            return permission
    
    def get_by_document_and_user(self, doc_id: str, user_id: str) -> Optional[DocumentPermission]:
        """根据文档ID和用户ID获取权限"""
        with self._lock:
            doc_perms = self._doc_permissions.get(doc_id, [])
            for perm_id in doc_perms:
                permission = self._permissions.get(perm_id)
                if permission and permission.user_id == user_id:
                    return permission
            return None
    
    def list_by_document(self, doc_id: str) -> List[DocumentPermission]:
        """获取文档的所有权限"""
        with self._lock:
            doc_perms = self._doc_permissions.get(doc_id, [])
            permissions = []
            for perm_id in doc_perms:
                permission = self._permissions.get(perm_id)
                if permission:
                    permissions.append(permission)
            return permissions
    
    def revoke(self, doc_id: str, user_id: str) -> bool:
        """撤销权限"""
        with self._lock:
            doc_perms = self._doc_permissions.get(doc_id, [])
            for perm_id in doc_perms:
                permission = self._permissions.get(perm_id)
                if permission and permission.user_id == user_id:
                    del self._permissions[perm_id]
                    self._doc_permissions[doc_id].remove(perm_id)
                    return True
            return False

# 全局单例实例
permission_store = PermissionStore()