# 📋 Step 1. 프로젝트 설계 계획서 (`PLAN.md`) — 단어장(VocabBook) FastAPI 웹 애플리케이션

> **과제 출처**: [코디세이-b6-02.md](./코디세이-b6-02.md)  
> **워크플로우 기준**: [PROJECT_WORKFLOW_PROMPT_TEMPLATE.md](./PROJECT_WORKFLOW_PROMPT_TEMPLATE.md)  
> **선택 도메인**: **단어장 (VocabBook)** — 단일 모델(`Word`) 기반 SSR CRUD + 보너스 과제 3종 전체 구현

---

## 1. 프로젝트 개요 및 핵심 목표

- **프로젝트명**: **VocabBook (나만의 단어장)** — FastAPI + SQLAlchemy + Jinja2 SSR 웹 애플리케이션
- **핵심 목표**: 브라우저 요청이 `Router → Service → Repository → SQLite DB`로 전달되었다가 `Pydantic DTO → Jinja2 Template`을 거쳐 HTML 화면으로 돌아오는 전체 웹 아키텍처를 레이어 분리 원칙에 따라 구현한다.
- **개발 환경 & 제약 사항**:
  - Python 3.10+ (현재 환경: Python 3.11.5)
  - **필수 허용 패키지 5종만 사용**: `fastapi`, `uvicorn`, `sqlalchemy`, `jinja2`, `python-multipart` (`requirements.txt` 엄격 준수)
  - 로그인/인증/인가 및 모델 간 연관관계 미구현 (단일 모델 집중)
  - SQLAlchemy ORM 모델을 라우터에서 직접 반환하지 않고 **Pydantic Schema(DTO)**로 분리하여 전달 (권장 사항 적용)

---

## 2. 도메인 모델 설계 (`Word`)

단일 테이블 `words`에 6개 필드(권장 3~6개 범위)를 정의한다.

| 컬럼명 | 타입 | 제약 | 설명 |
| :--- | :--- | :--- | :--- |
| `id` | `Integer` | PK, Auto-increment, Index | 단어 고유 식별자 |
| `term` | `String(100)` | NOT NULL, Index | 영단어 / 학습 단어 (예: `ephemeral`) |
| `part_of_speech` | `String(30)` | NOT NULL, default `"명사"` | 품사 (`명사`, `동사`, `형용사`, `부사`, `숙어`, `기타`) |
| `meaning` | `String(300)` | NOT NULL | 단어의 뜻 (예: `수명이 아주 짧은, 덧없는`) |
| `example` | `Text` | NOT NULL, default `""` | 예문 (선택 입력, 비어 있을 수 있음) |
| `created_at` | `DateTime` | NOT NULL, default UTC/Local | 등록 일시 |

---

## 3. 디렉터리 및 모듈 아키텍처 (SRP 레이어 분리)

```text
codyssey-b6-02/
├── README.md                              # 프로젝트 개요, 설치·실행, 평가자 검증 가이드
├── requirements.txt                       # 필수 5개 패키지 명시
├── .gitignore                             # .venv, __pycache__ 등 제외
├── main.py                                # FastAPI 앱 진입점, 라이프사이클(테이블 생성), 라우터 등록
├── database.py                            # SQLite(database.db) 엔진, SessionLocal, Base, get_db()
├── models/
│   ├── __init__.py
│   └── word.py                            # SQLAlchemy ORM 모델 (Word)
├── schemas/
│   ├── __init__.py
│   └── word.py                            # Pydantic 요청/응답 DTO (WordCreate, WordUpdate, WordRead)
├── repositories/
│   ├── __init__.py
│   └── word_repository.py                 # DB CRUD 및 검색 쿼리 전담 (filter / like)
├── services/
│   ├── __init__.py
│   └── word_service.py                    # 비즈니스 로직, 입력 검증, ORM -> DTO 변환
├── routers/
│   ├── __init__.py
│   ├── home.py                            # GET / 홈 화면 라우터
│   └── words.py                           # /words CRUD, 검색, PRG(303 Redirect) 라우터
├── templates/
│   ├── base.html                          # 공통 레이아웃 및 내장 CSS 스타일
│   ├── home.html                          # GET / 홈 화면 (앱 설명 + 목록/등록 링크)
│   └── words/
│       ├── list.html                      # 목록 + 검색 바 + 결과 카운트
│       ├── detail.html                    # 단건 상세 (전체 필드 + 수정/삭제/목록 버튼)
│       ├── form.html                      # 등록 & 수정 공용 폼 (검증 오류 안내 + 입력값 유지)
│       └── not_found.html                 # 존재하지 않는 ID 접근 시 친절한 404 안내 화면
├── tests/
│   ├── __init__.py
│   ├── test_repository.py                 # SQLite :memory: 저장소 CRUD & 검색 단위 테스트
│   ├── test_service.py                    # Mock Repository 기반 서비스 검증/로직 단위 테스트
│   └── test_routes_asgi.py                # 외부 패키지 없는 ASGI 직접 호출 통합 테스트 (PRG 303, SSR, 404)
├── scripts/
│   ├── generate_diagrams_matplotlib.py    # Matplotlib 고해상도 아키텍처/원리 다이어그램 PNG 생성기
│   ├── verify_requirements.py             # 평가자 원클릭 시각적 검증 러너 (테이블 + JSON 출력)
│   └── build_notebooklm_source.py         # 순수 프로덕션 소스코드 단일 텍스트화 빌더
├── diagrams/                              # Matplotlib 생성 고해상도 PNG 다이어그램
├── study/                                 # 모든 학습/설계/분석 마크다운 문서
│   ├── PLAN.md
│   ├── 스터디.md
│   ├── REPORT.md
│   ├── NOTEBOOKLM_GUIDE.md
│   ├── 핵심_코드_스터디.md
│   ├── 3개월차_주니어_완전정복_가이드.md
│   ├── 코디세이-b6-02.md
│   └── PROJECT_WORKFLOW_PROMPT_TEMPLATE.md
└── NOTEBOOKLM_FULL_SOURCE.txt             # NotebookLM 업로드용 순수 프로덕션 소스 통합본
```

