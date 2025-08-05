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