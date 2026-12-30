"""평가자 원클릭 요구사항 시각적 검증 러너 (VocabBook)."""

import asyncio
from collections.abc import Generator
import json
from pathlib import Path
import sqlite3
import sys
import time
import unittest
from urllib.parse import urlencode

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from database import Base, DATABASE_PATH, get_db, init_db
from main import app
from tests.test_routes_asgi import call_asgi


def check_dependencies() -> tuple[bool, str]:
    req_path = BASE_DIR / "requirements.txt"
    allowed = {"fastapi", "uvicorn", "sqlalchemy", "jinja2", "python-multipart"}
    lines = [
        line.strip().lower().split("==")[0].split(">=")[0]
        for line in req_path.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]
    found = set(lines)
    ok = found == allowed
    return ok, f"명시된 패키지({len(found)}개): {', '.join(sorted(found))}"


def check_project_structure() -> tuple[bool, str]:
    required_dirs = ["routers", "services", "repositories", "models", "schemas", "templates"]
    missing = [d for d in required_dirs if not (BASE_DIR / d).is_dir()]
    ok = len(missing) == 0
    return ok, "모든 레이어 디렉터리 존재" if ok else f"누락: {missing}"


def check_sqlite_file() -> tuple[bool, str]:
    init_db()
    if not DATABASE_PATH.exists():
        return False, "database.db 파일이 존재하지 않습니다."
    conn = sqlite3.connect(DATABASE_PATH)
    try:
        cur = conn.execute("SELECT COUNT(*) FROM words")
        count = cur.fetchone()[0]
    finally:
        conn.close()
    return True, f"database.db 확인 완료 (words 테이블 레코드 {count}건)"


def check_http_e2e_flow() -> list[dict[str, object]]:
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    def override_get_db() -> Generator[Session, None, None]:
        db = TestSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    results: list[dict[str, object]] = []
    try:
        # 1. GET /
        st, _, html = asyncio.run(call_asgi("GET", "/"))
        ok = st == 200 and 'href="/words"' in html and 'href="/words/new"' in html
        results.append({"item": "GET / 홈 화면 & 링크 2개 이상", "passed": ok, "detail": f"HTTP {st}"})

        # 2. Validation 422
        st, _, html = asyncio.run(
            call_asgi("POST", "/words/new", form_data={"term": "  ", "part_of_speech": "명사", "meaning": "", "example": ""})
        )
        ok = st == 422 and "단어를 입력해 주세요." in html
        results.append({"item": "[보너스 2] 서버 사이드 필수값 검증", "passed": ok, "detail": f"HTTP {st} 오류 안내 렌더링"})

        # 3. Create + PRG 303
        st, headers, _ = asyncio.run(
            call_asgi(
                "POST",
                "/words/new",
                form_data={
                    "term": "lucid",
                    "part_of_speech": "형용사",
                    "meaning": "명쾌한, 명료한",
                    "example": "A lucid explanation helps beginners.",
                },
            )
        )
        ok = st == 303 and headers.get("location") == "/words/1?status=created"
        results.append({"item": "POST /words/new 등록 + PRG 303", "passed": ok, "detail": f"HTTP {st} -> {headers.get('location')}"})

        # 4. Detail 200
        st, _, html = asyncio.run(call_asgi("GET", "/words/1", query_string="status=created"))
        ok = st == 200 and "lucid" in html and "명쾌한, 명료한" in html and "/words/1/edit" in html and "/words/1/delete" in html
        results.append({"item": "GET /words/{id} 상세 + 수정/삭제 UX", "passed": ok, "detail": f"HTTP {st} 전체 필드 및 버튼 확인"})

        # 5. Search
        st, _, html = asyncio.run(call_asgi("GET", "/words", query_string=urlencode({"q": "명쾌"})))
        ok = st == 200 and "lucid" in html
        results.append({"item": "[보너스 1] GET /words?q= 검색 필터링", "passed": ok, "detail": f"HTTP {st} '명쾌' -> lucid 매칭"})

        # 6. Update + PRG 303
        st, headers, _ = asyncio.run(
            call_asgi(
                "POST",
                "/words/1/edit",
                form_data={
                    "term": "lucid",
                    "part_of_speech": "형용사",
                    "meaning": "아주 명쾌한",
                    "example": "Her code is lucid.",
                },
            )
        )
        ok = st == 303 and headers.get("location") == "/words/1?status=updated"
        results.append({"item": "POST /words/{id}/edit 수정 + PRG 303", "passed": ok, "detail": f"HTTP {st} -> {headers.get('location')}"})

        # 7. Delete + PRG 303 & 404
        st_del, headers_del, _ = asyncio.run(call_asgi("POST", "/words/1/delete"))
        st_404, _, html_404 = asyncio.run(call_asgi("GET", "/words/1"))
        ok = st_del == 303 and headers_del.get("location") == "/words?status=deleted" and st_404 == 404 and "찾을 수 없습니다" in html_404
        results.append({"item": "POST /words/{id}/delete 삭제(303) + 404 안내", "passed": ok, "detail": f"삭제 {st_del} -> 재조회 {st_404}"})
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()
    return results


