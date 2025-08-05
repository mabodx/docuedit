from datetime import datetime
from app.models.document import Document
from app.storage.document_store import document_store
from app.services.version_manager import VersionManager
from app.services.permission_manager import permission_manager
from app.exceptions.errors import DocumentNotFoundError, PermissionDeniedError

class DocumentService:
    """文档业务逻辑服务"""
    
    def __init__(self):
        self.store = document_store
        self.version_manager = VersionManager()
        self.permission_manager = permission_manager
    
    async def create_document(self, content: str, user_id: str) -> Document:
        """创建新文档"""
        document = Document(
            content=content,
            owner_id=user_id,
            last_editor_id=user_id
        )
        return self.store.create(document)
    
    async def read_document(self, doc_id: str, user_id: str) -> Document:
        """读取文档"""
        # 检查读取权限
        if not self.permission_manager.check_permission(doc_id, user_id, "read"):
            raise PermissionDeniedError(f"User {user_id} does not have read permission for document {doc_id}")
        
        return self.store.get(doc_id)
    
    async def update_document(
        self, 
        doc_id: str, 
        content: str, 
        base_version: int,
        user_id: str
    ) -> Document:
        """更新文档（带版本控制和权限检查）"""
        # 检查写入权限
        if not self.permission_manager.check_permission(doc_id, user_id, "write"):
            raise PermissionDeniedError(f"User {user_id} does not have write permission for document {doc_id}")
        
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
                "updated_at": datetime.utcnow(),
                "last_editor_id": user_id
            }
        )
        
        # 保存更新
        return self.store.update(doc_id, updated_doc)

# 服务单例
document_service = DocumentService()