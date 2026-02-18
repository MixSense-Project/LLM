# MixSense AI Search (LLM Intent Parser + Catalog Engine)

이 레포는 MixSense의 “AI Search”를 **서비스용으로 안전하게** 구현한 참조 구현입니다.

- LLM은 추천을 “결정”하지 않습니다.  
  사용자 자연어를 **DB 실행 가능한 JSON 조건(필터/가중치)** 으로 바꾸는 **Intent Parser** 역할만 합니다.
- 실제 후보 생성/랭킹은 **카탈로그 엔진**이 `track_id` 단위로 **결정론적**으로 수행합니다.
- 결과 UI는 **카드 형태**로 **썸네일 + 곡 제목 + 아티스트** 3개만 표시합니다.
- 재생은 저작권 이슈를 피하기 위해 **YouTube로 이동**합니다.
- “이 노래 뭐야?” / 가사 일부 / 의성어 입력은 할루시네이션 위험이 크므로  
  **YouTube 검색 후보 Top 3** 를 보여주는 방식으로 처리합니다.

## UX 규칙 (코드에 고정)

- 추천/탐색 질의: 기본 **5개**
- 식별 질의(“이 노래 뭐야?”): **Top 3 cap**
  - 사용자가 “10개”를 말해도 식별은 **최대 3개**까지만 보여줍니다.

## 빠른 실행 (macOS / Cursor)

### 1) 라이브러리 설치
```bash
python3 -m pip install -U pip
pip install -r requirements.txt
```

### 2) 환경변수 설정 (.env)
```bash
cp .env.example .env
```

`.env`를 열어서 아래를 채우세요:
```bash
OPENAI_API_KEY="너의 OpenAI API Key"
MIXSENSE_OPENAI_MODEL="gpt-4o-mini"
# 선택(권장): YouTube 외부 결과를 카드(썸네일/제목/채널)로 띄우려면 필요
YOUTUBE_API_KEY="너의 YouTube Data API Key"
```

### 3) Streamlit UI 실행
```bash
python3 -m streamlit run streamlit_app.py
```

브라우저: `http://localhost:8501`

## 사용 예시

- “오늘 같이 햇빛 좋은 날 듣기 좋은 노래 추천해줘”
- “비 오는 날 드라이브 R&B 잔잔한”
- “노래 시작할 때 아아아… 다메다메다메 하는 노래 뭐야?”

→ 결과는 카드(썸네일/제목/아티스트)만 나오고, 클릭하면 YouTube로 이동합니다.

## 폴더 구조

```
mixsense-llm-ai-search/
  streamlit_app.py                 # UI (카드)
  run_local.py                     # CLI 데모(선택)
  src/mixsense_ai_search/          # 엔진/파서 코드
  mixsense_outputs/                # 로컬 자산(카탈로그 + taxonomy)
  .env.example                     # 예시 환경변수 (.env는 커밋 금지)
  requirements.txt
```

## 데이터/보안 주의

- 이 레포는 로컬 데모용으로 `mixsense_outputs/prepared_catalog.pkl` 등을 포함합니다.
- 하지만 아래처럼 **개인 로그/원본 덤프 데이터는 절대 커밋하면 안 됩니다**:
  - `StreamingHistory*.csv`, 플레이리스트 export 등  
  `.gitignore`가 기본적으로 막아줍니다.

## “가사 일부만 말하면 정답을 딱 말해줘”에 대한 현실적 처리

LLM 단독으로 “정답을 단정”하게 하면 서비스 사고(그럴듯한 오답)가 납니다.  
그래서 v1에서는:

- LLM: 검색어 정리(refine)
- YouTube 검색: 후보 생성
- UI: **Top 3 후보를 사용자에게 보여주고 클릭**하게 함

이 구조가 가장 안전합니다.

---

추가로 Cursor 실행 가이드는 **README_CURSOR_KO.md** 참고.
