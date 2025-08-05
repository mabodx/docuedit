import pytest
from httpx import AsyncClient
from app.main import app
from app.storage.document_store import DocumentStore

@pytest.fixture
async def client():
    """测试客户端"""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac

@pytest.fixture
def clean_store():
    """清空文档存储"""
    from app.storage.document_store import document_store
    # 清空存储
    document_store._documents.clear()
    yield document_store
    # 测试后清理
    document_store._documents.clear()