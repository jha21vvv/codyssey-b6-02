# [1차]: 단어 등록 일시의 기본값을 현재 시각으로 기록하기 위해 datetime 클래스를 가져옵니다.
# [2차]: 단어를 저장하는 순간의 날짜와 시간을 찍어줄 전자 시계를 가져옵니다.
from datetime import datetime

# [1차]: SQLAlchemy 테이블 컬럼의 자료형(DateTime, Integer, String, Text)을 가져옵니다.
# [2차]: DB 칸마다 "숫자 전용, 짧은 글자 전용, 긴 문장 전용, 날짜 전용" 라벨을 붙일 도구를 가져옵니다.
from sqlalchemy import DateTime, Integer, String, Text
# [1차]: SQLAlchemy 2.0 스타일의 타입 안전 ORM 컬럼 선언 도구(Mapped, mapped_column)를 가져옵니다.
# [2차]: 파이썬 변수 타입과 DB 컬럼 규격을 1:1로 짝지어 주는 정밀 설계 도구를 가져옵니다.
from sqlalchemy.orm import Mapped, mapped_column

# [1차]: database.py에서 정의한 공통 ORM 부모 클래스 Base를 가져옵니다.
# [2차]: 모든 테이블 설계도가 따라야 하는 공식 도면 양식(Base)을 가져옵니다.
from database import Base


# [1차]: SQLite의 'words' 테이블과 1:1로 매핑되는 SQLAlchemy ORM 모델 클래스 Word를 정의합니다.
# [2차]: 파이썬 객체 1개가 DB 표의 가로줄(행) 1개가 되도록 정의한 "단어 카드 설계도"입니다.
class Word(Base):
    # [1차]: 데이터베이스 내부에 생성될 실제 테이블 이름을 'words'로 지정합니다.
    # [2차]: 창고 선반에 붙일 공식 이름표를 'words'라고 적습니다.
    __tablename__ = "words"

    # [1차]: 정수형 기본키(primary_key=True)이자 검색 인덱스가 붙은 고유 번호 컬럼 id를 정의합니다.
    # [2차]: 단어 카드마다 자동으로 1, 2, 3... 번호표를 붙여 중복 없이 빠르게 찾게 해주는 주민번호 칸입니다.
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    # [1차]: 최대 100자 문자열, NULL 불가, 검색 속도 향상을 위한 인덱스가 설정된 단어(term) 컬럼입니다.
    # [2차]: 영단어 본체를 적는 칸으로, 절대 비워둘 수 없고 색인 탭이 붙어 있어 빠르게 찾을 수 있습니다.
    term: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    # [1차]: 최대 30자 문자열, NULL 불가, 미지정 시 기본값 '명사'를 갖는 품사(part_of_speech) 컬럼입니다.
    # [2차]: 단어의 품사(명사/동사/형용사 등)를 적는 칸이며, 따로 고르지 않으면 기본으로 '명사'가 찍힙니다.
    part_of_speech: Mapped[str] = mapped_column(String(30), nullable=False, default="명사")
    # [1차]: 최대 300자 문자열, NULL 불가 조건을 갖는 단어의 뜻(meaning) 컬럼입니다.
    # [2차]: 단어의 한국어 해석을 적는 필수 칸으로, 300자까지 넉넉하게 저장할 수 있습니다.
    meaning: Mapped[str] = mapped_column(String(300), nullable=False)
    # [1차]: 길이 제한이 넉넉한 Text 타입, NULL 불가, 기본값 빈 문자열("")을 갖는 예문(example) 컬럼입니다.
    # [2차]: 긴 영어 예문을 적는 선택 칸으로, 안 적고 넘어가도 빈 글자("")로 안전하게 저장됩니다.
    example: Mapped[str] = mapped_column(Text, nullable=False, default="")
    # [1차]: 단어 레코드가 생성되는 시점의 datetime.now 함수를 호출해 등록 일시를 자동 기록하는 컬럼입니다.
    # [2차]: 카드를 서랍에 넣는 바로 그 순간의 날짜·시간 도장을 자동으로 쾅 찍어주는 칸입니다.
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.now)
