# 文档编辑服务 - 产品设计文档

## 1. 产品概述

### 1.1 产品目标
构建一个简化的多用户文档编辑服务后端，支持基于用户ID的权限管理和版本控制，确保文档安全性和数据一致性。

### 1.2 核心价值
- **数据一致性**: 通过版本控制机制防止并发编辑冲突
- **简单权限**: 基于用户ID的简化权限管理
- **协作高效**: 支持多用户协作和权限控制
- **简单高效**: 内存存储，快速响应
- **可扩展性**: 清晰的架构设计，便于后续功能扩展

## 2. 系统架构设计

### 2.1 整体架构
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Client Layer  │    │  Service Layer  │    │  Storage Layer  │
│                 │    │                 │    │                 │
│ - API Client    │◄──►│ - DocumentService│◄──►│ - DocumentStore │
│ - Web Interface │    │ - VersionManager│    │ - PermissionStore│
│ - Mobile App    │    │ - PermissionMgr │    │ - In-Memory DB  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### 2.2 核心组件

#### 2.2.1 DocumentService (服务层)
- **职责**: 处理文档的CRUD操作
- **核心方法**:
  - `create_document(content: str, user_id: str) -> Document`
  - `read_document(doc_id: str, user_id: str) -> Document`
  - `update_document(doc_id: str, content: str, base_version: int, user_id: str) -> Document`

#### 2.2.2 DocumentStore (存储层)
- **职责**: 内存数据存储和管理
- **特性**: 线程安全的数据访问
- **存储结构**: `Dict[str, Document]`

#### 2.2.3 VersionManager (版本管理)
- **职责**: 版本控制和冲突检测
- **核心逻辑**: 乐观并发控制实现

#### 2.2.4 PermissionManager (权限管理)
- **职责**: 文档权限控制基于用户ID
- **核心方法**:
  - `grant_permission(doc_id: str, user_id: str, permission: PermissionType) -> bool`
  - `revoke_permission(doc_id: str, user_id: str) -> bool`
  - `check_permission(doc_id: str, user_id: str, operation: str) -> bool`
  - `list_document_permissions(doc_id: str) -> List[DocumentPermission]`

## 3. 数据模型设计

### 3.1 Document 实体
```python
class Document:
    id: str              # 文档唯一标识符 (UUID)
    content: str         # 文档内容
    owner_id: str        # 文档所有者用户ID
    version: int         # 当前版本号 (从1开始)
    created_at: datetime # 创建时间
    updated_at: datetime # 最后更新时间
    last_editor_id: str  # 最后编辑者用户ID
```

### 3.2 Permission 实体
```python
class DocumentPermission:
    id: str              # 权限唯一标识符
    document_id: str     # 文档ID
    user_id: str         # 用户ID
    permission_type: PermissionType  # 权限类型
    granted_at: datetime # 授权时间

class PermissionType(Enum):
    READ = "read"        # 只读权限
    WRITE = "write"      # 编辑权限 (包含读取)
    ADMIN = "admin"      # 管理权限 (包含所有操作)
```

### 3.3 异常类型
```python
class DocumentNotFoundError(Exception)
class VersionConflictError(Exception)
class InvalidVersionError(Exception)
class PermissionDeniedError(Exception)
class InvalidUserIdError(Exception)
```

## 4. API 设计

### 4.1 创建文档
```
POST /documents
Content-Type: application/json

Request:
{
    "content": "初始文档内容",
    "user_id": "user_123"
}

Response:
{
    "id": "doc_123",
    "content": "初始文档内容",
    "owner_id": "user_123",
    "version": 1,
    "created_at": "2024-01-01T10:00:00Z",
    "updated_at": "2024-01-01T10:00:00Z",
    "last_editor_id": "user_123"
}
```

### 4.2 读取文档
```
GET /documents/{doc_id}?user_id=user_456

Response:
{
    "id": "doc_123",
    "content": "文档内容",
    "owner_id": "user_123",
    "version": 2,
    "created_at": "2024-01-01T10:00:00Z",
    "updated_at": "2024-01-01T11:00:00Z",
    "last_editor_id": "user_123"
}

Response (权限被拒绝):
{
    "error": "PermissionDeniedError",
    "message": "User user_456 does not have read permission for document doc_123"
}
```

### 4.3 更新文档
```
PUT /documents/{doc_id}
Content-Type: application/json

Request:
{
    "content": "新的文档内容",
    "base_version": 2,
    "user_id": "user_456"
}

Response (成功):
{
    "id": "doc_123",
    "content": "新的文档内容",
    "owner_id": "user_123",
    "version": 3,
    "created_at": "2024-01-01T10:00:00Z",
    "updated_at": "2024-01-01T12:00:00Z",
    "last_editor_id": "user_456"
}

Response (版本冲突):
{
    "error": "VersionConflictError",
    "message": "Document version mismatch. Current version: 3, provided version: 2"
}

Response (权限被拒绝):
{
    "error": "PermissionDeniedError",
    "message": "User user_456 does not have write permission for document doc_123"
}
```

### 4.4 授予权限
```
POST /documents/{doc_id}/permissions
Content-Type: application/json

Request:
{
    "user_id": "user_456",
    "permission_type": "write",
    "granted_by": "user_123"
}

Response:
{
    "id": "perm_789",
    "document_id": "doc_123",
    "user_id": "user_456",
    "permission_type": "write",
    "granted_at": "2024-01-01T12:00:00Z"
}

Response (权限被拒绝):
{
    "error": "PermissionDeniedError",
    "message": "User user_123 does not have admin permission for document doc_123"
}
```

