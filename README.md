# 📖 VocabBook — 나만의 단어장 (FastAPI + SQLAlchemy + Jinja2 SSR)

FastAPI와 SQLAlchemy, Jinja2를 활용해 **브라우저 요청 → 라우터 → 서비스 → 저장소 → SQLite DB → Pydantic DTO → Jinja2 SSR HTML**의 전체 웹 애플리케이션 흐름을 레이어 분리 아키텍처로 구현한 단일 도메인(`Word`) CRUD 웹 서비스입니다.

---

## ✨ 주요 기능

- **홈 화면 (`GET /`)**: 서비스 소개, 현재 저장된 단어 수, 단어 목록·등록 화면 이동 링크 제공
- **단어장 CRUD (단일 모델 `Word`, 6개 필드)**: `id`, `term`(단어), `part_of_speech`(품사), `meaning`(뜻), `example`(예문), `created_at`(등록일시)
  - 목록 조회 (`GET /words`), 단건 상세 (`GET /words/{id}`), 등록 (`GET/POST /words/new`), 수정 (`GET/POST /words/{id}/edit`), 삭제 (`POST /words/{id}/delete`)
  - 존재하지 않는 ID 접근 시 친절한 `404` 안내 화면(`templates/words/not_found.html`) 표시
- **PRG (Post → 303 Redirect → Get) 패턴**: 등록·수정·삭제 후 `RedirectResponse(..., status_code=303)` 적용으로 F5 새로고침 중복 요청 원천 차단
- **보너스 과제 3종 전체 구현**:
  1. **검색 기능**: `GET /words?q=키워드` — 단어·뜻·예문 3개 컬럼 대소문자 무시(`ilike`) 필터링
  2. **서버 사이드 검증**: 필수값 누락/공백/길이 초과/허용 외 품사 차단 + `422` 안내 문구 + 기존 입력값 유지
  3. **수정/삭제 UX 개선**: 상세 화면 원클릭 수정·삭제(확인창 포함)·목록 이동 + 완료 상태 배너(`?status=...`)

---

## 🏗️ 아키텍처 한눈에 보기

![VocabBook 레이어 분리 아키텍처](diagrams/01_layered_architecture.png)

![PRG 패턴 비교](diagrams/02_prg_pattern_flow.png)

---

## 📂 프로젝트 구조

```text
codyssey-b6-02/
├── README.md                              # 실행 및 평가자 검증 가이드
├── requirements.txt                       # 필수 허용 패키지 5종만 명시
├── main.py                                # FastAPI 앱 진입점 및 라우터 등록
├── database.py                            # SQLite(database.db) 엔진, SessionLocal, get_db()
├── database.db                            # SQLite 데이터베이스 파일 (서버 실행 시 자동 생성)
├── models/word.py                         # SQLAlchemy ORM 모델 (Word)
├── schemas/word.py                        # Pydantic 요청/응답 DTO (WordCreate, WordUpdate, WordRead)
├── repositories/word_repository.py        # DB CRUD 및 ilike 검색 쿼리 전담
├── services/word_service.py               # 비즈니스 로직, 검증, ORM -> DTO 변환
├── routers/
│   ├── home.py                            # GET / 홈 화면
│   └── words.py                           # /words CRUD, 검색, PRG(303) 처리
├── templates/                             # Jinja2 SSR HTML 템플릿
│   ├── base.html
│   ├── home.html
│   └── words/ (list.html, detail.html, form.html, not_found.html)
├── tests/                                 # 표준 unittest 기반 단위/통합 테스트 (14개)
├── scripts/                               # 다이어그램 생성기, 평가자 검증 러너, NotebookLM 빌더
├── diagrams/                              # Matplotlib 고해상도 아키텍처 PNG 다이어그램 (5종)
├── study/                                 # 설계서(PLAN), 스터디, REPORT, NotebookLM 가이드, 완전정복 가이드
└── NOTEBOOKLM_FULL_SOURCE.txt             # NotebookLM 학습용 순수 프로덕션 소스 통합 텍스트
```

---

## 🚀 설치 및 실행 방법 (Windows PowerShell 기준)