---

## 4. URL 라우팅 및 PRG(Post-Redirect-Get) 설계

| HTTP | URL | 역할 | 응답 방식 |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | 앱 소개 홈 화면 (목록·등록 이동 링크 + 등록된 단어 수 표시) | `TemplateResponse` (`200 OK`) |
| `GET` | `/words` | 단어 목록 조회 + 보너스 검색 (`?q=키워드`) | `TemplateResponse` (`200 OK`) |
| `GET` | `/words/new` | 새 단어 등록 폼 화면 | `TemplateResponse` (`200 OK`) |
| `POST` | `/words/new` | 새 단어 저장 (`Form()` 수신 + 서버 검증) | 성공: `RedirectResponse("/words/{id}", 303)` / 실패: `TemplateResponse` (`422`) |
| `GET` | `/words/{word_id}` | 단어 단건 상세 화면 (전체 필드 + 수정/삭제/목록 이동) | 존재: `TemplateResponse` (`200`) / 없음: `not_found.html` (`404`) |
| `GET` | `/words/{word_id}/edit` | 단어 수정 폼 화면 (기존 값 채움) | 존재: `TemplateResponse` (`200`) / 없음: `not_found.html` (`404`) |
| `POST` | `/words/{word_id}/edit` | 단어 수정 반영 (`Form()` 수신 + 서버 검증) | 성공: `RedirectResponse("/words/{id}", 303)` / 실패: `TemplateResponse` (`422`) |
| `POST` | `/words/{word_id}/delete` | 단어 삭제 처리 | 성공: `RedirectResponse("/words", 303)` / 없음: `not_found.html` (`404`) |

---

## 5. 예외 처리 및 보너스 과제 설계

1. **보너스 1 — 검색 기능 (`GET /words?q=...`)**:
   - 쿼리 파라미터 `q`의 앞뒤 공백을 제거(`strip()`)하고, 값이 있을 때 SQLAlchemy의 `Word.term.ilike(f"%{q}%") | Word.meaning.ilike(f"%{q}%") | Word.example.ilike(f"%{q}%")`로 대소문자 구분 없이 검색한다.
   - 검색 결과가 없어도 에러 없이 "검색 결과가 없습니다" 안내 및 전체 목록 복귀 링크를 제공한다.
2. **보너스 2 — 서버 사이드 입력 검증**:
   - `term`(단어)과 `meaning`(뜻)은 필수값이며 공백만 입력(`"   "`)한 경우도 빈 값으로 간주한다.
   - 길이 제한(`term` ≤ 100자, `meaning` ≤ 300자, `example` ≤ 1000자)과 허용된 품사 목록을 서비스/스키마 계층에서 검증한다.
   - 검증 실패 시 DB에 저장하지 않고, HTTP `422` 상태코드와 함께 기존에 입력한 값을 폼에 유지한 채 필드별/요약 오류 문구를 화면에 표시한다.
3. **보너스 3 — 수정/삭제 UX 개선**:
   - 상세 화면에서 **수정하기**, **삭제하기(확인 대화상자 포함)**, **목록으로** 버튼이 직관적으로 배치되며, 수정·등록 완료 후 상세 화면으로 리다이렉트 시 Flash 느낌의 상태 배너(`?status=created` / `?status=updated`)를 표시해 작업 성공을 즉시 인지할 수 있게 한다.
   - 삭제 완료 후 목록 화면(`/words?status=deleted`)으로 리다이렉트되어 F5 새로고침 시 중복 삭제가 발생하지 않는다.
4. **엣지 케이스 방어**:
   - 존재하지 않는 ID(`999999`, 음수 등) 조회·수정·삭제 시 `404` 전용 안내 화면(`words/not_found.html`) 표시.
   - HTML 특수문자(`<script>`, `&`, `"`)는 Jinja2 자동 이스케이프(Autoescape)로 XSS 원천 차단.
   - Windows 콘솔 UTF-8 한글 출력 및 SQLite 멀티스레드 접근(`check_same_thread=False`) 안전 설정.

---

## 6. 단계별 마일스톤

- **Step 1**: `study/PLAN.md` 수립 완료 및 문서 폴더 정리 (`study/` 분리)
- **Step 2**: `database.py`, `models/`, `schemas/`, `repositories/`, `services/`, `routers/`, `templates/`, `main.py` 구현 + 실제 서버 기동 확인
- **Step 3**: `unittest` 기반 Mock 단위 테스트 + `:memory:` SQLite 저장소 테스트 + ASGI 통합 테스트 작성 (100% 통과)
- **Step 4**: `scripts/generate_diagrams_matplotlib.py`로 고해상도 PNG 다이어그램 생성 + `study/스터디.md` 작성
- **Step 5**: 엣지 케이스 점검 + `study/REPORT.md` + `scripts/verify_requirements.py` + `README.md` 작성
- **Step 6 & 7**: 전 프로덕션 소스 파일 1차/2차 2단 주석 추가 → `scripts/build_notebooklm_source.py` 실행하여 `NOTEBOOKLM_FULL_SOURCE.txt` 생성 + `study/NOTEBOOKLM_GUIDE.md` 작성
- **Step 8 & 9**: `study/핵심_코드_스터디.md` + `study/3개월차_주니어_완전정복_가이드.md` 작성 및 최종 전수 검증
