# 🏦 AICC - AI 은행 실시간 상담 시스템

OpenAI Realtime API와 RAG를 결합한 은행 도메인 특화 실시간 음성 상담 시스템입니다.

## 주요 기능

- 🎙️ **실시간 음성 대화** - OpenAI Realtime API 기반 자연스러운 대화
- 🤖 **은행 상담사 AI** - 예금, 대출, 카드 등 은행 업무 전문 상담
- 📚 **RAG 기반 지식 검색** - ChromaDB를 활용한 정확한 정보 제공
- 🔄 **자동 턴 감지** - 버튼 없이 자연스러운 대화 흐름
- 📄 **문서 관리** - 웹 UI를 통한 지식 베이스 관리
- ⚡ **Function Calling** - 필요시 자동으로 지식 베이스 검색

## 시스템 아키텍처

```
┌─────────────────────────────────────────────────┐
│          Frontend (React + Vite)                 │
│    WebSocket + Web Audio API (24kHz PCM16)      │
└────────────────┬────────────────────────────────┘
                 │
┌────────────────▼────────────────────────────────┐
│         Backend (FastAPI) - Proxy               │
│  ┌────────────────────────────────────────────┐ │
│  │  WebSocket Proxy                           │ │
│  │  - Client ↔ OpenAI Realtime API           │ │
│  │  - Function Call Handler                   │ │
│  └────────────┬───────────────────────────────┘ │
│               │                                  │
│  ┌────────────▼───────────────────────────────┐ │
│  │  RAG Service (Function Calling)            │ │
│  │  - ChromaDB Vector Store                   │ │
│  │  - OpenAI Embeddings                       │ │
│  │  - Document Retrieval                      │ │
│  └────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────┘
                 │
┌────────────────▼────────────────────────────────┐
│        OpenAI Realtime API                       │
│  - STT (Whisper) + TTS + LLM (GPT-4o)          │
│  - Server VAD (Voice Activity Detection)        │
│  - Streaming Audio Processing                   │
└─────────────────────────────────────────────────┘
```

## 핵심 기술

### Backend
- **Framework**: FastAPI
- **Realtime API**: OpenAI GPT-4o Realtime API
- **Vector DB**: ChromaDB
- **RAG**: LangChain + OpenAI Embeddings
- **WebSocket**: websockets library

### Frontend
- **Framework**: React 18
- **Build Tool**: Vite
- **Audio Processing**: Web Audio API (24kHz, PCM16)
- **Real-time Communication**: Native WebSocket

### AI Models
- **LLM**: GPT-4o Realtime Preview
- **STT**: Whisper (integrated)
- **TTS**: OpenAI TTS (integrated)
- **Embeddings**: text-embedding-3-small

## 프로젝트 구조

```
aicc-project/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── realtime_websocket.py    # Realtime API 프록시
│   │   │   ├── websocket.py             # 기존 방식 (백업)
│   │   │   └── routes.py                # REST API
│   │   ├── services/
│   │   │   ├── rag_service.py           # RAG 검색 서비스
│   │   │   ├── stt_service.py           # STT 서비스 (백업)
│   │   │   └── tts_service.py           # TTS 서비스 (백업)
│   │   ├── langgraph/                   # LangGraph (선택적 사용)
│   │   ├── models/
│   │   └── config.py                    # 환경 설정
│   ├── scripts/
│   │   └── load_documents.py            # 문서 로딩 스크립트
│   ├── requirements.txt
│   ├── .env                             # 환경 변수
│   └── main.py
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── RealtimeVoiceConsultation.jsx  # 음성 상담 UI
│   │   │   ├── DocumentManager.jsx            # 문서 관리 UI
│   │   │   └── *.css
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
├── data/
│   ├── documents/                       # 은행 지식 베이스
│   │   ├── 예금상품안내.txt
│   │   ├── 대출상품안내.txt
│   │   ├── 카드상품안내.txt
│   │   └── 계좌및서비스안내.txt
│   └── chroma/                          # ChromaDB 데이터
├── .env.example
├── .gitignore
└── README.md
```

## 설치 및 실행

### 1. 환경 설정

```bash
# 프로젝트 디렉토리로 이동
cd aicc-project

# 환경 변수 설정
cp .env.example backend/.env

# .env 파일 편집하여 OpenAI API 키 입력
# OPENAI_API_KEY=your_api_key_here
```

### 2. 백엔드 설정 및 실행

```bash
cd backend

# Python 가상환경 생성
python -m venv venv

# 가상환경 활성화
source venv/bin/activate  # Mac/Linux
# venv\Scripts\activate   # Windows

# 의존성 설치
pip install -r requirements.txt

# 은행 문서를 벡터 DB에 로드
python scripts/load_documents.py

# 서버 실행
python main.py
```

백엔드 서버가 `http://localhost:8000`에서 실행됩니다.

