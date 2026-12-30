# [1차]: 프로젝트 루트의 templates 폴더 경로를 계산하기 위해 pathlib.Path를 가져옵니다.
# [2차]: HTML 양식 폴더 주소를 운영체제 상관없이 정확히 찾는 도구를 가져옵니다.
from pathlib import Path

# [1차]: 라우터, 의존성 주입(Depends), HTML 폼 수신(Form), 쿼리 파라미터(Query), 요청 객체(Request)를 가져옵니다.
# [2차]: 단어장 창구 운영에 필요한 주문서 접수 도구(Form, Query, Request)를 모두 챙깁니다.
from fastapi import APIRouter, Depends, Form, Query, Request
# [1차]: HTML 페이지 응답(HTMLResponse)과 PRG 리다이렉트 응답(RedirectResponse)을 가져옵니다.
# [2차]: 완성된 웹 페이지를 주는 봉투와 "저쪽 주소로 이동하세요(303)" 안내판을 가져옵니다.
from fastapi.responses import HTMLResponse, RedirectResponse
# [1차]: Jinja2 템플릿 렌더링 엔진 래퍼 클래스를 가져옵니다.
# [2차]: HTML 틀에 단어 데이터를 채워 찍어내는 인쇄기를 가져옵니다.
from fastapi.templating import Jinja2Templates

# [1차]: 폼의 품사 드롭다운(<select>) 옵션을 채우기 위해 허용 품사 튜플을 가져옵니다.
# [2차]: 화면 선택 상자에 띄울 공식 품사 목록을 가져옵니다.
from schemas.word import ALLOWED_PARTS_OF_SPEECH
# [1차]: 서비스 클래스, 의존성 주입 함수, 도메인 예외 2종(WordNotFoundError, WordValidationError)을 가져옵니다.
# [2차]: 주방장(WordService)과 "없음/입력오류" 신호탄 2종을 불러옵니다.
from services.word_service import (
    WordNotFoundError,
    WordService,
    WordValidationError,
    get_word_service,
)

# [1차]: routers/words.py 기준으로 프로젝트 루트의 templates 디렉터리 경로를 계산합니다.
# [2차]: 프로젝트 안의 HTML 양식 서랍(templates) 위치를 가리킵니다.
TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"
# [1차]: Jinja2Templates 인스턴스를 초기화해 HTML 렌더링을 준비합니다.
# [2차]: HTML 인쇄기를 templates 서랍에 연결합니다.
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

# [1차]: PRG 리다이렉트 후 쿼리 파라미터(?status=...)에 따라 상단 배너에 표시할 안내 문구 사전입니다.
# [2차]: 등록·수정·삭제가 끝난 뒤 손님에게 띄워줄 "성공했어요!" 축하 배너 문구 모음표입니다.
STATUS_MESSAGES: dict[str, str] = {
    "created": "새 단어가 성공적으로 등록되었습니다.",
    "updated": "단어 정보가 성공적으로 수정되었습니다.",
    "deleted": "단어가 성공적으로 삭제되었습니다.",
}

# [1차]: 모든 하위 경로 앞에 '/words' 접두사가 자동으로 붙는 단어장 전용 APIRouter를 생성합니다.
# [2차]: '/words'로 시작하는 모든 손님을 전담하는 단어장 창구를 개설합니다.
router = APIRouter(prefix="/words", tags=["words"])


# [1차]: GET '/words' 요청을 처리하며 선택적 검색어(q)와 상태 배너(status)를 받아 목록 화면을 렌더링합니다.
# [2차]: 단어 목록 페이지 요청을 받아 검색 필터까지 적용한 목록 화면을 그려줍니다.
@router.get("", response_class=HTMLResponse)
def list_words(
    request: Request,
    q: str = Query(default=""),
    status: str | None = Query(default=None),
    service: WordService = Depends(get_word_service),
) -> HTMLResponse:
    # [1차]: URL 쿼리 파라미터 q의 앞뒤 공백을 제거해 검색어를 정규화합니다.
    # [2차]: 검색창에 실수로 들어간 양쪽 빈칸을 깔끔히 털어냅니다.
    cleaned_query = q.strip()
    # [1차]: 서비스에 검색어를 전달해 필터링·정렬된 WordRead DTO 리스트를 받아옵니다.
    # [2차]: 주방장에게 조건에 맞는 단어 카드 목록을 요청합니다.
    words = service.list_words(query=cleaned_query)
    # [1차]: 검색 여부와 무관한 전체 저장 단어 수를 조회해 '전체 N개 중 M개' 표시에 활용합니다.
    # [2차]: 전체 단어장 크기도 함께 알아와 화면 상단에 비교해 보여줍니다.
    total_count = service.get_total_count()
    # [1차]: words/list.html 템플릿에 목록·검색어·건수·상태 배너를 전달해 HTML을 반환합니다.
    # [2차]: 목록 양식(list.html)에 단어 카드들을 인쇄해 손님 브라우저로 보냅니다.
    return templates.TemplateResponse(
        request=request,
        name="words/list.html",
        context={
            "page_title": "VocabBook | 단어 목록",
            "words": words,
            "query": cleaned_query,
            "total_count": total_count,
            "filtered_count": len(words),
            "status_message": STATUS_MESSAGES.get(status or "", ""),
        },
    )


