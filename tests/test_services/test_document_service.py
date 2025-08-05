import pytest
from app.services.document_service import DocumentService
from app.models.document import Document
from app.exceptions.errors import DocumentNotFoundError, VersionConflictError

class TestDocumentService:
    """文档服务测试"""
    
    def setup_method(self):
        """每个测试方法前的设置"""
        self.service = DocumentService()
        # 清空存储
        self.service.store._documents.clear()
    
    @pytest.mark.asyncio
    async def test_create_document(self):
        """测试创建文档"""
        content = "测试文档内容"
        document = await self.service.create_document(content)
        
        assert document.content == content
        assert document.version == 1
        assert document.id.startswith("doc_")
    
    @pytest.mark.asyncio
    async def test_read_document(self):
        """测试读取文档"""
        # 先创建文档
        document = await self.service.create_document("测试内容")
        
        # 读取文档
        read_doc = await self.service.read_document(document.id)
        
        assert read_doc.id == document.id
        assert read_doc.content == document.content
        assert read_doc.version == document.version
    
    @pytest.mark.asyncio
    async def test_read_nonexistent_document(self):
        """测试读取不存在的文档"""
        with pytest.raises(DocumentNotFoundError):
            await self.service.read_document("nonexistent_id")
    
    @pytest.mark.asyncio
    async def test_update_document_success(self):
        """测试成功更新文档"""
        # 创建文档
        document = await self.service.create_document("初始内容")
        
        # 更新文档
        new_content = "更新后的内容"
        updated_doc = await self.service.update_document(
            document.id, 
            new_content, 
            document.version
        )
        
        assert updated_doc.content == new_content
        assert updated_doc.version == document.version + 1
        assert updated_doc.id == document.id
    
    @pytest.mark.asyncio
    async def test_update_document_version_conflict(self):
        """测试版本冲突"""
        # 创建文档
        document = await self.service.create_document("初始内容")
        
        # 使用错误的版本号更新
        with pytest.raises(VersionConflictError) as exc_info:
            await self.service.update_document(
                document.id, 
                "新内容", 
                document.version + 1  # 错误的版本号
            )
        
        assert "version mismatch" in str(exc_info.value).lower()
    
    @pytest.mark.asyncio
    async def test_update_nonexistent_document(self):
        """测试更新不存在的文档"""
        with pytest.raises(DocumentNotFoundError):
            await self.service.update_document("nonexistent_id", "内容", 1)