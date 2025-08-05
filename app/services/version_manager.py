from app.exceptions.errors import VersionConflictError, InvalidVersionError

class VersionManager:
    """版本控制管理器"""
    
    @staticmethod
    def validate_version(current_version: int, base_version: int) -> None:
        """验证版本一致性"""
        if base_version < 1:
            raise InvalidVersionError(
                f"Invalid base version: {base_version}. Version must be >= 1"
            )
        
        if current_version != base_version:
            raise VersionConflictError(
                f"Document version mismatch. Current version: {current_version}, "
                f"provided version: {base_version}"
            )
    
    @staticmethod
    def increment_version(version: int) -> int:
        """递增版本号"""
        return version + 1