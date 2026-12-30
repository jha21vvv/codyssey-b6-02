# [1차]: FastAPI의 의존성 주입 선언 도구 Depends를 가져옵니다.
# [2차]: 필요한 부품(DB 세션)을 자동으로 조립해 배달해 주는 "부품 배달 요청서"를 가져옵니다.
from fastapi import Depends
# [1차]: Pydantic 모델 생성 시 입력 검증이 실패할 때 발생하는 ValidationError 예외를 가져옵니다.
# [2차]: 입국 심사관(Pydantic)이 "규칙 위반!"이라며 발행하는 불합격 통지서 타입을 가져옵니다.
from pydantic import ValidationError
# [1차]: get_word_service 의존성 함수의 매개변수 타입 힌트를 위해 SQLAlchemy Session을 가져옵니다.
# [2차]: DB 작업 통로의 타입 이름표를 가져옵니다.
from sqlalchemy.orm import Session

# [1차]: 요청당 DB 세션을 생성·반납하는 의존성 함수 get_db를 가져옵니다.
# [2차]: 열람실 키 대여 데스크(get_db)를 가져옵니다.
from database import get_db
# [1차]: 실제 DB 쿼리를 담당하는 WordRepository 클래스를 가져옵니다.
# [2차]: 창고 담당자(WordRepository)를 불러옵니다.
from repositories.word_repository import WordRepository
# [1차]: 요청 검증 스키마(WordCreate, WordUpdate)와 응답 DTO(WordRead)를 가져옵니다.
# [2차]: 입력 심사표(WordCreate/Update)와 손님용 접시(WordRead)를 준비합니다.
from schemas.word import WordCreate, WordRead, WordUpdate


# [1차]: 요청한 word_id가 DB에 존재하지 않을 때 서비스 계층이 발생시키는 도메인 전용 예외 클래스입니다.
# [2차]: "그 번호의 단어 카드는 서랍에 없어요!"라고 라우터에 명확히 알리는 전용 신호탄입니다.
class WordNotFoundError(Exception):
    # [1차]: 찾지 못한 word_id를 속성에 보관하고 사용자 친화적 메시지로 부모 Exception을 초기화합니다.
    # [2차]: 몇 번 단어가 없었는지 번호를 기록해 두고 안내 메시지를 만듭니다.
    def __init__(self, word_id: int) -> None:
        # [1차]: 예외 객체에서 어떤 ID가 실패했는지 참조할 수 있도록 self.word_id에 저장합니다.
        # [2차]: 나중에 404 화면에 "#999"처럼 번호를 보여줄 수 있도록 메모해 둡니다.
        self.word_id = word_id
        # [1차]: 부모 Exception 클래스에 한글 오류 메시지를 전달합니다.
        # [2차]: 예외 설명 문구를 한글로 깔끔하게 달아줍니다.
        super().__init__(f"ID {word_id}에 해당하는 단어를 찾을 수 없습니다.")


# [1차]: 입력값 검증 실패 시 필드별 오류 딕셔너리(errors)를 담아 라우터로 전달하는 도메인 예외 클래스입니다.
# [2차]: "어느 칸이 왜 틀렸는지" 항목별 지적 사항을 표로 묶어 홀 매니저(라우터)에게 전달하는 반려장입니다.
class WordValidationError(Exception):
    # [1차]: 필드명->오류메시지 딕셔너리를 받아 self.errors에 저장하고 요약 문자열을 생성합니다.
    # [2차]: 틀린 항목 목록을 담아두고 한 줄 요약 문구도 함께 적어놓습니다.
    def __init__(self, errors: dict[str, str]) -> None:
        # [1차]: 템플릿의 각 입력 필드 아래에 에러를 표시할 수 있도록 딕셔너리를 그대로 보관합니다.
        # [2차]: {'term': '단어를 입력해 주세요.'} 형태로 칸별 오류를 그대로 저장합니다.
        self.errors = errors
        # [1차]: 모든 오류 메시지를 ' / '로 연결해 로그나 요약 표시용 문자열을 만듭니다.
        # [2차]: 여러 개의 오류 문구를 슬래시(/)로 이어 한 줄로 정리합니다.
        summary = " / ".join(errors.values())
        # [1차]: 요약 문구(비어 있으면 기본 문구)로 부모 Exception을 초기화합니다.
        # [2차]: 반려장의 대표 제목을 설정합니다.
        super().__init__(summary or "입력값 검증에 실패했습니다.")