# [1차]: GET '/words/new' 요청 시 새 단어를 입력할 빈 HTML 폼 화면을 렌더링합니다.
# [2차]: "새 단어 적을 빈 종이 주세요" 요청에 깔끔한 등록 폼을 내어줍니다.
@router.get("/new", response_class=HTMLResponse)
def new_word_form(request: Request) -> HTMLResponse:
    # [1차]: 등록/수정 공용 템플릿(words/form.html)을 create 모드와 빈 초기값으로 렌더링합니다.
    # [2차]: 빈 입력 칸과 '단어 저장' 버튼이 달린 신청서를 인쇄해 보여줍니다.
    return templates.TemplateResponse(
        request=request,
        name="words/form.html",
        context={
            "page_title": "VocabBook | 새 단어 등록",
            "mode": "create",
            "action_url": "/words/new",
            "cancel_url": "/words",
            "submit_label": "단어 저장",
            "parts_of_speech": ALLOWED_PARTS_OF_SPEECH,
            "form_data": {
                "term": "",
                "part_of_speech": "명사",
                "meaning": "",
                "example": "",
            },
            "errors": {},
        },
    )


# [1차]: POST '/words/new'로 제출된 HTML Form 데이터를 Form()으로 수신해 단어를 생성하고 303 리다이렉트합니다.
# [2차]: 손님이 작성해 보낸 새 단어 신청서를 받아 저장한 뒤, 새로고침 중복을 막기 위해 상세 페이지로 안내(303)합니다.
@router.post("/new", response_model=None)
def create_word(
    request: Request,
    term: str = Form(default=""),
    part_of_speech: str = Form(default="명사"),
    meaning: str = Form(default=""),
    example: str = Form(default=""),
    service: WordService = Depends(get_word_service),
) -> HTMLResponse | RedirectResponse:
    # [1차]: 서비스의 create_word()를 호출해 검증 및 DB 저장을 시도합니다.
    # [2차]: 주방장에게 신청서를 넘겨 심사와 저장을 부탁합니다.
    try:
        created = service.create_word(
            term=term,
            part_of_speech=part_of_speech,
            meaning=meaning,
            example=example,
        )
    # [1차]: 검증 실패(WordValidationError) 시 HTTP 422와 함께 오류 메시지·기존 입력값을 유지한 폼을 재렌더링합니다.
    # [2차]: 필수 칸이 비었으면 저장하지 않고, 방금 적은 내용을 날리지 않은 채 빨간 안내 문구만 띄워 다시 보여줍니다.
    except WordValidationError as exc:
        return templates.TemplateResponse(
            request=request,
            name="words/form.html",
            context={
                "page_title": "VocabBook | 새 단어 등록",
                "mode": "create",
                "action_url": "/words/new",
                "cancel_url": "/words",
                "submit_label": "단어 저장",
                "parts_of_speech": ALLOWED_PARTS_OF_SPEECH,
                "form_data": {
                    "term": term,
                    "part_of_speech": part_of_speech,
                    "meaning": meaning,
                    "example": example,
                },
                "errors": exc.errors,
            },
            status_code=422,
        )

    # [1차]: PRG 패턴에 따라 POST 요청을 안전한 GET 요청으로 전환하기 위해 HTTP 303 See Other 리다이렉트를 반환합니다.
    # [2차]: 저장이 끝났으니 F5를 눌러도 중복 등록되지 않도록 "방금 만든 단어 상세 화면으로 이동하세요(303)"라고 안내합니다.
    return RedirectResponse(
        url=f"/words/{created.id}?status=created",
        status_code=303,
    )