### 3. 프론트엔드 설정 및 실행

```bash
cd frontend

# 의존성 설치
npm install

# 개발 서버 실행
npm run dev
```

프론트엔드가 `http://localhost:3000`에서 실행됩니다.

## 사용 방법

### 실시간 음성 상담

1. **브라우저 접속**: `http://localhost:3000`
2. **세션 시작**: "🎙️ 세션 시작" 버튼 클릭
3. **마이크 권한 허용**: 브라우저에서 요청 시 허용
4. **자유롭게 대화**: 버튼 없이 말하면 자동으로 AI가 응답
5. **세션 종료**: "⏹️ 세션 종료" 버튼 클릭

### 대화 예시

```
👤 "안녕하세요, 정기예금 금리가 어떻게 되나요?"
🤖 [AI가 search_knowledge_base 함수 호출]
🤖 "안녕하세요! 현재 AICC 정기예금 금리는 12개월 기준 연 3.30%,
    24개월 연 3.50%, 36개월 연 3.60%입니다.
    급여이체 고객은 연 0.3%p 우대금리가 추가됩니다."

👤 "신용대출은 어떤 조건이 필요한가요?"
🤖 [AI가 search_knowledge_base 함수 호출]
🤖 "신용대출은 재직 중인 급여소득자가 대상이며,
    최대 1억원까지 가능합니다. 신용등급에 따라
    금리는 연 4.50%~9.50% 범위이며,
    재직증명서와 소득증빙서류가 필요합니다."
```

### 문서 관리

1. **문서 관리 탭** 클릭
2. **📄 문서 업로드** 버튼으로 새 문서 추가
3. 지원 형식: `.txt`, `.pdf`, `.docx`
4. 업로드된 문서는 자동으로 벡터화되어 RAG에 활용

## 시스템 특징

### 1. 자연스러운 대화 흐름
- **Server VAD**: 사용자가 말을 멈추면 자동으로 AI가 응답
- **연속 대화**: 버튼 없이 대화 계속 가능
- **낮은 지연**: 평균 500ms~1초 응답 시간

### 2. 은행 도메인 특화
- **전문 페르소나**: 정중하고 전문적인 은행 상담사 톤
- **정확한 정보**: RAG를 통한 실시간 정보 검색
- **개인정보 보호**: 민감 정보 요청 금지

### 3. Function Calling
- **자동 검색**: 금리, 조건 등 구체적 정보 필요 시 자동 검색
- **컨텍스트 제공**: 검색 결과를 바탕으로 정확한 답변
- **투명성**: 검색 과정이 로그에 기록

## API 엔드포인트

### WebSocket
- `ws://localhost:8000/ws/realtime` - OpenAI Realtime API 프록시

### REST API
- `GET /` - Health check
- `GET /health` - 상세 상태 확인
- `POST /api/documents/upload` - 문서 업로드
- `GET /api/documents` - 문서 목록 조회
- `DELETE /api/documents/{document_id}` - 문서 삭제

### Swagger UI
`http://localhost:8000/docs` - API 문서 및 테스트

## 설정 옵션

`.env` 파일에서 다음을 설정할 수 있습니다:

```env
# OpenAI API
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4

# TTS 음성 선택
TTS_VOICE=alloy  # alloy, echo, fable, onyx, nova, shimmer

# Vector DB
VECTOR_DB_TYPE=chromadb
CHROMA_PERSIST_DIR=./data/chroma

# 임베딩
EMBEDDING_MODEL=text-embedding-3-small

# 서버
HOST=0.0.0.0
PORT=8000
DEBUG=True
```

## 기술적 세부사항

### 오디오 처리
- **샘플레이트**: 24kHz
- **포맷**: PCM16 (16-bit Linear PCM)
- **채널**: Mono (1채널)
- **전송**: Base64 인코딩

### VAD (Voice Activity Detection)
- **타입**: Server-side VAD
- **Threshold**: 0.5
- **Silence Duration**: 500ms
- **Prefix Padding**: 300ms

### RAG 설정
- **Chunk Size**: 1000자
- **Chunk Overlap**: 200자
- **Top-K**: 3개 문서
- **Embedding Dimension**: 1536

## 지식 베이스

기본 제공 은행 문서:

1. **예금상품안내** (1,210자)
   - 정기예금, 자유적금, 정기적금
   - 금리, 우대조건, 필요 서류

2. **대출상품안내** (1,726자)
   - 신용대출, 주택담보대출, 전세자금대출
   - 금리, 한도, 필요 서류

3. **카드상품안내** (1,857자)
   - 신용카드, 체크카드, 법인카드
   - 혜택, 연회비, 발급 조건

4. **계좌및서비스안내** (2,217자)
   - 입출금 통장, 수수료, 인터넷뱅킹
   - 외환, 안전거래, 고객센터

