from typing import List, Dict, Optional
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
from app.config import settings
import os
import chromadb


class RAGService:
    """RAG (Retrieval-Augmented Generation) 서비스"""

    def __init__(self):
        self.embeddings = OpenAIEmbeddings(
            model=settings.EMBEDDING_MODEL,
            openai_api_key=settings.OPENAI_API_KEY
        )

        # Vector DB 초기화
        persist_directory = settings.CHROMA_PERSIST_DIR
        os.makedirs(persist_directory, exist_ok=True)

        # ChromaDB 클라이언트 생성 (텔레메트리 비활성화)
        client_settings = chromadb.config.Settings(
            anonymized_telemetry=False,
            allow_reset=True
        )

        client = chromadb.PersistentClient(
            path=persist_directory,
            settings=client_settings
        )

        self.vectorstore = Chroma(
            client=client,
            embedding_function=self.embeddings,
            collection_name="aicc_knowledge_base"
        )

        # 텍스트 분할기
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
        )

    async def add_document(self, content: str, metadata: Optional[Dict] = None) -> str:
        """
        문서를 벡터 DB에 추가

        Args:
            content: 문서 내용
            metadata: 문서 메타데이터

        Returns:
            문서 ID
        """
        try:
            # 텍스트 분할
            chunks = self.text_splitter.split_text(content)

            # Document 객체 생성
            documents = [
                Document(page_content=chunk, metadata=metadata or {})
                for chunk in chunks
            ]

            # 벡터 DB에 추가
            ids = self.vectorstore.add_documents(documents)

            return ids[0] if ids else None

        except Exception as e:
            print(f"Document Add Error: {str(e)}")
            raise Exception(f"문서 추가 실패: {str(e)}")

    async def query(self, query: str, top_k: int = 5) -> Dict:
        """
        쿼리에 대한 관련 문서 검색

        Args:
            query: 검색 쿼리
            top_k: 반환할 문서 수

        Returns:
            검색 결과
        """
        try:
            # 유사도 검색
            results = self.vectorstore.similarity_search_with_score(
                query,
                k=top_k
            )

            sources = [
                {
                    "content": doc.page_content,
                    "metadata": doc.metadata,
                    "score": float(score)
                }
                for doc, score in results
            ]

            return {
                "query": query,
                "sources": sources,
                "answer": ""  # LangGraph에서 생성
            }

        except Exception as e:
            print(f"Query Error: {str(e)}")
            raise Exception(f"검색 실패: {str(e)}")

    async def retrieve_context(self, query: str, top_k: int = 3) -> str:
        """
        쿼리에 대한 컨텍스트 추출

        Args:
            query: 검색 쿼리
            top_k: 반환할 문서 수

        Returns:
            결합된 컨텍스트 텍스트
        """
        try:
            results = self.vectorstore.similarity_search(query, k=top_k)

            context = "\n\n".join([
                f"[문서 {i+1}]\n{doc.page_content}"
                for i, doc in enumerate(results)
            ])

            return context

        except Exception as e:
            print(f"Context Retrieval Error: {str(e)}")
            return ""

    async def list_documents(self) -> List[Dict]:
        """저장된 문서 목록 조회"""
        try:
            # ChromaDB에서 모든 문서 조회
            collection = self.vectorstore._collection
            results = collection.get()

            documents = []
            seen_ids = set()

            for i, metadata in enumerate(results['metadatas']):
                doc_id = results['ids'][i]
                if doc_id not in seen_ids:
                    documents.append({
                        "id": doc_id,
                        "metadata": metadata
                    })
                    seen_ids.add(doc_id)

            return documents

        except Exception as e:
            print(f"List Documents Error: {str(e)}")
            return []

    async def delete_document(self, document_id: str):
        """문서 삭제"""
        try:
            self.vectorstore._collection.delete(ids=[document_id])
        except Exception as e:
            print(f"Delete Document Error: {str(e)}")
            raise Exception(f"문서 삭제 실패: {str(e)}")
