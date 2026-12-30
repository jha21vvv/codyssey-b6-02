# 🎧 Google NotebookLM 학습 & Audio Overview 팟캐스트 기획서 (`NOTEBOOKLM_GUIDE.md`)

> ## ✅ [필독] NotebookLM 업로드 추천 소스 체크리스트 (Upload These Files)
> Google NotebookLM은 `.py` 확장자 직접 업로드를 지원하지 않으므로, 아래 **5개 파일**을 그대로 업로드하세요.
> - [ ] `NOTEBOOKLM_FULL_SOURCE.txt` — 순수 프로덕션 소스코드 8개 파일 통합본 (1·2차 2단 주석 포함, 프로젝트 루트 위치)
> - [ ] `study/스터디.md` — 과제 요구사항 100% 원문 + 1:1 구현 매핑표 + 비유 해설
> - [ ] `study/REPORT.md` — 아키텍처 의사결정, 엣지 케이스 7선, 테스트 벤치마크 리포트
> - [ ] `study/핵심_코드_스터디.md` — 핵심 코드 8선 단어분해 + 일상 비유 학습서
> - [ ] `study/3개월차_주니어_완전정복_가이드.md` — 전문용어 선(先)정의 + 차트 해독 + 초보자 Q&A 완전해설서

---

## 1. 팟캐스트 기획 개요 (2인 호스트 대화 컨셉)

- **호스트 A (시니어 웹 아키텍트)**: "왜 코드를 한 파일에 다 안 쓰고 4개 폴더로 나눴는지", "왜 302 대신 303 Redirect를 쓰는지"를 실무 장애 사례와 함께 명쾌하게 짚어줍니다.
- **호스트 B (3개월 차 주니어 멘토)**: 초보자가 막히는 지점("ORM이랑 DTO가 뭐가 다른가요?", "`yield db`는 왜 return이 아닌가요?")을 대신 질문하고, 식당(홀 매니저·주방장·창고 담당자) 비유로 정리해 줍니다.

---

## 2. 호스트 대화 유도용 핵심 질문 리스트

1. "FastAPI는 파일 하나(`main.py`)에도 다 짤 수 있는데, 굳이 `routers`, `services`, `repositories`, `models`, `schemas`로 5개 층을 나눈 진짜 이유가 뭔가요?"
2. "단어를 등록하고 바로 HTML을 돌려주면 편할 텐데, 왜 굳이 `303 See Other`로 리다이렉트(PRG 패턴)를 한 번 더 거치나요?"
3. "SQLAlchemy `Word` 객체를 그대로 템플릿에 넘기면 안 되나요? 왜 서비스 계층에서 굳이 `WordRead` Pydantic DTO로 한 번 더 옮겨 담았나요?"
4. "`get_db()` 함수에 `return db` 대신 `yield db`와 `finally: db.close()`를 쓴 이유는 무엇이고, 이게 테스트할 때 어떻게 마법처럼 쓰이나요?"
5. "HTML 입력창에 `required`를 붙였는데도 왜 서버(Pydantic `WordCreate`)에서 `strip()`과 빈 값 검사를 한 번 더 하나요?"

---

## 3. 핵심 기술적 결정 3가지 & 일상 비유 모음

| 기술적 결정 | 한 줄 핵심 | 일상 비유 |
| :--- | :--- | :--- |
| **4계층 분리 + DTO** | Router(HTTP) · Service(검증/변환) · Repository(DB) · DTO(출력 계약) 분리 | 홀 매니저(Router)는 주문·서빙만, 주방장(Service)은 검사·플레이팅만, 창고 담당자(Repository)는 냉장고 관리만 전담 |
| **PRG (`303 See Other`)** | POST 쓰기 직후 브라우저의 마지막 요청을 안전한 GET으로 전환 | 주문서 제출 후 "3번 테이블로 가서 영수증 보세요"라고 자리를 옮겨주어, 새로고침(F5)해도 중복 결제가 안 됨 |
| **`Depends(get_db)` + `yield`** | 요청당 세션 1개 생성 → 응답 후 예외 여부와 무관하게 `db.close()` 자동 보장 | 도서관 열람실 키 대여 데스크 — 다 쓰면 무조건 반납되어 자리가 고갈(Connection Leak)되지 않음 |

