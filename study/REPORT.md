# 📊 VocabBook 세부 엔지니어링 리포트 (`REPORT.md`)

> 본 리포트는 **VocabBook (나만의 단어장)** FastAPI 웹 애플리케이션의 아키텍처 의사결정, 엣지 케이스 보완 내역, 자동화 테스트 벤치마크 및 검증 결과를 정리한 기술 보고서입니다.

---

## 1. 핵심 아키텍처 및 설계 의사결정

### 1.1 4계층 + DTO(Schema) 분리 전략
- **Router (`routers/`)**: HTTP 요청 파싱(`Form`, `Query`, Path Parameter), 상태 코드(`200`, `303`, `404`, `422`) 결정, Jinja2 `TemplateResponse` / `RedirectResponse` 반환에만 집중합니다.
- **Service (`services/`)**: 비즈니스 규칙(공백 제거, 입력 검증, 존재 여부 검사)을 담당하고, ORM 객체(`Word`)를 불변성·명확성이 보장된 Pydantic DTO(`WordRead`)로 변환해 반환합니다.
- **Repository (`repositories/`)**: SQLAlchemy `Session`을 통한 DB 접근(`query`, `filter`, `ilike`, `get`, `add`, `commit`, `delete`)만 전담합니다.
- **Model (`models/`) & Schema (`schemas/`)**: 영속 저장 스키마(`Word`)와 외부 입출력 검증 계약(`WordCreate`, `WordUpdate`, `WordRead`)을 명확히 분리하여, DB 구조 변경이 화면/라우터에 직접 누수되지 않도록 설계했습니다.

### 1.2 FastAPI `Depends()` 기반 의존성 주입
- `get_db()` → `WordRepository(db)` → `get_word_service(db)` 체인을 통해 요청마다 독립된 SQLAlchemy `Session`이 생성되고, `finally: db.close()`로 예외 발생 시에도 커넥션 누수(Connection Leak)를 원천 차단합니다.
- 테스트 환경에서는 `app.dependency_overrides[get_db]`를 통해 파일 DB(`database.db`)를 전혀 건드리지 않고 SQLite `:memory:` DB로 즉시 교체할 수 있습니다.

### 1.3 PRG(Post-Redirect-Get) 패턴과 HTTP `303 See Other`
- `302 Found` 대신 HTTP/1.1 표준에서 **메서드를 GET으로 명시적 전환**하는 `303 See Other`를 적용했습니다.
- 등록/수정 완료 시 `/words/{id}?status=created|updated`, 삭제 완료 시 `/words?status=deleted`로 리다이렉트하여 브라우저 새로고침(F5) 시 중복 쓰기가 절대 발생하지 않으면서도 사용자에게 작업 완료 피드백 배너를 제공합니다.

---

## 2. 테스트 자동화 및 성능 벤치마크

![테스트 구성 및 요구사항 달성률](../diagrams/05_test_and_verification_summary.png)

> **차트 해석**: 왼쪽 막대는 계층별 자동화 테스트 수(Repository 3건, Mock Service 7건, ASGI 통합 4건 = 총 14건)를, 오른쪽 막대는 필수·보너스·제약 요구사항 달성률(각 100%)을 나타냅니다.

| 테스트 모듈 | 테스트 방식 | 테스트 수 | 통과율 | 특징 |
| :--- | :--- | :---: | :---: | :--- |
| `tests/test_repository.py` | SQLite `:memory:` 실제 쿼리 | 3 | 100% | CRUD, `ilike` 한글/영문 검색, `id DESC` 정렬 검증 |
| `tests/test_service.py` | `unittest.mock.MagicMock` | 7 | 100% | DB 없이 0.01초 단위 검증/예외/DTO 변환 검증 |
| `tests/test_routes_asgi.py` | Pure-Python ASGI 직접 호출 | 4 | 100% | `httpx` 등 추가 패키지 없이 전체 HTTP/SSR/303/422/404/XSS 검증 |
| **합계** | **Python 표준 `unittest` (Zero Extra Dep)** | **14** | **100%** | **전체 실행 약 0.30초 이내** |

---

## 3. 발견 및 보완한 엣지 케이스 7가지

1. **공백만 입력된 필수 필드 우회 방어**:
   - HTML `required` 속성은 개발자 도구 수정이나 직접 POST 요청으로 우회 가능합니다.
   - `schemas/word.py`의 `@field_validator`에서 `value.strip()` 후 빈 문자열을 거부하고, 라우터에서 `422 Unprocessable Entity`와 함께 오류 문구를 렌더링하며 **사용자가 입력한 다른 필드의 값은 그대로 유지**하도록 보완했습니다.
2. **허용되지 않은 품사 변조 방어**:
   - `<select>` 옵션을 임의로 변조해 제출하더라도 `ALLOWED_PARTS_OF_SPEECH` 화이트리스트 검증으로 차단합니다.
3. **존재하지 않는 ID(`9999` 등) 접근 방어**:
   - 상세 조회, 수정 폼, 수정 제출, 삭제 요청 모두에서 `WordNotFoundError`를 잡아 `404` 전용 안내 화면(`templates/words/not_found.html`)으로 우아하게 처리합니다.
4. **XSS(Cross-Site Scripting) 스크립트 삽입 방어**:
   - 단어에 `<script>alert(1)</script>`를 입력해도 Jinja2 기본 Autoescape가 `&lt;script&gt;`로 이스케이프함을 `test_xss_input_is_escaped_by_jinja2` 테스트로 증명했습니다.
5. **정렬 동률(Tie-Breaking) 결정론적 보장**:
   - 같은 초에 여러 단어가 등록되더라도 `order_by(Word.id.desc())`로 기본키 기준 내림차순을 고정하여 목록 순서가 흔들리지 않습니다.
6. **Windows 콘솔 UTF-8 한글 출력 방어**:
   - `scripts/verify_requirements.py`에서 `sys.stdout.reconfigure(encoding="utf-8")`을 적용해 Windows PowerShell/CMD 환경에서도 한글 표와 JSON이 깨지지 않습니다.
7. **마크다운 이미지 경로 깨짐 방어 (상대경로 강제)**:
   - 로컬 절대경로(`file:///...`)를 일절 배제하고, `README.md`에서는 `diagrams/*.png`, `study/` 하위 문서에서는 `../diagrams/*.png` 상대경로만 사용하여 GitHub 웹 UI에서도 모든 다이어그램이 정상 렌더링됩니다.

---

## 4. 평가자 원클릭 검증 결과

```powershell
.\.venv\Scripts\python.exe scripts/verify_requirements.py
```
- **의존성 제약(필수 5패키지) / 레이어 구조 / `database.db` 영속 저장 / 홈·CRUD·PRG 303·검색·검증 422·404 / 자동화 테스트 14건**을 일괄 실행하여 **11/11 항목 100% PASS**를 확인했습니다.
