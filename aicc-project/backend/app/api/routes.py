from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from app.services.rag_service import RAGService

router = APIRouter()
rag_service = RAGService()


class QueryRequest(BaseModel):
    query: str
    top_k: Optional[int] = 5


class QueryResponse(BaseModel):
    answer: str
    sources: List[dict]


@router.post("/query", response_model=QueryResponse)
async def query_rag(request: QueryRequest):
    """RAG 기반 쿼리 처리"""
    try:
        result = await rag_service.query(request.query, top_k=request.top_k)
        return QueryResponse(
            answer=result["answer"],
            sources=result["sources"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/documents/upload")
async def upload_document(file: UploadFile = File(...)):
    """문서 업로드 및 벡터 DB에 저장"""
    try:
        content = await file.read()
        result = await rag_service.add_document(
            content=content.decode("utf-8"),
            metadata={"filename": file.filename}
        )
        return {"status": "success", "document_id": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/documents")
async def list_documents():
    """저장된 문서 목록 조회"""
    try:
        documents = await rag_service.list_documents()
        return {"documents": documents}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/documents/{document_id}")
async def delete_document(document_id: str):
    """문서 삭제"""
    try:
        await rag_service.delete_document(document_id)
        return {"status": "success", "message": "Document deleted"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