---

## 4. 3개월 차 주니어가 반드시 깨달아야 할 청취 포인트 3가지

1. **프레임워크가 바뀌어도 사고방식은 같다**: Django, Flask, Spring, NestJS 어디로 가든 `Router(Controller) → Service → Repository → DB` 구조와 `PRG` 패턴은 그대로 통용됩니다.
2. **프론트엔드 검증은 편의, 백엔드 검증은 보안**: 브라우저 `required`는 1초 만에 우회 가능하므로, 진짜 데이터 무결성은 서버의 Pydantic 검증기가 지킵니다.
3. **테스트 가능한 설계가 좋은 설계다**: `Depends(get_db)` 덕분에 실제 `database.db`를 1바이트도 건드리지 않고 0.3초 만에 14개 전체 테스트를 돌릴 수 있었습니다.

---

## 5. NotebookLM Audio Overview 복사용 커스텀 프롬프트

### 🇰🇷 한국어 전용 프롬프트 (Customize Audio Overview에 그대로 붙여넣기)
```text
이 팟캐스트는 코딩 3개월 차 주니어 개발자가 이동 중에 귀로 들으며 FastAPI + SQLAlchemy + Jinja2 SSR 단어장 프로젝트(VocabBook)의 핵심 원리를 완전히 이해할 수 있도록 제작해 주세요.

[진행 규칙]
1. 두 명의 호스트(시니어 아키텍트와 친절한 주니어 멘토)가 자연스러운 한국어로 대화합니다.
2. 전문용어(ORM, DTO, PRG 303, Depends 의존성 주입, ilike, 422 상태코드, XSS Autoescape)가 나올 때마다 반드시 식당(홀 매니저·주방장·창고 담당자)이나 도서관 키 대여 같은 일상 비유로 먼저 쉽게 풀어 설명해 주세요.
3. 반드시 다음 4가지 흐름을 순서대로 다뤄주세요:
   - ① 브라우저 요청이 Router -> Service -> Repository -> SQLite DB를 거쳐 HTML로 돌아오는 여정
   - ② POST 후 바로 렌더링할 때 F5를 누르면 생기는 대참사와 303 PRG 패턴의 해결 원리
   - ③ get_db()의 yield + finally가 DB 연결 누수를 막고 테스트를 쉽게 만드는 원리
   - ④ 보너스 과제(ilike 다중 검색, 서버 사이드 422 검증 및 입력값 유지)가 실무에서 중요한 이유
4. 마지막에 청취자가 면접이나 코드 리뷰에서 1분 안에 설명할 수 있도록 핵심 3줄 요약을 정리해 주세요.
```

### 🇺🇸 English Prompt (For English Audio Overview)
```text
Create an engaging deep-dive podcast for a 3-month junior developer who wants to master how a layered FastAPI + SQLAlchemy + Jinja2 SSR web application (VocabBook) works end-to-end.

[Guidelines]
1. Two hosts: a seasoned backend architect and an empathetic junior mentor.
2. Before using any jargon (ORM, Pydantic DTO, PRG 303 See Other, FastAPI Depends with yield/finally, SQLAlchemy ilike, HTTP 422, Jinja2 Autoescape), explain it with a concrete everyday analogy (such as a restaurant's waiter, chef, and pantry manager, or a library key desk).
3. Walk through four core themes:
   - The full lifecycle of a browser request from Router -> Service -> Repository -> SQLite database.db -> Jinja2 HTML.
   - Why POST-Redirect-GET with HTTP 303 prevents duplicate writes on F5 refresh.
   - How dependency injection (`Depends(get_db)`) prevents connection leaks and enables fast zero-cost in-memory tests.
   - How server-side validation (HTTP 422 preserving user input) and multi-column `ilike` search elevate UX and data integrity.
4. Close with a crisp 3-bullet takeaway the listener can recite in an interview or code review.
```
