from typing import TypedDict, List, Optional


class AgentState(TypedDict):
    """LangGraph 에이전트 상태"""

    # 사용자 입력
    user_input: str

    # 대화 히스토리
    conversation_history: List[dict]

    # RAG 검색 결과
    retrieved_context: Optional[str]

    # LLM 응답
    response: Optional[str]

    # 메타데이터
    metadata: Optional[dict]

    # 에러 정보
    error: Optional[str]