# [1차]: GET '/words/{word_id}' 요청 시 단건 상세 화면을 렌더링하며, 미존재 시 404 안내 화면을 반환합니다.
# [2차]: 특정 번호표의 단어 카드를 자세히 펼쳐 보여주고, 없는 번호면 친절한 404 안내판을 보여줍니다.
@router.get("/{word_id}", response_class=HTMLResponse)
def word_detail(
    request: Request,
    word_id: int,
    status: str | None = Query(default=None),
    service: WordService = Depends(get_word_service),
) -> HTMLResponse:
    # [1차]: 서비스에서 word_id에 해당하는 WordRead DTO를 조회합니다.
    # [2차]: 주방장에게 해당 번호의 단어 카드를 꺼내 달라고 요청합니다.
    try:
        word = service.get_word(word_id)
    # [1차]: 단어가 없으면 HTTP 404 상태코드와 함께 전용 안내 템플릿(words/not_found.html)을 렌더링합니다.
    # [2차]: 없는 번호라면 에러 화면 대신 "해당 단어를 찾을 수 없습니다" 안내 페이지를 띄워줍니다.
    except WordNotFoundError:
        return templates.TemplateResponse(
            request=request,
            name="words/not_found.html",
            context={
                "page_title": "VocabBook | 단어를 찾을 수 없음",
                "word_id": word_id,
            },
            status_code=404,
        )

    # [1차]: 조회된 WordRead DTO의 전체 필드를 words/detail.html에 전달해 200 OK HTML을 반환합니다.
    # [2차]: 단어의 모든 정보와 수정·삭제·목록 버튼을 한눈에 볼 수 있는 상세 페이지를 인쇄해 보냅니다.
    return templates.TemplateResponse(
        request=request,
        name="words/detail.html",
        context={
            "page_title": f"VocabBook | {word.term}",
            "word": word,
            "status_message": STATUS_MESSAGES.get(status or "", ""),
        },
    )


# [1차]: GET '/words/{word_id}/edit' 요청 시 기존 단어 데이터가 채워진 수정 폼 화면을 렌더링합니다.
# [2차]: "이 단어 고치고 싶어요" 요청을 받으면 기존 글자가 미리 적힌 수정 신청서를 꺼내 보여줍니다.
@router.get("/{word_id}/edit", response_class=HTMLResponse)
def edit_word_form(
    request: Request,
    word_id: int,
    service: WordService = Depends(get_word_service),
) -> HTMLResponse:
    # [1차]: 수정할 단어를 조회하고 없으면 404 안내 화면을 반환합니다.
    # [2차]: 고칠 카드가 진짜 존재하는지 확인하고 없으면 404 안내판을 보여줍니다.
    try:
        word = service.get_word(word_id)
    except WordNotFoundError:
        return templates.TemplateResponse(
            request=request,
            name="words/not_found.html",
            context={
                "page_title": "VocabBook | 단어를 찾을 수 없음",
                "word_id": word_id,
            },
            status_code=404,
        )

    # [1차]: 공용 폼 템플릿(words/form.html)을 edit 모드로 설정하고 기존 필드 값을 form_data에 채워 반환합니다.
    # [2차]: 등록 때 썼던 양식을 재활용하되, 기존 단어·품사·뜻·예문을 미리 채워 넣어 편하게 고치게 해줍니다.
    return templates.TemplateResponse(
        request=request,
        name="words/form.html",
        context={
            "page_title": f"VocabBook | {word.term} 수정",
            "mode": "edit",
            "word_id": word.id,
            "action_url": f"/words/{word.id}/edit",
            "cancel_url": f"/words/{word.id}",
            "submit_label": "수정 내용 저장",
            "parts_of_speech": ALLOWED_PARTS_OF_SPEECH,
            "form_data": {
                "term": word.term,
                "part_of_speech": word.part_of_speech,
                "meaning": word.meaning,
                "example": word.example,
            },
            "errors": {},
        },
    )


