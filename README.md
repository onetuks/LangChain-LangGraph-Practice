# 스마트 회의실 예약 시스템 🏢

이 프로젝트는 **LangChain**과 **LangGraph**를 활용하여 구축된 **스마트 회의실 예약 시스템**입니다. 사용자의 요청을 이해하고, 대화 맥락을 관리하며, 다양한 LLM(Google Gemini, OpenAI GPT, Anthropic Claude)을 사용하여 예약 로직을 처리하는 지능형 에이전트를 구현하는 방법을 보여줍니다.

## 주요 기능 ✨

*   **회의실 추천**: 사용자의 요구사항(인원 수, 장비 등)에 맞춰 최적의 회의실을 추천합니다.
*   **다양한 상호작용 모드**:
    *   **기본 호출 (Basic Invoke)**: 단일 요청 처리.
    *   **배치 처리 (Batch Processing)**: 여러 요청을 동시에 처리.
    *   **스트리밍 (Streaming)**: 실시간 응답 생성.
    *   **기억하기 (Chat with Memory)**: LangChain Memory를 사용하여 이전 대화 맥락을 기억하고 응답.
    *   **LangGraph 에이전트**: 상태(State) 관리와 조건부 라우팅(예: 예약 불가 시 대안 제시)을 통한 고급 로직 처리.
*   **멀티 모델 지원**:
    *   Google Gemini (`gemini-1.5-flash`)
    *   OpenAI GPT (`gpt-4o-mini`)
    *   Anthropic Claude (`claude-3-haiku`)
*   **Streamlit UI**: 에이전트와 쉽게 상호작용할 수 있는 웹 인터페이스 제공.

## 프로젝트 구조 📂

```
ax-test/
├── langchain/              # LangChain 구현 코드
│   ├── basic_reservation.py
│   ├── batch_reservation.py
│   ├── stream_reservation.py
│   ├── reservation_service.py
│   └── chat_reservation.py
├── lang_graph/             # LangGraph 구현 코드
│   └── graph_reservation.py
├── streamlit_app.py        # 메인 Streamlit 애플리케이션
├── requirements.txt        # 프로젝트 의존성 목록
└── .env                    # 환경 변수 (API 키 설정)
```

## 설치 및 실행 방법 ⚙️

1.  **저장소 복제 (Clone)**
    ```bash
    git clone <repository-url>
    cd ax-test
    ```

2.  **가상 환경 생성 (권장 사항)**
    ```bash
    python -m venv .venv
    source .venv/bin/activate  # Windows의 경우: .venv\Scripts\activate
    ```

3.  **의존성 패키지 설치**
    ```bash
    pip install -r requirements.txt
    ```

4.  **환경 변수 설정**
    프로젝트 루트 디렉토리에 `.env` 파일을 생성하고 API 키를 입력하세요:
    ```env
    OPENAI_API_KEY=your_openai_api_key
    GOOGLE_API_KEY=your_google_api_key
    ANTHROPIC_API_KEY=your_anthropic_api_key
    
    # 모델 설정 (LangGraph용)
    CLAUDE_MODEL=claude-3-haiku-20240307
    TEMPERATURE=0
    ```

## 사용 방법 🚀

Streamlit 애플리케이션을 실행합니다:

```bash
streamlit run streamlit_app.py
```

브라우저가 자동으로 열리며 `http://localhost:8501` 주소로 접속됩니다.

## 작동 원리 🧠

### LangChain 구현
*   `PromptTemplate`과 `LCEL` (LangChain Expression Language)을 사용하여 체인(Chain)을 구성했습니다.
*   "Chat with Memory" 모드에서는 `ChatMessageHistory`와 `RunnableWithMessageHistory`를 사용하여 대화 기록을 관리합니다.

### LangGraph 구현
*   `StateGraph`와 사용자 정의 `ReservationState`를 정의하여 상태를 관리합니다.
*   **노드 (Nodes)**:
    *   `analyze_request`: 사용자 의도 분류 (예약 vs 대화).
    *   `book_room`: 예약 로직 처리.
    *   `suggest_alternative`: 요청한 방이 예약된 경우 대안 제시.
    *   `general_chat`: 일반적인 대화 처리.
*   **조건부 엣지 (Conditional Edges)**: 분석 결과 및 회의실 가용 여부에 따라 흐름을 제어합니다.
*   **MemorySaver**: 대화 세션 동안 상태(State)를 메모리에 유지합니다.

## 라이선스 📝

이 프로젝트는 교육 목적으로 작성되었습니다.
