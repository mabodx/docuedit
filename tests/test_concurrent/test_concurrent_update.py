import asyncio
import pytest
from httpx import AsyncClient
from app.main import app

class TestConcurrentUpdate:
    """并发更新测试"""
    
    @pytest.mark.asyncio
    async def test_concurrent_update_conflict(self, clean_store):
        """测试并发更新冲突"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            # 创建文档
            create_response = await client.post(
                "/documents",
                json={"content": "initial content", "user_id": "user_123"}
            )
            doc_id = create_response.json()["id"]
            
            # 两个用户同时读取文档
            read_response = await client.get(f"/documents/{doc_id}?user_id=user_123")
            document = read_response.json()
            base_version = document["version"]
            
            # 模拟两个用户同时更新
            async def update_user_a():
                return await client.put(
                    f"/documents/{doc_id}",
                    json={
                        "content": "content by user A",
                        "base_version": base_version,
                        "user_id": "user_123"
                    }
                )
            
            async def update_user_b():
                await asyncio.sleep(0.1)  # 稍微延迟以确保A先更新
                return await client.put(
                    f"/documents/{doc_id}",
                    json={
                        "content": "content by user B",
                        "base_version": base_version,
                        "user_id": "user_123"
                    }
                )
            
            # 并发执行更新
            results = await asyncio.gather(
                update_user_a(),
                update_user_b(),
                return_exceptions=True
            )
            
            # 验证结果
            assert results[0].status_code == 200  # A成功
            assert results[1].status_code == 409  # B冲突
            
            # 验证冲突响应
            conflict_response = results[1].json()
            assert conflict_response["detail"]["error"] == "VersionConflictError"
            assert "current_version" in conflict_response["detail"]["details"]
            assert "provided_version" in conflict_response["detail"]["details"]
    
    @pytest.mark.asyncio
    async def test_sequential_updates(self, clean_store):
        """测试顺序更新"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            # 创建文档
            create_response = await client.post(
                "/documents",
                json={"content": "initial content", "user_id": "user_123"}
            )
            doc_id = create_response.json()["id"]
            version = create_response.json()["version"]
            
            # 第一次更新
            update1_response = await client.put(
                f"/documents/{doc_id}",
                json={
                    "content": "updated content 1",
                    "base_version": version,
                    "user_id": "user_123"
                }
            )
            assert update1_response.status_code == 200
            new_version = update1_response.json()["version"]
            
            # 第二次更新（使用新版本号）
            update2_response = await client.put(
                f"/documents/{doc_id}",
                json={
                    "content": "updated content 2",
                    "base_version": new_version,
                    "user_id": "user_123"
                }
            )
            assert update2_response.status_code == 200
            assert update2_response.json()["version"] == new_version + 1
            assert update2_response.json()["content"] == "updated content 2"
    
    @pytest.mark.asyncio
    async def test_multiple_concurrent_updates(self, clean_store):
        """测试多个并发更新"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            # 创建文档
            create_response = await client.post(
                "/documents",
                json={"content": "initial content", "user_id": "user_123"}
            )
            doc_id = create_response.json()["id"]
            base_version = create_response.json()["version"]
            
            # 创建多个并发更新任务
            async def update_task(user_id: int):
                return await client.put(
                    f"/documents/{doc_id}",
                    json={
                        "content": f"content by user {user_id}",
                        "base_version": base_version,
                        "user_id": "user_123"
                    }
                )
            
            # 启动5个并发更新
            tasks = [update_task(i) for i in range(5)]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # 统计成功和失败的请求
            success_count = 0
            conflict_count = 0
            
            for result in results:
                if hasattr(result, 'status_code'):
                    if result.status_code == 200:
                        success_count += 1
                    elif result.status_code == 409:
                        conflict_count += 1
            
            # 应该只有一个成功，其他都是冲突
            assert success_count == 1
            assert conflict_count == 4
    
    @pytest.mark.asyncio
    async def test_read_during_update(self, clean_store):
        """测试更新期间的读取操作"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            # 创建文档
            create_response = await client.post(
                "/documents",
                json={"content": "initial content", "user_id": "user_123"}
            )
            doc_id = create_response.json()["id"]
            version = create_response.json()["version"]
            
            # 同时进行读取和更新操作
            async def read_task():
                return await client.get(f"/documents/{doc_id}?user_id=user_123")
            
            async def update_task():
                await asyncio.sleep(0.05)  # 小延迟
                return await client.put(
                    f"/documents/{doc_id}",
                    json={
                        "content": "updated content",
                        "base_version": version,
                        "user_id": "user_123"
                    }
                )
            
            # 并发执行读取和更新
            read_result, update_result = await asyncio.gather(
                read_task(),
                update_task()
            )
            
            # 两个操作都应该成功
            assert read_result.status_code == 200
            assert update_result.status_code == 200
            
            # 验证最终状态
            final_read = await client.get(f"/documents/{doc_id}?user_id=user_123")
            assert final_read.status_code == 200
            assert final_read.json()["content"] == "updated content"
            assert final_read.json()["version"] == version + 1