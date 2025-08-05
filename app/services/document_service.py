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