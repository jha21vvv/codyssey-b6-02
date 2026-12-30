# [1차]: WordRead 응답 DTO의 created_at 필드 타입 지정에 필요한 datetime 클래스를 가져옵니다.
# [2차]: 단어 등록 시각을 담을 날짜·시간 형식을 가져옵니다.
from datetime import datetime

# [1차]: Pydantic 데이터 검증 모델(BaseModel), 설정(ConfigDict), 필드 검증 데코레이터(field_validator)를 가져옵니다.
# [2차]: 들어오는 입력값이 규칙에 맞는지 깐깐하게 검사해 주는 "입국 심사관 도구 세트"를 가져옵니다.
from pydantic import BaseModel, ConfigDict, field_validator

# [1차]: 서비스 전체에서 허용되는 품사 목록을 불변 튜플(tuple) 상수로 정의합니다.
# [2차]: 아무 글자나 품사로 들어오지 못하게 막아주는 공식 허용 품사 명단(화이트리스트)입니다.
ALLOWED_PARTS_OF_SPEECH: tuple[str, ...] = (
    "명사",
    "동사",
    "형용사",
    "부사",
    "숙어",
    "기타",
)


# [1차]: 단어 생성(WordCreate)과 수정(WordUpdate)이 공통으로 상속받는 입력 검증 스키마 기본 클래스입니다.
# [2차]: 새 단어를 쓰든 기존 단어를 고치든 똑같이 적용되는 "단어 입력 심사 기준표"입니다.
class WordBase(BaseModel):
    # [1차]: 사용자가 입력하는 영단어 문자열 필드입니다.
    # [2차]: 단어 칸에 적힌 글자를 담는 자리입니다.
    term: str
    # [1차]: 품사 문자열 필드로, 누락 시 기본값 '명사'를 사용합니다.
    # [2차]: 품사 선택 칸의 값을 담으며, 비어 있으면 기본으로 '명사'를 채웁니다.
    part_of_speech: str = "명사"
    # [1차]: 단어의 뜻 문자열 필드입니다.
    # [2차]: 단어의 한국어 해석을 담는 자리입니다.
    meaning: str
    # [1차]: 예문 문자열 필드로, 선택 항목이므로 기본값은 빈 문자열("")입니다.
    # [2차]: 예문 칸의 값을 담으며, 안 적어도 에러가 나지 않게 빈 문자열을 기본값으로 둡니다.
    example: str = ""

    # [1차]: term 필드의 값이 들어올 때 자동 실행되는 Pydantic 필드 검증기를 등록합니다.
    # [2차]: '단어' 칸에 이상한 값이 들어오지 않는지 전담 심사관을 배치합니다.
    @field_validator("term")
    @classmethod
    def validate_term(cls, value: str) -> str:
        # [1차]: 문자열 앞뒤의 불필요한 공백·줄바꿈을 strip()으로 제거합니다.
        # [2차]: 실수로 스페이스바를 앞뒤에 눌러 넣은 빈 여백을 깔끔하게 다듬습니다.
        cleaned = value.strip()
        # [1차]: 공백 제거 후 빈 문자열이면 ValueError를 발생시켜 검증 실패를 알립니다.
        # [2차]: 스페이스바만 잔뜩 눌러서 빈 칸을 속이려 해도 "단어를 입력해 주세요"라며 차단합니다.
        if not cleaned:
            raise ValueError("단어를 입력해 주세요.")
        # [1차]: 정제된 단어 길이가 100자를 초과하면 ValueError를 발생시킵니다.
        # [2차]: DB 칸 크기(100자)를 넘기는 너무 긴 글자가 들어오면 미리 막아줍니다.
        if len(cleaned) > 100:
            raise ValueError("단어는 100자 이하로 입력해 주세요.")
        # [1차]: 검증과 공백 정제를 통과한 최종 단어 문자열을 반환합니다.
        # [2차]: 합격 도장을 찍은 깔끔한 단어를 다음 단계로 넘깁니다.
        return cleaned

    # [1차]: part_of_speech 필드의 유효성을 검사하는 Pydantic 필드 검증기입니다.
    # [2차]: '품사' 칸에 허가된 품사만 들어오는지 확인하는 심사관입니다.
    @field_validator("part_of_speech")
    @classmethod
    def validate_part_of_speech(cls, value: str) -> str:
        # [1차]: 앞뒤 공백을 제거하고, 빈 문자열이면 기본값 '명사'로 대체합니다.
        # [2차]: 공백을 다듬은 뒤 아무것도 없으면 기본 품사인 '명사'로 안전하게 채웁니다.
        cleaned = value.strip() or "명사"
        # [1차]: 정제된 품사가 ALLOWED_PARTS_OF_SPEECH 튜플에 없는 경우 ValueError를 발생시킵니다.
        # [2차]: 개발자 도구로 드롭다운 값을 억지로 변조해 보내도 공식 명단에 없으면 바로 거절합니다.
        if cleaned not in ALLOWED_PARTS_OF_SPEECH:
            allowed_text = ", ".join(ALLOWED_PARTS_OF_SPEECH)
            raise ValueError(f"품사는 ({allowed_text}) 중 하나를 선택해 주세요.")
        # [1차]: 허용 목록 검증을 통과한 품사 문자열을 반환합니다.
        # [2차]: 검증된 품사를 그대로 통과시킵니다.
        return cleaned

    # [1차]: meaning(뜻) 필드의 필수 입력 여부와 최대 길이를 검사하는 검증기입니다.
    # [2차]: '뜻' 칸이 비어 있거나 너무 길지 않은지 확인하는 심사관입니다.
    @field_validator("meaning")
    @classmethod
    def validate_meaning(cls, value: str) -> str:
        # [1차]: 앞뒤 공백을 제거한 문자열을 생성합니다.
        # [2차]: 앞뒤 여백을 깔끔히 털어냅니다.
        cleaned = value.strip()
        # [1차]: 정제된 뜻이 비어 있으면 ValueError를 발생시킵니다.
        # [2차]: 뜻이 빠진 단어 카드는 만들 수 없도록 안내 문구와 함께 막아줍니다.
        if not cleaned:
            raise ValueError("단어의 뜻을 입력해 주세요.")
        # [1차]: 뜻 길이가 300자를 초과하면 ValueError를 발생시킵니다.
        # [2차]: 300자 제한을 넘는 지나치게 긴 설명을 미리 차단합니다.
        if len(cleaned) > 300:
            raise ValueError("뜻은 300자 이하로 입력해 주세요.")
        # [1차]: 검증을 통과한 뜻 문자열을 반환합니다.
        # [2차]: 합격한 뜻 문자열을 다음 단계로 보냅니다.
        return cleaned

    # [1차]: example(예문) 필드의 공백 정제와 최대 길이(1000자)를 검사하는 검증기입니다.
    # [2차]: 선택 입력인 예문도 너무 길어지지 않게 길이를 점검하는 심사관입니다.
    @field_validator("example")
    @classmethod
    def validate_example(cls, value: str) -> str:
        # [1차]: 앞뒤 공백을 제거합니다(빈 문자열도 허용됩니다).
        # [2차]: 예문 앞뒤의 불필요한 빈칸만 정리하고, 비어 있어도 통과시킵니다.
        cleaned = value.strip()
        # [1차]: 예문이 1000자를 초과할 경우 ValueError를 발생시킵니다.
        # [2차]: 예문 칸에 소설 한 편을 붙여넣는 실수를 1000자 선에서 막아줍니다.
        if len(cleaned) > 1000:
            raise ValueError("예문은 1000자 이하로 입력해 주세요.")
        # [1차]: 정제된 예문 문자열을 반환합니다.
        # [2차]: 깔끔히 다듬어진 예문을 통과시킵니다.
        return cleaned


