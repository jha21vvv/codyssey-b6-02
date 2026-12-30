# [1차]: 비동기 컨텍스트 매니저(lifespan)의 반환 타입 힌트(AsyncIterator)를 가져옵니다.
# [2차]: 서버가 켜지고 꺼질 때 비동기 흐름을 표현하기 위한 타입 이름표를 꺼냅니다.
from collections.abc import AsyncIterator
# [1차]: async with 구문으로 사용할 비동기 컨텍스트 매니저 데코레이터(@asynccontextmanager)를 가져옵니다.
# [2차]: "오픈 준비 -> 영업 중 -> 마감 정리" 순서를 깔끔하게 묶어주는 틀을 가져옵니다.
from contextlib import asynccontextmanager

# [1차]: 웹 애플리케이션 본체를 생성하는 FastAPI 클래스를 가져옵니다.
# [2차]: 웹 서버의 총괄 본부 역할을 할 FastAPI 핵심 엔진을 가져옵니다.
from fastapi import FastAPI

# [1차]: 서버 시작 시 SQLite 테이블을 자동 생성하기 위해 database 모듈의 init_db 함수를 가져옵니다.
# [2차]: 가게 문을 열 때 창고 선반(DB 테이블)을 세팅하는 초기화 도구를 가져옵니다.
from database import init_db
# [1차]: 홈 화면 라우터(home)와 단어장 CRUD 라우터(words)를 routers 패키지에서 가져옵니다.
# [2차]: 안내 데스크 담당(home)과 단어장 담당(words) 홀 매니저들을 본부에 불러옵니다.
from routers import home, words


# [1차]: FastAPI 앱의 시작(startup)과 종료(shutdown) 이벤트를 관리하는 lifespan 컨텍스트 매니저를 정의합니다.
# [2차]: 가게 오픈 직전과 마감 직후에 실행할 절차를 정의하는 영업 관리표입니다.
@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    # [1차]: 서버가 요청을 받기 전에 데이터베이스 테이블이 준비되도록 init_db()를 호출합니다.
    # [2차]: 첫 손님이 들어오기 전에 창고에 단어장 테이블(words)이 있는지 확인하고 만들어 둡니다.
    init_db()
    # [1차]: yield 시점에 FastAPI 서버가 정상적으로 요청을 수신하며 실행 상태를 유지합니다.
    # [2차]: 오픈 준비가 끝났으니 이제 본격적으로 손님(브라우저 요청)을 맞이합니다.
    yield


# [1차]: 앱 제목, 설명, lifespan 핸들러를 지정하여 FastAPI 애플리케이션 인스턴스를 생성합니다.
# [2차]: "VocabBook - 나만의 단어장" 간판을 달고 영업 관리표를 연결해 웹 서버 본부를 세웁니다.
app = FastAPI(
    title="VocabBook - 나만의 단어장",
    description="FastAPI + SQLAlchemy + Jinja2 SSR 기반 레이어 분리 단어장 애플리케이션",
    lifespan=lifespan,
)

# [1차]: 홈 화면('/') 경로를 담당하는 home.router를 메인 FastAPI 앱에 등록합니다.
# [2차]: 입구 안내 데스크(home)를 본부 건물에 정식으로 배치합니다.
app.include_router(home.router)
# [1차]: '/words' 하위 CRUD 및 검색 경로를 담당하는 words.router를 메인 FastAPI 앱에 등록합니다.
# [2차]: 단어장 전용 창구(words)를 본부 건물에 정식으로 배치합니다.
app.include_router(words.router)