### 1. Python 가상환경 생성 및 활성화 (Python 3.10+)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2. 필수 패키지 설치
```powershell
pip install -r requirements.txt
```
> `requirements.txt`에는 과제 제약 사항인 `fastapi`, `uvicorn`, `sqlalchemy`, `jinja2`, `python-multipart` 5개 패키지만 포함되어 있습니다.

### 3. FastAPI 서버 실행
```powershell
uvicorn main:app --reload
```
- 정상 기동 로그: `Uvicorn running on http://127.0.0.1:8000`
- 브라우저에서 **`http://localhost:8000`** 접속

### 4. SQLite DB(`database.db`) 저장 데이터 직접 확인 (Python 스크립트)
```powershell
.\.venv\Scripts\python.exe -c "import sqlite3; conn=sqlite3.connect('database.db'); print(conn.execute('SELECT id, term, part_of_speech, meaning FROM words').fetchall()); conn.close()"
```

---

## 📚 학습 문서 안내 (`study/`)

- [설계 계획서 (`study/PLAN.md`)](study/PLAN.md)
- [요구사항 1:1 검증 및 스터디 (`study/스터디.md`)](study/스터디.md)
- [세부 엔지니어링 리포트 (`study/REPORT.md`)](study/REPORT.md)
- [NotebookLM 팟캐스트 가이드 (`study/NOTEBOOKLM_GUIDE.md`)](study/NOTEBOOKLM_GUIDE.md)
- [핵심 코드 8선 단어분해·비유 스터디 (`study/핵심_코드_스터디.md`)](study/핵심_코드_스터디.md)
- [3개월 차 주니어 완전정복 가이드 (`study/3개월차_주니어_완전정복_가이드.md`)](study/3개월차_주니어_완전정복_가이드.md)

---

## 🧪 평가자 원클릭 요구사항 검증 공간

아래 명령어를 복사·붙여넣기하여 실행하면 의존성 제약, 레이어 구조, `database.db` 영속성, 홈/CRUD/PRG 303/검색/서버 검증 422/404 처리 및 14개 자동화 테스트 통과 여부를 즉시 시각적으로 검증할 수 있습니다.

### 1. 단위·통합 테스트 전체 실행
```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

### 2. 평가자 원클릭 요구사항 시각적 검증 러너 실행
```powershell
.\.venv\Scripts\python.exe scripts/verify_requirements.py
```
> JSON 결과만 필요할 경우: `.\.venv\Scripts\python.exe scripts/verify_requirements.py --json`

### 실제 콘솔 및 JSON 출력 예시
```text
==============================================================================
  VocabBook (codyssey-b6-02) 요구사항 자동 검증 리포트
==============================================================================
 01. [PASS] 의존성 제약 (필수 5개 패키지)                    | 명시된 패키지(5개): fastapi, jinja2, python-multipart, sqlalchemy, uvicorn
 02. [PASS] 레이어 분리 디렉터리 구조                       | 모든 레이어 디렉터리 존재
 03. [PASS] SQLite database.db 영속 저장 확인              | database.db 확인 완료 (words 테이블 레코드 3건)
 04. [PASS] GET / 홈 화면 & 링크 2개 이상                  | HTTP 200
 05. [PASS] [보너스 2] 서버 사이드 필수값 검증             | HTTP 422 오류 안내 렌더링
 06. [PASS] POST /words/new 등록 + PRG 303                 | HTTP 303 -> /words/1?status=created
 07. [PASS] GET /words/{id} 상세 + 수정/삭제 UX            | HTTP 200 전체 필드 및 버튼 확인
 08. [PASS] [보너스 1] GET /words?q= 검색 필터링           | HTTP 200 '명쾌' -> lucid 매칭
 09. [PASS] POST /words/{id}/edit 수정 + PRG 303           | HTTP 303 -> /words/1?status=updated
 10. [PASS] POST /words/{id}/delete 삭제(303) + 404 안내   | 삭제 303 -> 재조회 404
 11. [PASS] 자동화 단위/통합 테스트 스위트                 | 14개 테스트 통과 (0.28s)
------------------------------------------------------------------------------
 총 결과: 11/11 통과 (100.0%) | 소요 시간: 0.35s
==============================================================================

[JSON 요약]
{
  "project": "VocabBook (codyssey-b6-02)",
  "passed": 11,
  "total": 11,
  "pass_rate_percent": 100.0,
  "elapsed_seconds": 0.35,
  "all_passed": true
}
```
