# [1차]: 제너레이터 반환 타입 힌트(Generator)를 사용하기 위해 표준 라이브러리 collections.abc에서 가져옵니다.
# [2차]: "값을 하나 빌려주고 나중에 회수하는 대여 함수"라는 이름표를 붙이기 위해 도구를 꺼냅니다.
from collections.abc import Generator
# [1차]: 운영체제에 독립적인 파일 경로 처리를 위해 pathlib.Path 클래스를 가져옵니다.
# [2차]: 윈도우(\)와 맥(/)의 폴더 구분 기호 차이를 알아서 맞춰주는 만능 내비게이션을 가져옵니다.
from pathlib import Path

# [1차]: SQLAlchemy에서 데이터베이스 연결 엔진을 생성하는 create_engine 함수를 가져옵니다.
# [2차]: 파이썬 코드와 SQLite 데이터베이스 파일 사이에 다리를 놓아주는 엔진 제작기를 가져옵니다.
from sqlalchemy import create_engine
# [1차]: ORM 모델의 부모 클래스(DeclarativeBase), 세션 타입(Session), 세션 공장(sessionmaker)을 가져옵니다.
# [2차]: 테이블 설계도 틀(Base), 작업 통로(Session), 통로 발급기(sessionmaker)를 한꺼번에 준비합니다.
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

# [1차]: 현재 파일(database.py)의 절대 경로를 해석한 뒤 부모 디렉터리(프로젝트 루트)를 BASE_DIR로 저장합니다.
# [2차]: 프로그램이 어느 폴더에서 실행되든 "우리 프로젝트 본사 주소"를 정확히 찾아냅니다.
BASE_DIR = Path(__file__).resolve().parent
# [1차]: 프로젝트 루트 폴더 아래에 생성될 SQLite 파일 경로(database.db)를 조합합니다.
# [2차]: 단어장 데이터를 영구 보관할 창고 파일의 주소를 '프로젝트폴더/database.db'로 정합니다.
DATABASE_PATH = BASE_DIR / "database.db"
# [1차]: SQLAlchemy가 이해할 수 있는 SQLite 접속 URL 문자열을 POSIX 슬래시(/) 형식으로 생성합니다.
# [2차]: 데이터베이스 엔진에게 건네줄 "sqlite:///창고주소" 형태의 표준 접속 주소를 만듭니다.
DATABASE_URL = f"sqlite:///{DATABASE_PATH.as_posix()}"

# [1차]: SQLite 엔진을 생성하며, FastAPI의 다중 스레드 요청 처리를 허용하기 위해 check_same_thread=False를 설정합니다.
# [2차]: 여러 손님(요청)이 동시에 방문해도 SQLite 창고 문이 잠기지 않도록 다중 출입 옵션을 켜서 엔진을 만듭니다.
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)

# [1차]: 자동 커밋(autocommit)과 자동 플러시(autoflush)를 끈 상태로 DB 세션을 찍어내는 팩토리(SessionLocal)를 만듭니다.
# [2차]: 개발자가 "저장 확정(commit)!"이라고 말하기 전에는 DB에 함부로 덮어쓰지 않는 안전한 작업 통로 발급기를 만듭니다.
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


# [1차]: 모든 SQLAlchemy ORM 모델 클래스가 상속받을 선언적 기본 클래스(Base)를 정의합니다.
# [2차]: 앞으로 만들 모든 테이블 설계도(Word 등)가 공통으로 물려받을 공식 도면 양식을 만듭니다.
class Base(DeclarativeBase):
    # [1차]: 추가 커스텀 속성 없이 DeclarativeBase의 기본 기능을 그대로 상속합니다.
    # [2차]: 기본 양식이 이미 완벽하므로 빈 칸 그대로 두고 그대로 사용합니다.
    pass


# [1차]: 애플리케이션 시작 시 등록된 모든 ORM 모델의 테이블을 데이터베이스에 생성하는 초기화 함수입니다.
# [2차]: 식당 문을 열기 전에 창고(DB)에 필요한 선반(words 테이블)이 없으면 자동으로 설치하는 준비 함수입니다.
def init_db() -> None:
    # [1차]: models.word 모듈을 임포트하여 Word 모델이 Base.metadata에 등록되도록 보장합니다.
    # [2차]: 선반을 설치하기 전에 "단어장 설계도(Word)"를 도면 목록에 먼저 올려놓습니다.
    import models.word  # noqa: F401

    # [1차]: Base.metadata에 등록된 모든 테이블이 DB에 없을 경우 CREATE TABLE SQL을 실행합니다.
    # [2차]: 창고에 아직 없는 선반만 골라서 한 번에 설치합니다(이미 있으면 건드리지 않습니다).
    Base.metadata.create_all(bind=engine)


# [1차]: FastAPI Depends()에서 호출되어 요청당 하나의 DB 세션을 제공하고 종료 시 반드시 닫는 제너레이터 함수입니다.
# [2차]: 손님이 올 때마다 DB 열람실 키를 1개 빌려주고, 용무가 끝나면 예외가 나도 무조건 키를 회수하는 대여 데스크입니다.
def get_db() -> Generator[Session, None, None]:
    # [1차]: SessionLocal()을 호출해 이번 HTTP 요청 전용의 새로운 SQLAlchemy Session 인스턴스를 생성합니다.
    # [2차]: 이번 손님만 단독으로 사용할 새 작업 통로(세션)를 하나 발급합니다.
    db = SessionLocal()
    # [1차]: 예외 발생 여부와 무관하게 자원 정리를 보장하기 위해 try...finally 블록을 시작합니다.
    # [2차]: 중간에 사고(에러)가 나더라도 뒷정리만큼은 절대 빠뜨리지 않도록 안전장치를 겁니다.
    try:
        # [1차]: yield로 세션을 라우터/서비스에 주입하고 요청 처리가 끝날 때까지 실행을 일시 정지합니다.
        # [2차]: 열람실 키를 손님에게 건네주고, 볼일이 다 끝날 때까지 데스크에서 기다립니다.
        yield db
    # [1차]: 요청 처리가 정상 완료되거나 예외가 발생해 종료될 때 항상 실행되는 정리 블록입니다.
    # [2차]: 손님이 나가면 성공이든 실패든 반드시 실행되는 마감 체크리스트입니다.
    finally:
        # [1차]: DB 세션을 닫아 커넥션 풀로 반환함으로써 커넥션 누수(Connection Leak)를 방지합니다.
        # [2차]: 열람실 키를 반납하고 문을 잠가서 다음 손님이 쓸 자리가 부족해지지 않게 합니다.
        db.close()
