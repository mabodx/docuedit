from typing import List
from fastapi import APIRouter, HTTPException, status, Query
from app.models.permission import (
    GrantPermissionRequest,
    PermissionResponse
)
from app.services.permission_manager import permission_manager
from app.exceptions.errors import (
    DocumentNotFoundError,
    PermissionDeniedError
)

router = APIRouter(prefix="/documents", tags=["permissions"])

@router.post("/{doc_id}/permissions", response_model=PermissionResponse, status_code=status.HTTP_201_CREATED)
async def grant_permission(doc_id: str, request: GrantPermissionRequest):
    """授予权限"""
    try:
        permission = permission_manager.grant_permission(
            doc_id,
            request.user_id,
            request.permission_type,
            request.granted_by
        )
        return PermissionResponse(**permission.dict())
    except DocumentNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "error": "DocumentNotFoundError",
                "message": str(e)
            }
        )
    except PermissionDeniedError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "error": "PermissionDeniedError",
                "message": str(e)
            }
        )

@router.get("/{doc_id}/permissions", response_model=List[PermissionResponse])
async def list_permissions(doc_id: str, user_id: str = Query(...)):
    """获取文档权限列表"""
    try:
        permissions = permission_manager.list_document_permissions(doc_id, user_id)
        return [PermissionResponse(**perm.dict()) for perm in permissions]
    except DocumentNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "error": "DocumentNotFoundError",
                "message": str(e)
            }
        )
    except PermissionDeniedError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "error": "PermissionDeniedError",
                "message": str(e)
            }
        )

@router.delete("/{doc_id}/permissions/{target_user_id}")
async def revoke_permission(doc_id: str, target_user_id: str, granted_by: str = Query(...)):
    """撤销权限"""
    try:
        success = permission_manager.revoke_permission(doc_id, target_user_id, granted_by)
        if success:
            return {"message": "Permission revoked successfully"}
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "error": "PermissionNotFoundError",
                    "message": f"Permission not found for user {target_user_id} on document {doc_id}"
                }
            )
    except DocumentNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "error": "DocumentNotFoundError",
                "message": str(e)
            }
        )
    except PermissionDeniedError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "error": "PermissionDeniedError",
                "message": str(e)
            }
        )