def check_unit_tests() -> tuple[bool, str]:
    start = time.perf_counter()
    suite = unittest.defaultTestLoader.discover(str(BASE_DIR / "tests"))
    runner = unittest.TextTestRunner(verbosity=0)
    result = runner.run(suite)
    elapsed = time.perf_counter() - start
    ok = result.wasSuccessful() and result.testsRun > 0
    return ok, f"{result.testsRun}개 테스트 통과 ({elapsed:.3f}초)"


def main() -> int:
    start_all = time.perf_counter()
    checks: list[dict[str, object]] = []

    dep_ok, dep_msg = check_dependencies()
    checks.append({"item": "의존성 제약 (필수 5개 패키지)", "passed": dep_ok, "detail": dep_msg})

    dir_ok, dir_msg = check_project_structure()
    checks.append({"item": "레이어 분리 디렉터리 구조", "passed": dir_ok, "detail": dir_msg})

    db_ok, db_msg = check_sqlite_file()
    checks.append({"item": "SQLite database.db 영속 저장 확인", "passed": db_ok, "detail": db_msg})

    checks.extend(check_http_e2e_flow())

    ut_ok, ut_msg = check_unit_tests()
    checks.append({"item": "자동화 단위/통합 테스트 스위트", "passed": ut_ok, "detail": ut_msg})

    passed_count = sum(1 for c in checks if c["passed"])
    total_count = len(checks)
    all_passed = passed_count == total_count
    elapsed_all = round(time.perf_counter() - start_all, 3)

    summary = {
        "project": "VocabBook (codyssey-b6-02)",
        "passed": passed_count,
        "total": total_count,
        "pass_rate_percent": round(passed_count / total_count * 100, 1),
        "elapsed_seconds": elapsed_all,
        "all_passed": all_passed,
        "checks": checks,
    }

    if "--json" in sys.argv:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0 if all_passed else 1

    print("=" * 78)
    print("  VocabBook (codyssey-b6-02) 요구사항 자동 검증 리포트")
    print("=" * 78)
    for idx, c in enumerate(checks, 1):
        badge = "[PASS]" if c["passed"] else "[FAIL]"
        print(f" {idx:02d}. {badge} {c['item']:<40} | {c['detail']}")
    print("-" * 78)
    print(f" 총 결과: {passed_count}/{total_count} 통과 ({summary['pass_rate_percent']}%) | 소요 시간: {elapsed_all}s")
    print("=" * 78)
    print("\n[JSON 요약]")
    print(json.dumps({k: v for k, v in summary.items() if k != "checks"}, ensure_ascii=False, indent=2))
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
