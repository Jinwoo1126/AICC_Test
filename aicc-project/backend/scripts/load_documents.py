"""
은행 문서를 ChromaDB에 로드하는 스크립트
"""
import sys
import os
import asyncio

# 프로젝트 루트를 Python 경로에 추가
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.rag_service import RAGService


async def load_documents():
    """data/documents 폴더의 모든 문서를 벡터 DB에 로드"""

    rag_service = RAGService()
    documents_dir = "../data/documents"

    # 문서 파일 목록
    document_files = [
        "예금상품안내.txt",
        "대출상품안내.txt",
        "카드상품안내.txt",
        "계좌및서비스안내.txt"
    ]

    print("=" * 60)
    print("은행 지식 베이스 문서 로딩 시작")
    print("=" * 60)

    for filename in document_files:
        file_path = os.path.join(documents_dir, filename)

        if not os.path.exists(file_path):
            print(f"❌ 파일을 찾을 수 없습니다: {filename}")
            continue

        try:
            # 파일 읽기
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # 벡터 DB에 추가
            doc_id = await rag_service.add_document(
                content=content,
                metadata={
                    "filename": filename,
                    "category": get_category(filename),
                    "source": "bank_documents"
                }
            )

            print(f"✅ {filename} 로드 완료 (문서 ID: {doc_id})")
            print(f"   - 크기: {len(content)} 문자")

        except Exception as e:
            print(f"❌ {filename} 로드 실패: {str(e)}")

    print("=" * 60)
    print("문서 로딩 완료")
    print("=" * 60)

    # 로드된 문서 확인
    documents = await rag_service.list_documents()
    print(f"\n총 {len(documents)}개의 문서 청크가 저장되었습니다.")

    # 테스트 검색
    print("\n" + "=" * 60)
    print("검색 테스트")
    print("=" * 60)

    test_queries = [
        "정기예금 금리",
        "신용대출 조건",
        "체크카드 혜택"
    ]

    for query in test_queries:
        print(f"\n🔍 검색: '{query}'")
        context = await rag_service.retrieve_context(query, top_k=2)
        if context:
            print(f"✅ 검색 성공 ({len(context)} 문자)")
            print(context[:200] + "..." if len(context) > 200 else context)
        else:
            print("❌ 검색 결과 없음")


def get_category(filename):
    """파일명에서 카테고리 추출"""
    if "예금" in filename:
        return "예금상품"
    elif "대출" in filename:
        return "대출상품"
    elif "카드" in filename:
        return "카드상품"
    elif "계좌" in filename or "서비스" in filename:
        return "계좌서비스"
    else:
        return "기타"


if __name__ == "__main__":
    asyncio.run(load_documents())
