import asyncio
from collections.abc import Generator
import unittest
from urllib.parse import urlencode

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from database import Base, get_db
from main import app


async def call_asgi(
    method: str,
    path: str,
    query_string: str = "",
    form_data: dict[str, str] | None = None,
) -> tuple[int, dict[str, str], str]:
    body_bytes = b""
    headers: list[tuple[bytes, bytes]] = [(b"host", b"localhost:8000")]
    if form_data is not None:
        body_bytes = urlencode(form_data).encode("utf-8")
        headers.append((b"content-type", b"application/x-www-form-urlencoded"))
        headers.append((b"content-length", str(len(body_bytes)).encode("ascii")))

    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": method.upper(),
        "scheme": "http",
        "path": path,
        "raw_path": path.encode("utf-8"),
        "query_string": query_string.encode("utf-8"),
        "headers": headers,
        "client": ("127.0.0.1", 50000),
        "server": ("localhost", 8000),
    }

    sent_body = False

    async def receive() -> dict[str, object]:
        nonlocal sent_body
        if not sent_body:
            sent_body = True
            return {"type": "http.request", "body": body_bytes, "more_body": False}
        return {"type": "http.disconnect"}

    status_code = 500
    response_headers: dict[str, str] = {}
    chunks: list[bytes] = []

    async def send(message: dict[str, object]) -> None:
        nonlocal status_code
        if message["type"] == "http.response.start":
            status_code = int(message["status"])
            for raw_k, raw_v in message.get("headers", []):
                response_headers[raw_k.decode("latin-1").lower()] = raw_v.decode("latin-1")
        elif message["type"] == "http.response.body":
            chunks.append(message.get("body", b""))

    await app(scope, receive, send)
    return status_code, response_headers, b"".join(chunks).decode("utf-8")