# [1차]: 새 단어 등록 시 사용하는 요청 DTO로, WordBase의 모든 필드와 검증 규칙을 상속합니다.
# [2차]: "새 단어 등록 신청서" 양식으로, 기본 심사 규칙을 그대로 물려받습니다.
class WordCreate(WordBase):
    pass


# [1차]: 기존 단어 수정 시 사용하는 요청 DTO로, WordBase의 검증 규칙을 재사용합니다.
# [2차]: "단어 수정 신청서" 양식으로, 등록할 때와 똑같은 검증 기준을 적용합니다.
class WordUpdate(WordBase):
    pass


# [1차]: SQLAlchemy ORM 객체(Word)를 라우터/템플릿으로 안전하게 전달하기 위한 응답 전용 DTO입니다.
# [2차]: 냉장고(DB) 속 원본 식자재(ORM)를 그대로 내놓지 않고, 손님용 접시에 옮겨 담은 최종 출력 카드입니다.
class WordRead(BaseModel):
    # [1차]: ORM 객체의 속성(word.id, word.term 등)을 직접 읽어 모델로 변환하도록 from_attributes=True를 설정합니다.
    # [2차]: 딕셔너리가 아니라 파이썬 객체(Word)에서도 필드 값을 자동으로 옮겨 담게 해주는 스위치입니다.
    model_config = ConfigDict(from_attributes=True)

    # [1차]: 데이터베이스가 부여한 고유 번호(PK) 필드입니다.
    # [2차]: 카드의 고유 번호(#1, #2...)를 담습니다.
    id: int
    # [1차]: 저장된 단어 문자열 필드입니다.
    # [2차]: 화면에 보여줄 영단어를 담습니다.
    term: str
    # [1차]: 저장된 품사 문자열 필드입니다.
    # [2차]: 화면에 배지로 보여줄 품사를 담습니다.
    part_of_speech: str
    # [1차]: 저장된 뜻 문자열 필드입니다.
    # [2차]: 화면에 보여줄 한국어 뜻을 담습니다.
    meaning: str
    # [1차]: 저장된 예문 문자열 필드입니다.
    # [2차]: 화면에 보여줄 영어 예문을 담습니다.
    example: str
    # [1차]: 저장된 등록 일시(datetime) 필드입니다.
    # [2차]: 화면에 날짜·시간으로 출력할 생성 시각을 담습니다.
    created_at: datetime
