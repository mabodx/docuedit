import pytest
from httpx import AsyncClient
from app.main import app

class TestDocumentsAPI:
    """文档API测试"""
    
    @pytest.mark.asyncio
    async def test_create_document(self, clean_store):
        """测试创建文档API"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post(
                "/documents",
                json={"content": "测试文档内容", "user_id": "user_123"}
            )
            
            assert response.status_code == 201
            data = response.json()
            assert data["content"] == "测试文档内容"
            assert data["version"] == 1
            assert "id" in data
            assert "created_at" in data
            assert "updated_at" in data
    
    @pytest.mark.asyncio
    async def test_create_document_empty_content(self, clean_store):
        """测试创建空内容文档"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post(
                "/documents",
                json={"content": "", "user_id": "user_123"}
            )
            
            assert response.status_code == 422  # 验证错误
    
    @pytest.mark.asyncio
    async def test_read_document(self, clean_store):
        """测试读取文档API"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            # 先创建文档
            create_response = await client.post(
                "/documents",
                json={"content": "测试内容", "user_id": "user_123"}
            )
            doc_id = create_response.json()["id"]
            
            # 读取文档
            response = await client.get(f"/documents/{doc_id}?user_id=user_123")
            
            assert response.status_code == 200
            data = response.json()
            assert data["content"] == "测试内容"
            assert data["version"] == 1
            assert data["id"] == doc_id
    
    @pytest.mark.asyncio
    async def test_read_nonexistent_document(self, clean_store):
        """测试读取不存在的文档"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/documents/nonexistent_id?user_id=user_123")
            
            assert response.status_code == 404
            data = response.json()
            assert data["detail"]["error"] == "DocumentNotFoundError"
    
    @pytest.mark.asyncio
    async def test_update_document(self, clean_store):
        """测试更新文档API"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            # 先创建文档
            create_response = await client.post(
                "/documents",
                json={"content": "初始内容", "user_id": "user_123"}
            )
            doc_data = create_response.json()
            doc_id = doc_data["id"]
            version = doc_data["version"]
            
            # 更新文档
            response = await client.put(
                f"/documents/{doc_id}",
                json={
                    "content": "更新后的内容",
                    "base_version": version,
                    "user_id": "user_123"
                }
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["content"] == "更新后的内容"
            assert data["version"] == version + 1
            assert data["id"] == doc_id
    
    @pytest.mark.asyncio
    async def test_update_document_version_conflict(self, clean_store):
        """测试更新文档版本冲突"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            # 先创建文档
            create_response = await client.post(
                "/documents",
                json={"content": "初始内容", "user_id": "user_123"}
            )
            doc_id = create_response.json()["id"]
            
            # 使用错误的版本号更新
            response = await client.put(
                f"/documents/{doc_id}",
                json={
                    "content": "更新内容",
                    "base_version": 999,  # 错误的版本号
                    "user_id": "user_123"
                }
            )
            
            assert response.status_code == 409
            data = response.json()
            assert data["detail"]["error"] == "VersionConflictError"
            assert "current_version" in data["detail"]["details"]
            assert "provided_version" in data["detail"]["details"]
    
    @pytest.mark.asyncio
    async def test_update_nonexistent_document(self, clean_store):
        """测试更新不存在的文档"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.put(
                "/documents/nonexistent_id",
                json={
                    "content": "内容",
                    "base_version": 1,
                    "user_id": "user_123"
                }
            )
            
            assert response.status_code == 404
            data = response.json()
            assert data["detail"]["error"] == "DocumentNotFoundError"
    
    @pytest.mark.asyncio
    async def test_update_document_invalid_version(self, clean_store):
        """测试无效版本号"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            # 先创建文档
            create_response = await client.post(
                "/documents",
                json={"content": "初始内容", "user_id": "user_123"}
            )
            doc_id = create_response.json()["id"]
            
            # 使用无效版本号
            response = await client.put(
                f"/documents/{doc_id}",
                json={
                    "content": "更新内容",
                    "base_version": 0,  # 无效版本号
                    "user_id": "user_123"
                }
            )
            
            assert response.status_code == 400
            data = response.json()
            assert data["detail"]["error"] == "InvalidVersionError"
    
    @pytest.mark.asyncio
    async def test_health_check(self):
        """测试健康检查端点"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/health")
            
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "healthy"