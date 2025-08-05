import pytest
from app.services.version_manager import VersionManager
from app.exceptions.errors import VersionConflictError, InvalidVersionError

class TestVersionManager:
    """版本管理器测试"""
    
    def test_validate_version_success(self):
        """测试版本验证成功"""
        # 版本一致，应该不抛出异常
        VersionManager.validate_version(1, 1)
        VersionManager.validate_version(5, 5)
    
    def test_validate_version_conflict(self):
        """测试版本冲突"""
        with pytest.raises(VersionConflictError) as exc_info:
            VersionManager.validate_version(2, 1)
        
        assert "version mismatch" in str(exc_info.value).lower()
        assert "current version: 2" in str(exc_info.value)
        assert "provided version: 1" in str(exc_info.value)
    
    def test_validate_invalid_version(self):
        """测试无效版本号"""
        with pytest.raises(InvalidVersionError) as exc_info:
            VersionManager.validate_version(1, 0)
        
        assert "invalid base version" in str(exc_info.value).lower()
        assert "version must be >= 1" in str(exc_info.value)
        
        with pytest.raises(InvalidVersionError):
            VersionManager.validate_version(1, -1)
    
    def test_increment_version(self):
        """测试版本递增"""
        assert VersionManager.increment_version(1) == 2
        assert VersionManager.increment_version(5) == 6
        assert VersionManager.increment_version(100) == 101