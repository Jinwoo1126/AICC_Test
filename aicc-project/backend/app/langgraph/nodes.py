from typing import Dict, Any
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from app.services.rag_service import RAGService
from app.config import settings
from app.langgraph.state import AgentState


class AgentNodes:
    """LangGraph 노드 정의"""

    def __init__(self):
        self.llm = ChatOpenAI(
            model=settings.OPENAI_MODEL,
            api_key=settings.OPENAI_API_KEY,
            temperature=0.7
        )
        self.rag_service = RAGService()

    async def retrieve_context(self, state: AgentState) -> AgentState:
        """
        RAG 검색 노드: 사용자 입력을 기반으로 관련 컨텍스트 검색
        """
        try:
            user_input = state["user_input"]

            # RAG 검색 수행
            context = await self.rag_service.retrieve_context(
                query=user_input,
                top_k=3
            )

            state["retrieved_context"] = context
            state["error"] = None

        except Exception as e:
            print(f"Context Retrieval Error: {str(e)}")
            state["retrieved_context"] = ""
            state["error"] = str(e)

        return state

    async def generate_response(self, state: AgentState) -> AgentState:
        """
        응답 생성 노드: 컨텍스트와 대화 히스토리를 기반으로 응답 생성
        """
        try:
            user_input = state["user_input"]
            context = state.get("retrieved_context", "")
            conversation_history = state.get("conversation_history", [])

            # 프롬프트 구성
            prompt = ChatPromptTemplate.from_messages([
                ("system", """당신은 친절하고 전문적인 상담원입니다.
제공된 컨텍스트 정보를 기반으로 사용자의 질문에 답변해주세요.
컨텍스트에 관련 정보가 없다면, 그것을 명확히 알리고 일반적인 도움을 제공하세요.

컨텍스트:
{context}
"""),
                ("human", "{user_input}")
            ])

            # 대화 히스토리 추가 (최근 5개)
            messages = []
            for msg in conversation_history[-5:]:
                messages.append(msg)

            # LLM 호출
            chain = prompt | self.llm
            response = await chain.ainvoke({
                "context": context if context else "관련 정보 없음",
                "user_input": user_input
            })

            state["response"] = response.content
            state["error"] = None

            # 대화 히스토리 업데이트
            state["conversation_history"].append({
                "role": "user",
                "content": user_input
            })
            state["conversation_history"].append({
                "role": "assistant",
                "content": response.content
            })

        except Exception as e:
            print(f"Response Generation Error: {str(e)}")
            state["response"] = "죄송합니다. 응답 생성 중 오류가 발생했습니다."
            state["error"] = str(e)

        return state

    def should_retrieve(self, state: AgentState) -> str:
        """
        조건부 엣지: RAG 검색이 필요한지 판단
        """
        # 항상 검색 수행 (향후 조건 추가 가능)
        return "retrieve"

    def route_after_retrieval(self, state: AgentState) -> str:
        """
        조건부 엣지: 검색 후 다음 단계 결정
        """
        if state.get("error"):
            return "error"
        return "generate"
