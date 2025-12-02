from langgraph.graph import StateGraph, END
from app.langgraph.state import AgentState
from app.langgraph.nodes import AgentNodes


def create_agent_graph():
    """
    LangGraph 워크플로우 생성

    워크플로우:
    1. 사용자 입력 수신
    2. RAG 검색으로 관련 컨텍스트 추출
    3. LLM으로 응답 생성
    4. 응답 반환
    """

    # 노드 초기화
    nodes = AgentNodes()

    # 그래프 생성
    workflow = StateGraph(AgentState)

    # 노드 추가
    workflow.add_node("retrieve_context", nodes.retrieve_context)
    workflow.add_node("generate_response", nodes.generate_response)

    # 엣지 추가
    workflow.set_entry_point("retrieve_context")

    workflow.add_edge("retrieve_context", "generate_response")
    workflow.add_edge("generate_response", END)

    # 그래프 컴파일
    app = workflow.compile()

    return app


def create_advanced_agent_graph():
    """
    고급 LangGraph 워크플로우 (조건부 라우팅 포함)

    향후 확장을 위한 템플릿:
    - 의도 분류
    - 다중 도구 사용
    - 동적 라우팅
    """

    nodes = AgentNodes()
    workflow = StateGraph(AgentState)

    # 노드 추가
    workflow.add_node("retrieve_context", nodes.retrieve_context)
    workflow.add_node("generate_response", nodes.generate_response)

    # 조건부 엣지
    workflow.set_entry_point("retrieve_context")

    workflow.add_conditional_edges(
        "retrieve_context",
        nodes.route_after_retrieval,
        {
            "generate": "generate_response",
            "error": END
        }
    )

    workflow.add_edge("generate_response", END)

    app = workflow.compile()

    return app