# [1차]: 단어장 애플리케이션의 비즈니스 로직, 입력 검증, ORM->DTO 변환을 담당하는 서비스 계층 클래스입니다.
# [2차]: 주문 심사·요리·접시 담기까지 모든 핵심 업무를 조율하는 "주방장" 클래스입니다.
class WordService:
    # [1차]: 생성자에서 WordRepository 인스턴스를 주입받아 DB 접근을 위임합니다(테스트 시 Mock 주입 가능).
    # [2차]: 주방장이 일할 때 창고 담당자(또는 테스트용 가짜 창고 담당자)를 파트너로 배정받습니다.
    def __init__(self, repository: WordRepository) -> None:
        # [1차]: 주입받은 저장소 객체를 self.repository에 보관합니다.
        # [2차]: 파트너 창고 담당자의 연락처를 수첩에 적어둡니다.
        self.repository = repository

    # [1차]: Pydantic의 ValidationError 내부 오류 리스트를 {필드명: 한국어 메시지} 딕셔너리로 변환하는 헬퍼입니다.
    # [2차]: 입국 심사관의 복잡한 영문·구조화 보고서를 화면에 띄우기 좋은 깔끔한 한국어 메모장으로 번역합니다.
    @staticmethod
    def _extract_validation_errors(exc: ValidationError) -> dict[str, str]:
        # [1차]: 필드별 첫 번째 오류 메시지를 담을 빈 딕셔너리를 준비합니다.
        # [2차]: 칸별 오류 문구를 정리할 빈 메모지를 펼칩니다.
        errors: dict[str, str] = {}
        # [1차]: Pydantic이 보고한 모든 오류 항목(dict)을 순회합니다.
        # [2차]: 심사관이 지적한 불합격 사유를 하나씩 꺼내 읽습니다.
        for item in exc.errors():
            # [1차]: 오류가 발생한 위치 튜플(loc, 예: ('term',))을 꺼냅니다.
            # [2차]: 어느 입력 칸에서 문제가 생겼는지 위치를 확인합니다.
            loc = item.get("loc", ())
            # [1차]: 위치 튜플의 첫 요소를 필드명 문자열로 쓰고, 없으면 전체 폼('form')으로 지정합니다.
            # [2차]: 문제 칸의 이름(term, meaning 등)을 뽑아냅니다.
            field = str(loc[0]) if loc else "form"
            # [1차]: 오류 메시지 원문(msg)을 문자열로 추출합니다.
            # [2차]: 심사관이 적은 오류 문구를 꺼냅니다.
            raw_msg = str(item.get("msg", "유효하지 않은 값입니다."))
            # [1차]: Pydantic v2가 커스텀 ValueError 앞에 자동 부착하는 'Value error, ' 접두사를 제거합니다.
            # [2차]: 사용자에게 어색한 영어 머리말('Value error, ')을 깔끔히 잘라내고 순수 한글 안내만 남깁니다.
            cleaned_msg = raw_msg.removeprefix("Value error, ").strip()
            # [1차]: 같은 필드에 여러 오류가 있을 경우 가장 먼저 발생한 대표 오류 1개만 저장합니다.
            # [2차]: 한 칸에 오류가 겹쳐 화면이 지저분해지지 않게 첫 번째 핵심 사유만 적습니다.
            if field not in errors:
                errors[field] = cleaned_msg
        # [1차]: 정리된 필드별 오류 딕셔너리를 반환합니다.
        # [2차]: 깔끔히 번역된 오류 메모장을 돌려줍니다.
        return errors

    # [1차]: 검색어를 정제해 저장소에서 단어 목록을 조회하고, ORM 리스트를 WordRead DTO 리스트로 변환합니다.
    # [2차]: 검색어 앞뒤 공백을 털어낸 뒤 창고에서 카드를 꺼내와, 손님용 접시(WordRead)에 하나씩 옮겨 담습니다.
    def list_words(self, query: str | None = None) -> list[WordRead]:
        # [1차]: 검색어가 있으면 앞뒤 공백을 제거하고, 없으면 None으로 통일합니다.
        # [2차]: 검색창에 실수로 들어간 빈 여백을 제거합니다.
        cleaned_query = query.strip() if query else None
        # [1차]: 저장소의 find_all()을 호출해 조건에 맞는 Word ORM 객체 목록을 가져옵니다.
        # [2차]: 창고 담당자에게 해당 키워드의 카드 묶음을 가져오라고 부탁합니다.
        words = self.repository.find_all(query=cleaned_query)
        # [1차]: 각 ORM 객체를 Pydantic WordRead DTO로 변환해 라우터가 DB 세션에 의존하지 않도록 분리합니다.
        # [2차]: 창고 원본 카드를 손님용 안전 카드(WordRead)로 한 장씩 옮겨 담아 전달합니다.
        return [WordRead.model_validate(word) for word in words]

    # [1차]: 저장소에 위임하여 현재 DB에 등록된 전체 단어 개수를 반환합니다.
    # [2차]: 창고에 보관된 총 단어 수를 물어봐서 그대로 알려줍니다.
    def get_total_count(self) -> int:
        # [1차]: repository.count_all()의 정수 결과를 그대로 반환합니다.
        # [2차]: 전체 장수를 반환합니다.
        return self.repository.count_all()

    # [1차]: word_id로 단건을 조회하고, 없으면 WordNotFoundError를 발생시키며 있으면 WordRead DTO를 반환합니다.
    # [2차]: 번호표로 카드 1장을 찾아보고, 없으면 "없음" 신호탄을 쏘고 있으면 손님용 접시에 담아 내보냅니다.
    def get_word(self, word_id: int) -> WordRead:
        # [1차]: 저장소에서 PK로 Word ORM 객체를 조회합니다.
        # [2차]: 창고 담당자에게 해당 번호의 카드를 찾아달라고 요청합니다.
        word = self.repository.find_by_id(word_id)
        # [1차]: 조회 결과가 None이면 도메인 예외 WordNotFoundError를 발생시킵니다.
        # [2차]: 카드가 비어 있으면 즉시 "찾을 수 없음" 예외를 던집니다.
        if word is None:
            raise WordNotFoundError(word_id)
        # [1차]: 조회된 ORM 객체를 WordRead DTO로 변환해 반환합니다.
        # [2차]: 찾은 카드를 안전한 출력용 DTO로 감싸 반환합니다.
        return WordRead.model_validate(word)

    # [1차]: 입력값을 WordCreate 스키마로 검증한 뒤 저장소에 저장하고, 생성된 결과를 WordRead DTO로 반환합니다.
    # [2차]: 새 단어 신청서를 깐깐하게 심사한 뒤 통과하면 창고에 입고시키고 완성 카드를 돌려줍니다.
    def create_word(
        self,
        term: str,
        part_of_speech: str,
        meaning: str,
        example: str,
    ) -> WordRead:
        # [1차]: Pydantic WordCreate 모델 생성을 시도하여 모든 필드 검증기를 실행합니다.
        # [2차]: 입력 심사표(WordCreate)에 값을 넣어 빈칸·글자수·품사 규칙을 한 번에 검사합니다.
        try:
            payload = WordCreate(
                term=term,
                part_of_speech=part_of_speech,
                meaning=meaning,
                example=example,
            )
        # [1차]: 검증 실패 시 ValidationError를 잡아 필드별 오류 딕셔너리를 담은 WordValidationError로 변환합니다.
        # [2차]: 불합격이면 DB에 절대 저장하지 않고, 항목별 반려장(WordValidationError)을 라우터로 보냅니다.
        except ValidationError as exc:
            raise WordValidationError(self._extract_validation_errors(exc)) from exc

        # [1차]: 검증과 공백 정제가 끝난 payload 값을 저장소 create()에 전달해 DB에 INSERT합니다.
        # [2차]: 합격 도장을 받은 깔끔한 데이터만 창고 담당자에게 넘겨 영구 저장합니다.
        created = self.repository.create(
            term=payload.term,
            part_of_speech=payload.part_of_speech,
            meaning=payload.meaning,
            example=payload.example,
        )
        # [1차]: 저장 완료된 ORM 객체를 WordRead DTO로 변환해 반환합니다.
        # [2차]: 방금 입고된 새 카드를 출력용 DTO로 바꿔 라우터에 건넵니다.
        return WordRead.model_validate(created)

    # [1차]: 기존 단어 존재 여부를 먼저 확인하고, 입력값을 WordUpdate로 검증한 뒤 DB에 반영합니다.
    # [2차]: 먼저 고칠 카드가 진짜 있는지 확인하고, 새 내용이 규칙에 맞으면 창고에서 수정한 뒤 돌려줍니다.
    def update_word(
        self,
        word_id: int,
        term: str,
        part_of_speech: str,
        meaning: str,
        example: str,
    ) -> WordRead:
        # [1차]: 수정 대상 레코드가 실제로 존재하는지 PK로 조회합니다.
        # [2차]: 수정하려는 번호의 카드가 서랍에 있는지부터 확인합니다.
        existing = self.repository.find_by_id(word_id)
        # [1차]: 존재하지 않는 ID라면 즉시 WordNotFoundError를 발생시킵니다.
        # [2차]: 없는 카드를 고칠 수는 없으니 바로 404용 예외를 던집니다.
        if existing is None:
            raise WordNotFoundError(word_id)

        # [1차]: 수정 입력값을 WordUpdate 스키마로 검증합니다.
        # [2차]: 새로 고쳐 적은 내용도 등록할 때와 똑같은 심사 기준으로 검사합니다.
        try:
            payload = WordUpdate(
                term=term,
                part_of_speech=part_of_speech,
                meaning=meaning,
                example=example,
            )
        # [1차]: 검증 실패 시 WordValidationError를 발생시켜 422 폼 재렌더링을 유도합니다.
        # [2차]: 빈 값 등 규칙 위반이 있으면 저장을 막고 반려장을 보냅니다.
        except ValidationError as exc:
            raise WordValidationError(self._extract_validation_errors(exc)) from exc

        # [1차]: 검증된 payload로 기존 ORM 객체를 업데이트합니다.
        # [2차]: 심사를 통과한 새 내용으로 창고 카드를 안전하게 덮어씁니다.
        updated = self.repository.update(
            word=existing,
            term=payload.term,
            part_of_speech=payload.part_of_speech,
            meaning=payload.meaning,
            example=payload.example,
        )
        # [1차]: 수정 완료된 ORM 객체를 WordRead DTO로 변환해 반환합니다.
        # [2차]: 수정이 끝난 최종 카드를 DTO에 담아 돌려줍니다.
        return WordRead.model_validate(updated)

    # [1차]: 삭제 대상 단어의 존재 여부를 확인한 뒤 저장소를 통해 DB에서 삭제합니다.
    # [2차]: 지울 카드가 실제로 있는지 확인한 다음 창고 담당자에게 폐기를 지시합니다.
    def delete_word(self, word_id: int) -> None:
        # [1차]: 삭제할 단어 레코드를 PK로 조회합니다.
        # [2차]: 폐기할 카드를 번호표로 찾아봅니다.
        existing = self.repository.find_by_id(word_id)
        # [1차]: 이미 없거나 잘못된 ID라면 WordNotFoundError를 발생시킵니다.
        # [2차]: 없는 카드를 지우려 하면 "찾을 수 없음" 예외를 던집니다.
        if existing is None:
            raise WordNotFoundError(word_id)
        # [1차]: 확인된 ORM 객체를 저장소 delete()로 넘겨 영구 삭제합니다.
        # [2차]: 확인된 카드를 창고에서 완전히 제거합니다.
        self.repository.delete(existing)


# [1차]: FastAPI Depends(get_db)로 세션을 받아 Repository와 Service를 조립해 주입하는 팩토리 함수입니다.
# [2차]: 요청이 들어올 때마다 "DB 열쇠 -> 창고 담당자 -> 주방장" 세트를 자동으로 한 번에 조립해 주는 공급기입니다.
def get_word_service(db: Session = Depends(get_db)) -> WordService:
    # [1차]: 주입된 DB 세션으로 WordRepository 인스턴스를 생성합니다.
    # [2차]: 이번 손님 전용 열쇠를 쥔 창고 담당자를 배정합니다.
    repository = WordRepository(db)
    # [1차]: 생성한 repository를 주입해 WordService 인스턴스를 반환합니다.
    # [2차]: 그 창고 담당자와 짝을 이룬 주방장(WordService)을 라우터로 배달합니다.
    return WordService(repository)
