from fastapi import APIRouter, HTTPException, status, Query
from app.models.document import (
    CreateDocumentRequest,
    UpdateDocumentRequest,
    DocumentResponse
)
from app.services.document_service import document_service
from app.exceptions.errors import (
    DocumentNotFoundError,
    VersionConflictError,
    InvalidVersionError,
    PermissionDeniedError
)

router = APIRouter(prefix="/documents", tags=["documents"])

@router.post("/", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def create_document(request: CreateDocumentRequest):
    """创建新文档"""
    document = await document_service.create_document(request.content, request.user_id)
    return DocumentResponse(**document.dict())

@router.get("/{doc_id}", response_model=DocumentResponse)
async def read_document(doc_id: str, user_id: str = Query(...)):
    """读取文档"""
    try:
        document = await document_service.read_document(doc_id, user_id)
        return DocumentResponse(**document.dict())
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

@router.put("/{doc_id}", response_model=DocumentResponse)
async def update_document(doc_id: str, request: UpdateDocumentRequest):
    """更新文档"""
    try:
        document = await document_service.update_document(
            doc_id,
            request.content,
            request.base_version,
            request.user_id
        )
        return DocumentResponse(**document.dict())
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
    except VersionConflictError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={
                "error": "VersionConflictError",
                "message": str(e),
                "details": e.details
            }
        )
    except InvalidVersionError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "error": "InvalidVersionError",
                "message": str(e)
            }
        )