# [1차]: POST '/words/{word_id}/edit'로 제출된 수정 폼을 검증·반영한 뒤 상세 화면으로 303 리다이렉트합니다.
# [2차]: 고쳐 적은 내용을 저장하고, F5 새로고침 시 중복 수정이 일어나지 않도록 상세 화면으로 안내(303)합니다.
@router.post("/{word_id}/edit", response_model=None)
def update_word(
    request: Request,
    word_id: int,
    term: str = Form(default=""),
    part_of_speech: str = Form(default="명사"),
    meaning: str = Form(default=""),
    example: str = Form(default=""),
    service: WordService = Depends(get_word_service),
) -> HTMLResponse | RedirectResponse:
    # [1차]: 서비스의 update_word()를 호출해 존재 여부 확인, 검증, DB 업데이트를 수행합니다.
    # [2차]: 주방장에게 수정 심사와 창고 반영을 요청합니다.
    try:
        updated = service.update_word(
            word_id=word_id,
            term=term,
            part_of_speech=part_of_speech,
            meaning=meaning,
            example=example,
        )
    # [1차]: 수정 대상 ID가 존재하지 않으면 HTTP 404 안내 화면을 반환합니다.
    # [2차]: 없는 단어를 수정하려 하면 404 안내 페이지를 띄웁니다.
    except WordNotFoundError:
        return templates.TemplateResponse(
            request=request,
            name="words/not_found.html",
            context={
                "page_title": "VocabBook | 단어를 찾을 수 없음",
                "word_id": word_id,
            },
            status_code=404,
        )
    # [1차]: 검증 실패 시 HTTP 422와 함께 오류 메시지 및 사용자가 고친 입력값을 유지한 수정 폼을 재렌더링합니다.
    # [2차]: 필수 칸을 지워버린 경우 저장을 막고, 고치던 내용을 그대로 살린 채 오류 문구를 보여줍니다.
    except WordValidationError as exc:
        return templates.TemplateResponse(
            request=request,
            name="words/form.html",
            context={
                "page_title": "VocabBook | 단어 수정",
                "mode": "edit",
                "word_id": word_id,
                "action_url": f"/words/{word_id}/edit",
                "cancel_url": f"/words/{word_id}",
                "submit_label": "수정 내용 저장",
                "parts_of_speech": ALLOWED_PARTS_OF_SPEECH,
                "form_data": {
                    "term": term,
                    "part_of_speech": part_of_speech,
                    "meaning": meaning,
                    "example": example,
                },
                "errors": exc.errors,
            },
            status_code=422,
        )

    # [1차]: 수정 성공 후 PRG 패턴에 따라 상세 화면('/words/{id}?status=updated')으로 303 리다이렉트합니다.
    # [2차]: 수정이 완료되었으니 "수정 완료 배너"와 함께 상세 페이지로 안전하게 이동시킵니다.
    return RedirectResponse(
        url=f"/words/{updated.id}?status=updated",
        status_code=303,
    )


# [1차]: POST '/words/{word_id}/delete' 요청을 받아 단어를 삭제한 뒤 목록 화면으로 303 리다이렉트합니다.
# [2차]: 삭제 버튼을 눌렀을 때 안전하게 카드를 폐기하고, 목록 화면으로 안내(303)해 새로고침 중복 삭제를 막습니다.
@router.post("/{word_id}/delete", response_model=None)
def delete_word(
    request: Request,
    word_id: int,
    service: WordService = Depends(get_word_service),
) -> HTMLResponse | RedirectResponse:
    # [1차]: 서비스의 delete_word()를 호출해 DB에서 레코드를 삭제합니다.
    # [2차]: 주방장에게 해당 번호의 단어 카드를 폐기해 달라고 요청합니다.
    try:
        service.delete_word(word_id)
    # [1차]: 이미 삭제되었거나 존재하지 않는 ID라면 HTTP 404 안내 화면을 반환합니다.
    # [2차]: 이미 없는 카드라면 404 안내 페이지를 보여줍니다.
    except WordNotFoundError:
        return templates.TemplateResponse(
            request=request,
            name="words/not_found.html",
            context={
                "page_title": "VocabBook | 단어를 찾을 수 없음",
                "word_id": word_id,
            },
            status_code=404,
        )

    # [1차]: 삭제 완료 후 PRG 패턴으로 목록 화면('/words?status=deleted')으로 303 리다이렉트합니다.
    # [2차]: 삭제가 끝났으니 "삭제 완료 배너"를 달아 목록 화면으로 돌려보냅니다.
    return RedirectResponse(
        url="/words?status=deleted",
        status_code=303,
    )