### 4.5 获取文档权限列表
```
GET /documents/{doc_id}/permissions?user_id=user_123

Response:
{
    "permissions": [
        {
            "id": "perm_789",
            "user_id": "user_456",
            "permission_type": "write",
            "granted_at": "2024-01-01T12:00:00Z"
        }
    ]
}
```

### 4.6 撤销权限
```
DELETE /documents/{doc_id}/permissions/{user_id}?granted_by=user_123

Response:
{
    "message": "Permission revoked successfully"
}

Response (权限被拒绝):
{
    "error": "PermissionDeniedError",
    "message": "User user_123 does not have admin permission for document doc_123"
}
```

## 5. 并发控制策略

### 5.1 乐观并发控制 (Optimistic Concurrency Control)

#### 5.1.1 核心原理
- 假设冲突很少发生
- 在提交时检查版本一致性
- 冲突时回滚操作

#### 5.1.2 工作流程
```
1. 用户A读取文档 (version=1)
2. 用户B读取文档 (version=1)
3. 用户A修改内容并提交 (base_version=1)
   → 检查: 当前版本 == base_version (1 == 1) ✓
   → 更新成功，version变为2
4. 用户B修改内容并提交 (base_version=1)
   → 检查: 当前版本 == base_version (2 != 1) ✗
   → 抛出VersionConflictError
```

#### 5.1.3 冲突处理策略
- **立即失败**: 版本不匹配时立即返回错误
- **错误信息**: 提供详细的冲突信息
- **重试机制**: 客户端需要重新读取最新版本后重试

### 5.2 权限控制策略

#### 5.2.1 权限类型
1. **READ**: 只读权限，可以查看文档内容
2. **WRITE**: 编辑权限，可以修改文档内容（包含READ权限）
3. **ADMIN**: 管理权限，可以管理文档权限和删除文档（包含所有权限）

#### 5.2.2 权限检查流程
```
1. 用户请求访问文档 (携带user_id)
2. 检查user_id是否有效
3. 检查文档是否存在
4. 检查用户对文档的权限
   - 文档所有者 (owner_id): 自动拥有ADMIN权限
   - 其他用户: 检查DocumentPermission表中的显式权限
5. 根据操作类型验证权限
   - 读取操作: 需要READ、WRITE或ADMIN权限
   - 编辑操作: 需要WRITE或ADMIN权限
   - 权限管理: 需要ADMIN权限
6. 执行操作或返回权限拒绝错误
```

#### 5.2.3 权限继承规则
- 文档所有者自动拥有ADMIN权限，无需显式授权
- ADMIN权限包含WRITE和READ权限
- WRITE权限包含READ权限
- 无权限的用户无法访问文档

### 5.3 线程安全保证
- 使用锁机制保护关键操作
- 原子性更新操作
- 内存屏障确保可见性

## 6. 错误处理策略

### 6.1 错误类型分类
1. **业务逻辑错误**
   - 版本冲突
   - 文档不存在
   - 无效的版本号

2. **权限错误**
   - 权限被拒绝
   - 无效的用户ID

3. **系统错误**
   - 内存不足
   - 并发访问异常

### 6.2 错误响应格式
```json
{
    "error": "ErrorType",
    "message": "详细错误描述",
    "details": {
        "current_version": 3,
        "provided_version": 2
    }
}
```

## 7. 性能考虑

### 7.1 内存管理
- 文档内容大小限制
- 定期清理过期文档
- 内存使用监控

### 7.2 并发性能
- 读写分离优化
- 锁粒度控制
- 批量操作支持

## 8. 扩展性设计

### 8.1 未来功能扩展
- **持久化存储**: 数据库集成
- **用户管理**: 权限控制
- **版本历史**: 历史版本查询
- **实时协作**: WebSocket支持
- **文档模板**: 预设模板功能

### 8.2 架构扩展点
- **插件系统**: 支持自定义处理器
- **事件系统**: 操作事件通知
- **缓存层**: Redis缓存集成
- **负载均衡**: 多实例部署

## 9. 测试策略

### 9.1 单元测试
- 文档CRUD操作测试
- 版本控制逻辑测试
- 异常处理测试

### 9.2 并发测试
- 多线程并发更新测试
- 版本冲突场景测试
- 性能压力测试

### 9.3 集成测试
- API端点测试
- 端到端流程测试
- 错误场景测试

## 10. 部署和运维

### 10.1 部署架构
```
┌─────────────────┐
│   Load Balancer │
└─────────┬───────┘
          │
┌─────────▼───────┐
│  Document API   │
│   (Multiple)    │
└─────────┬───────┘
          │
┌─────────▼───────┐
│  Shared Memory  │
│   (Redis)       │
└─────────────────┘
```

### 10.2 监控指标
- API响应时间
- 并发用户数
- 版本冲突率
- 内存使用率
- 错误率统计

## 11. 安全考虑

### 11.1 数据安全
- 输入验证和清理
- 防止注入攻击
- 敏感信息保护

### 11.2 访问控制
- API认证机制
- 权限验证
- 操作审计日志

## 12. 总结

这个设计文档提供了一个完整的文档编辑服务架构，专注于：

1. **简洁性**: 最小化功能集，专注于核心需求
2. **可扩展性**: 清晰的模块化设计
3. **可靠性**: 完善的并发控制和错误处理
4. **性能**: 内存存储和优化的并发策略

该设计为后续的功能扩展和性能优化提供了良好的基础。
