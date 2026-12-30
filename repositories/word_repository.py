# [1차]: SQL의 OR 조건절을 파이썬 함수로 조합하기 위해 sqlalchemy.or_ 함수를 가져옵니다.
# [2차]: "단어 또는 뜻 또는 예문 중 하나라도 맞으면 합격!" 조건을 만들어 주는 논리 결합기입니다.
from sqlalchemy import or_
# [1차]: 데이터베이스와의 대화(쿼리·트랜잭션)를 담당하는 SQLAlchemy Session 타입을 가져옵니다.
# [2차]: DB 창고로 연결된 전용 작업 통로(세션)의 타입 이름표를 가져옵니다.
from sqlalchemy.orm import Session

# [1차]: 실제 데이터베이스 테이블 'words'와 매핑된 ORM 모델 클래스 Word를 가져옵니다.
# [2차]: 창고 선반에 꽂을 단어 카드 설계도(Word)를 가져옵니다.
from models.word import Word


# [1차]: words 테이블에 대한 모든 데이터베이스 CRUD 및 검색 쿼리를 전담하는 저장소(Repository) 클래스입니다.
# [2차]: 냉장고(DB) 문을 열고 재료를 넣거나 꺼내는 일만 전문으로 하는 "식자재 창고 담당자"입니다.
class WordRepository:
    # [1차]: 생성자에서 외부(Depends)로부터 SQLAlchemy Session을 주입받아 인스턴스 속성 self.db에 보관합니다.
    # [2차]: 창고 담당자가 출근할 때 이번 손님 전용 창고 열쇠(db 세션)를 건네받아 손에 쥡니다.
    def __init__(self, db: Session) -> None:
        # [1차]: 주입된 세션을 인스턴스 변수에 저장해 모든 CRUD 메서드에서 공유합니다.
        # [2차]: 받은 창고 열쇠를 주머니(self.db)에 넣어두고 작업할 때마다 꺼내 씁니다.
        self.db = db

    # [1차]: 전체 단어 목록을 조회하거나, 검색어(query)가 있을 때 3개 컬럼을 대상으로 부분 일치 검색을 수행합니다.
    # [2차]: 창고에서 단어 카드를 전부 꺼내오거나, 검색 키워드가 들어간 카드만 쏙 골라 최신순으로 정렬합니다.
    def find_all(self, query: str | None = None) -> list[Word]:
        # [1차]: Word 테이블 전체를 대상으로 하는 기본 SQLAlchemy SELECT 쿼리 객체(stmt)를 생성합니다.
        # [2차]: 일단 "words 서랍 전체를 볼 준비"를 해둡니다.
        stmt = self.db.query(Word)
        # [1차]: 검색어 query가 None이나 빈 문자열이 아닌 경우에만 필터링 조건을 동적으로 추가합니다.
        # [2차]: 손님이 검색창에 키워드를 적었을 때만 돋보기 필터를 씌웁니다.
        if query:
            # [1차]: SQL LIKE/ILIKE에서 앞뒤 어느 위치든 포함되도록 와일드카드(%)로 검색어를 감쌉니다.
            # [2차]: 앞뒤에 무슨 글자가 붙어 있든 키워드만 포함되면 찾도록 '%키워드%' 그물을 만듭니다.
            pattern = f"%{query}%"
            # [1차]: term, meaning, example 세 컬럼 중 하나라도 대소문자 무시(ilike)로 일치하는 행만 필터링합니다.
            # [2차]: 영단어, 뜻, 예문 세 칸 중 어디에든 검색어가 들어 있으면 모두 건져 올립니다.
            stmt = stmt.filter(
                or_(
                    Word.term.ilike(pattern),
                    Word.meaning.ilike(pattern),
                    Word.example.ilike(pattern),
                )
            )
        # [1차]: 기본키(Word.id) 기준 내림차순(desc)으로 정렬해 최근 등록된 단어가 맨 위에 오도록 모든 행을 반환합니다.
        # [2차]: 가장 최근에 적은 단어가 맨 위에 보이도록 번호가 큰 순서대로 줄 세워 가져옵니다.
        return stmt.order_by(Word.id.desc()).all()

    # [1차]: words 테이블에 저장된 전체 레코드 개수(COUNT(*))를 정수로 반환합니다.
    # [2차]: 창고에 단어 카드가 총 몇 장 쌓여 있는지 개수를 세어 알려줍니다.
    def count_all(self) -> int:
        # [1차]: SQL COUNT 쿼리를 실행해 총 행 수를 반환합니다.
        # [2차]: 카드 전체 묶음의 장수를 바로 계산해서 돌려줍니다.
        return self.db.query(Word).count()

    # [1차]: 기본키(word_id)로 단건 레코드를 조회하며, 존재하지 않으면 None을 반환합니다.
    # [2차]: 고유 번호표(#word_id)를 보고 정확히 그 카드 1장만 찾아오며, 없으면 빈손(None)으로 돌아옵니다.
    def find_by_id(self, word_id: int) -> Word | None:
        # [1차]: SQLAlchemy 2.0 권장 방식인 Session.get(모델, PK)으로 단건을 즉시 조회합니다.
        # [2차]: 번호표 색인을 타고 1초 만에 해당 카드를 집어 옵니다.
        return self.db.get(Word, word_id)

    # [1차]: 새 Word ORM 객체를 생성해 DB에 INSERT하고, 자동 발급된 id/created_at을 반영해 반환합니다.
    # [2차]: 새 단어 카드를 작성해 창고에 넣고, DB가 찍어준 번호표와 시간까지 확인해서 돌려줍니다.
    def create(
        self,
        term: str,
        part_of_speech: str,
        meaning: str,
        example: str,
    ) -> Word:
        # [1차]: 전달받은 필드 값으로 아직 DB에 저장되지 않은 임시 Word ORM 인스턴스를 생성합니다.
        # [2차]: 종이 카드에 단어·품사·뜻·예문을 정성껏 적어 새 카드를 만듭니다.
        word = Word(
            term=term,
            part_of_speech=part_of_speech,
            meaning=meaning,
            example=example,
        )
        # [1차]: 생성한 Word 객체를 현재 세션의 대기열(pending)에 등록합니다.
        # [2차]: 새 카드를 창고 입고 바구니에 올려놓습니다.
        self.db.add(word)
        # [1차]: 트랜잭션을 커밋하여 실제 SQLite 파일(database.db)에 INSERT를 영구 확정합니다.
        # [2차]: "입고 확정!" 도장을 쾅 찍어 DB 파일에 영구 저장합니다.
        self.db.commit()
        # [1차]: DB가 자동 생성한 기본키(id)와 created_at 값을 파이썬 객체(word)에 최신화합니다.
        # [2차]: 창고에서 방금 발급된 번호표(#id)를 카드 표면에 다시 읽어와 채워 넣습니다.
        self.db.refresh(word)
        # [1차]: 영속 저장 및 동기화가 완료된 Word ORM 객체를 반환합니다.
        # [2차]: 번호표까지 완성된 단어 카드를 서비스(주방장)에게 건넵니다.
        return word

    # [1차]: 기존 Word ORM 객체의 속성을 수정하고 커밋하여 DB UPDATE를 수행합니다.
    # [2차]: 이미 서랍에 있던 단어 카드의 글자를 지우고 새로 고쳐 쓴 뒤 저장을 확정합니다.
    def update(
        self,
        word: Word,
        term: str,
        part_of_speech: str,
        meaning: str,
        example: str,
    ) -> Word:
        # [1차]: 추적 중인 ORM 객체의 term 속성을 새 값으로 덮어씁니다.
        # [2차]: 카드의 '단어' 칸을 새 글자로 고쳐 씁니다.
        word.term = term
        # [1차]: ORM 객체의 part_of_speech 속성을 새 값으로 변경합니다.
        # [2차]: 카드의 '품사' 칸을 새 품사로 바꿉니다.
        word.part_of_speech = part_of_speech
        # [1차]: ORM 객체의 meaning 속성을 새 값으로 변경합니다.
        # [2차]: 카드의 '뜻' 칸을 새 뜻으로 수정합니다.
        word.meaning = meaning
        # [1차]: ORM 객체의 example 속성을 새 값으로 변경합니다.
        # [2차]: 카드의 '예문' 칸을 새 예문으로 바꿉니다.
        word.example = example
        # [1차]: 변경 감지(Dirty Checking)된 내용을 UPDATE SQL로 실행하고 트랜잭션을 커밋합니다.
        # [2차]: 고쳐 쓴 내용을 실제 DB 파일에 영구 반영합니다.
        self.db.commit()
        # [1차]: 커밋 이후 DB의 최신 상태를 파이썬 객체에 다시 동기화합니다.
        # [2차]: 저장된 최종 카드 상태를 다시 한 번 확인합니다.
        self.db.refresh(word)
        # [1차]: 수정이 완료된 Word ORM 객체를 반환합니다.
        # [2차]: 업데이트가 끝난 단어 카드를 돌려줍니다.
        return word

    # [1차]: 전달받은 Word ORM 객체를 세션에서 삭제 표시하고 커밋하여 DB DELETE를 수행합니다.
    # [2차]: 지정된 단어 카드를 창고에서 꺼내 파쇄기에 넣고 삭제를 확정합니다.
    def delete(self, word: Word) -> None:
        # [1차]: 세션에 해당 ORM 객체 삭제를 예약합니다.
        # [2차]: 카드를 폐기 바구니에 담습니다.
        self.db.delete(word)
        # [1차]: DELETE SQL을 실행해 SQLite 파일에서 행을 영구 제거합니다.
        # [2차]: "폐기 확정!"을 눌러 DB에서 완전히 지웁니다.
        self.db.commit()