class TestVocabBookRoutesASGI(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = create_engine(
            "sqlite:///:memory:",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        Base.metadata.create_all(bind=self.engine)
        self.TestingSessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self.engine,
        )

        def override_get_db() -> Generator[Session, None, None]:
            db = self.TestingSessionLocal()
            try:
                yield db
            finally:
                db.close()

        app.dependency_overrides[get_db] = override_get_db

    def tearDown(self) -> None:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(bind=self.engine)
        self.engine.dispose()

    def test_home_page_renders_intro_and_links(self) -> None:
        status, _, html = asyncio.run(call_asgi("GET", "/"))
        self.assertEqual(status, 200)
        self.assertIn("VocabBook", html)
        self.assertIn('href="/words"', html)
        self.assertIn('href="/words/new"', html)

    def test_full_crud_prg_and_search_flow(self) -> None:
        # 1. 등록 폼 조회
        status, _, html = asyncio.run(call_asgi("GET", "/words/new"))
        self.assertEqual(status, 200)
        self.assertIn('action="/words/new"', html)
        self.assertIn('href="/words"', html)

        # 2. 빈 값 제출 -> 422 검증 실패 안내 + 기존 입력값 유지
        status, _, html = asyncio.run(
            call_asgi(
                "POST",
                "/words/new",
                form_data={"term": "   ", "part_of_speech": "명사", "meaning": "", "example": "keep me"},
            )
        )
        self.assertEqual(status, 422)
        self.assertIn("단어를 입력해 주세요.", html)
        self.assertIn("단어의 뜻을 입력해 주세요.", html)
        self.assertIn("keep me", html)

        # 3. 정상 등록 -> 303 See Other (PRG 패턴)
        status, headers, _ = asyncio.run(
            call_asgi(
                "POST",
                "/words/new",
                form_data={
                    "term": "ephemeral",
                    "part_of_speech": "형용사",
                    "meaning": "수명이 아주 짧은, 덧없는",
                    "example": "Fashion trends are often ephemeral.",
                },
            )
        )
        self.assertEqual(status, 303)
        self.assertEqual(headers.get("location"), "/words/1?status=created")

        # 4. 상세 화면 조회 (전체 필드 + 수정/삭제/목록 링크)
        status, _, html = asyncio.run(call_asgi("GET", "/words/1", query_string="status=created"))
        self.assertEqual(status, 200)
        self.assertIn("ephemeral", html)
        self.assertIn("수명이 아주 짧은, 덧없는", html)
        self.assertIn("Fashion trends are often ephemeral.", html)
        self.assertIn('href="/words/1/edit"', html)
        self.assertIn('action="/words/1/delete"', html)
        self.assertIn("새 단어가 성공적으로 등록되었습니다.", html)

        # 5. 검색 기능 (한글 뜻 검색 + 미일치 검색)
        status, _, html = asyncio.run(
            call_asgi("GET", "/words", query_string=urlencode({"q": "덧없는"}))
        )
        self.assertEqual(status, 200)
        self.assertIn("ephemeral", html)

        status, _, html = asyncio.run(
            call_asgi("GET", "/words", query_string=urlencode({"q": "존재하지않는검색어"}))
        )
        self.assertEqual(status, 200)
        self.assertIn("해당하는 단어가 없습니다", html)

        # 6. 수정 폼 조회 및 수정 POST -> 303 Redirect
        status, _, html = asyncio.run(call_asgi("GET", "/words/1/edit"))
        self.assertEqual(status, 200)
        self.assertIn("ephemeral", html)

        status, headers, _ = asyncio.run(
            call_asgi(
                "POST",
                "/words/1/edit",
                form_data={
                    "term": "ephemeral",
                    "part_of_speech": "형용사",
                    "meaning": "일시적인, 덧없는",
                    "example": "Fame is ephemeral.",
                },
            )
        )
        self.assertEqual(status, 303)
        self.assertEqual(headers.get("location"), "/words/1?status=updated")

        # 7. 삭제 POST -> 303 Redirect
        status, headers, _ = asyncio.run(call_asgi("POST", "/words/1/delete"))
        self.assertEqual(status, 303)
        self.assertEqual(headers.get("location"), "/words?status=deleted")

        # 8. 삭제 후 재조회 -> 404 안내 화면
        status, _, html = asyncio.run(call_asgi("GET", "/words/1"))
        self.assertEqual(status, 404)
        self.assertIn("해당 단어를 찾을 수 없습니다", html)

    def test_edit_and_delete_edge_cases(self) -> None:
        # 존재하지 않는 ID 수정/삭제 시 404
        status, _, html = asyncio.run(call_asgi("GET", "/words/9999/edit"))
        self.assertEqual(status, 404)
        self.assertIn("해당 단어를 찾을 수 없습니다", html)

        status, _, html = asyncio.run(
            call_asgi(
                "POST",
                "/words/9999/edit",
                form_data={"term": "abc", "part_of_speech": "명사", "meaning": "뜻", "example": ""},
            )
        )
        self.assertEqual(status, 404)

        status, _, html = asyncio.run(call_asgi("POST", "/words/9999/delete"))
        self.assertEqual(status, 404)

        # 등록 후 수정 시 검증 실패(빈 뜻) -> 422 + 입력값 유지
        asyncio.run(
            call_asgi(
                "POST",
                "/words/new",
                form_data={"term": "lucid", "part_of_speech": "형용사", "meaning": "명쾌한", "example": ""},
            )
        )
        status, _, html = asyncio.run(
            call_asgi(
                "POST",
                "/words/1/edit",
                form_data={"term": "lucid", "part_of_speech": "형용사", "meaning": "   ", "example": "draft"},
            )
        )
        self.assertEqual(status, 422)
        self.assertIn("단어의 뜻을 입력해 주세요.", html)
        self.assertIn("draft", html)

    def test_xss_input_is_escaped_by_jinja2(self) -> None:
        status, headers, _ = asyncio.run(
            call_asgi(
                "POST",
                "/words/new",
                form_data={
                    "term": "<script>alert(1)</script>",
                    "part_of_speech": "기타",
                    "meaning": "XSS 방어 테스트",
                    "example": "",
                },
            )
        )
        self.assertEqual(status, 303)
        status, _, html = asyncio.run(call_asgi("GET", "/words/1"))
        self.assertEqual(status, 200)
        self.assertNotIn("<script>alert(1)</script>", html)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html)


if __name__ == "__main__":
    unittest.main()
