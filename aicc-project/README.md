# AICC - AI 실시간 상담 시스템

OpenAI의 STT/TTS와 RAG를 결합한 실시간 음성 상담 시스템입니다.

## 주요 기능

- 🎤 **실시간 음성 인식** - OpenAI Whisper 기반 STT
- 🔊 **자연스러운 음성 합성** - OpenAI TTS
- 📚 **RAG 기반 지식 검색** - ChromaDB를 활용한 문서 검색
- 🤖 **LangGraph Orchestration** - 복잡한 워크플로우 관리
- 💬 **WebSocket 실시간 통신** - 지연 없는 양방향 통신

## 시스템 아키텍처

```
┌─────────────────────────────────────────────────┐
│                  Frontend (React)                │
│              WebSocket + Web Audio               │
└────────────────┬────────────────────────────────┘
                 │
┌────────────────▼────────────────────────────────┐
│           Backend (FastAPI)                      │
│  ┌────────────────────────────────────────────┐ │
│  │  STT Service (OpenAI Whisper)              │ │
│  └───────────┬────────────────────────────────┘ │
│              │                                   │
│  ┌───────────▼────────────────────────────────┐ │
│  │  LangGraph Agent                           │ │
│  │  - RAG Service (ChromaDB + OpenAI)         │ │
│  │  - LLM (GPT-4)                             │ │
│  └───────────┬────────────────────────────────┘ │
│              │                                   │
│  ┌───────────▼────────────────────────────────┐ │
│  │  TTS Service (OpenAI TTS)                  │ │
│  └────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────┘
```

## 기술 스택

### Backend
- **Framework**: FastAPI
- **LLM Orchestration**: LangGraph
- **Vector DB**: ChromaDB
- **STT**: OpenAI Whisper
- **TTS**: OpenAI TTS
- **LLM**: GPT-4

### Frontend
- **Framework**: React
- **Build Tool**: Vite
- **Communication**: WebSocket API
- **Audio**: Web Audio API

## 프로젝트 구조

```
aicc-project/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── websocket.py      # WebSocket 핸들러
│   │   │   └── routes.py         # REST API 라우트
│   │   ├── services/
│   │   │   ├── stt_service.py    # 음성 인식
│   │   │   ├── tts_service.py    # 음성 합성
│   │   │   └── rag_service.py    # RAG 검색
│   │   ├── langgraph/
│   │   │   ├── graph.py          # 워크플로우 정의
│   │   │   ├── nodes.py          # 노드 구현
│   │   │   └── state.py          # 상태 관리
│   │   ├── models/               # 데이터 모델
│   │   └── config.py             # 설정
│   ├── requirements.txt
│   └── main.py
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   └── VoiceConsultation.jsx
│   │   ├── services/
│   │   │   └── websocket.js
│   │   ├── App.jsx
│   │   └── main.jsx
│   └── package.json
├── data/
│   └── documents/                # 상담 지식 베이스
├── .env.example
└── README.md
```

## 설치 및 실행

### 1. 환경 설정

```bash
# 레포지토리 클론 (또는 프로젝트 폴더로 이동)
cd aicc-project

# 환경 변수 설정
cp .env.example .env
# .env 파일을 열어서 OPENAI_API_KEY를 설정하세요
```

### 2. 백엔드 설정

```bash
cd backend

# Python 가상환경 생성
python -m venv venv

# 가상환경 활성화
source venv/bin/activate  # Mac/Linux
# venv\Scripts\activate   # Windows

# 의존성 설치
pip install -r requirements.txt

# 서버 실행
python main.py
```

백엔드 서버가 `http://localhost:8000`에서 실행됩니다.

### 3. 프론트엔드 설정

```bash
cd frontend

# 의존성 설치
npm install

# 개발 서버 실행
npm run dev
```

프론트엔드가 `http://localhost:3000`에서 실행됩니다.

## 사용 방법

### 1. 문서 업로드 (선택사항)

상담에 사용할 지식 베이스를 업로드합니다:

```bash
# API를 통한 문서 업로드
curl -X POST "http://localhost:8000/api/documents/upload" \
  -F "file=@your_document.txt"
```

또는 브라우저에서 `http://localhost:8000/docs`의 Swagger UI를 통해 업로드할 수 있습니다.

### 2. 실시간 상담 시작

1. 브라우저에서 `http://localhost:3000` 접속
2. "녹음" 버튼 클릭 (마이크 권한 허용 필요)
3. 질문 말하기
4. "중지" 버튼 클릭
5. AI의 음성 응답 청취

### 3. 워크플로우

```
사용자 음성 입력
    ↓
OpenAI Whisper (STT)
    ↓
텍스트 추출
    ↓
LangGraph Agent
    ├─→ RAG 검색 (ChromaDB)
    └─→ LLM 응답 생성 (GPT-4)
    ↓
응답 텍스트
    ↓
OpenAI TTS
    ↓
음성 출력
```

## API 엔드포인트

### WebSocket
- `ws://localhost:8000/ws/conversation` - 실시간 음성 상담

### REST API
- `GET /` - Health check
- `POST /api/query` - 텍스트 기반 쿼리
- `POST /api/documents/upload` - 문서 업로드
- `GET /api/documents` - 문서 목록 조회
- `DELETE /api/documents/{document_id}` - 문서 삭제

Swagger UI: `http://localhost:8000/docs`

## 설정 옵션

`.env` 파일에서 다음 옵션을 설정할 수 있습니다:

```env
# LLM 모델 선택
OPENAI_MODEL=gpt-4  # 또는 gpt-3.5-turbo

# TTS 음성 선택
TTS_VOICE=alloy  # alloy, echo, fable, onyx, nova, shimmer

# Vector DB 선택
VECTOR_DB_TYPE=chromadb  # chromadb, pinecone, qdrant

# 임베딩 모델
EMBEDDING_MODEL=text-embedding-3-small  # 또는 text-embedding-3-large
```

## 개발 로드맵

### Phase 1: 기본 기능 ✅
- [x] 프로젝트 구조 생성
- [x] STT/TTS 통합
- [x] RAG 시스템 구축
- [x] LangGraph 워크플로우
- [x] 프론트엔드 UI

### Phase 2: 고급 기능 (예정)
- [ ] 실시간 스트리밍 STT/TTS
- [ ] 대화 히스토리 관리
- [ ] 다중 언어 지원
- [ ] 감정 분석 통합

### Phase 3: 최적화 (예정)
- [ ] 지연 시간 최적화
- [ ] 캐싱 전략
- [ ] 부하 테스트
- [ ] 프로덕션 배포

## 문제 해결

### 마이크 권한 오류
브라우저 설정에서 마이크 접근 권한을 허용해주세요.

### WebSocket 연결 실패
- 백엔드 서버가 실행 중인지 확인
- 방화벽 설정 확인

### OpenAI API 오류
- `.env` 파일의 `OPENAI_API_KEY`가 올바른지 확인
- API 사용 한도 확인

## 라이선스

MIT License

## 기여

이슈 및 풀 리퀘스트를 환영합니다!
