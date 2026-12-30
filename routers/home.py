# [1차]: 템플릿 디렉터리 절대 경로를 안전하게 계산하기 위해 pathlib.Path를 가져옵니다.
# [2차]: HTML 템플릿 폴더가 어디 있는지 정확히 찾아주는 경로 도구를 가져옵니다.
from pathlib import Path

# [1차]: 라우터 그룹화(APIRouter), 의존성 주입(Depends), HTTP 요청 객체(Request)를 가져옵니다.
# [2차]: 안내 데스크 창구(APIRouter), 자동 부품 조립기(Depends), 손님 요청서(Request)를 준비합니다.
from fastapi import APIRouter, Depends, Request
# [1차]: 라우터가 HTML 문서를 반환함을 명시하는 HTMLResponse 클래스를 가져옵니다.
# [2차]: JSON이 아니라 웹 페이지(HTML)를 돌려준다는 응답 봉투를 가져옵니다.
from fastapi.responses import HTMLResponse
# [1차]: Jinja2 템플릿 엔진을 FastAPI와 연결하는 Jinja2Templates 클래스를 가져옵니다.
# [2차]: HTML 틀에 파이썬 데이터를 쏙쏙 채워 넣어 완성 페이지를 찍어내는 인쇄기를 가져옵니다.
from fastapi.templating import Jinja2Templates

# [1차]: 홈 화면에 현재 저장된 단어 수를 표시하기 위해 WordService와 의존성 함수 get_word_service를 가져옵니다.
# [2차]: 주방장(WordService)과 자동 배정기(get_word_service)를 불러옵니다.
from services.word_service import WordService, get_word_service

# [1차]: 현재 파일(routers/home.py)의 상위-상위 폴더(프로젝트 루트) 아래 templates 디렉터리 경로를 지정합니다.
# [2차]: 프로젝트 본사 안의 'templates' 서랍 주소를 정확히 가리킵니다.
TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"
# [1차]: 지정된 templates 폴더를 바라보는 Jinja2 템플릿 렌더러 인스턴스를 생성합니다.
# [2차]: templates 서랍에서 HTML 양식을 꺼내 인쇄할 Jinja2 인쇄기를 세팅합니다.
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

# [1차]: 홈 화면 엔드포인트들을 묶는 FastAPI APIRouter 인스턴스를 생성합니다.
# [2차]: 입구 안내 데스크 전용 창구(home)를 만듭니다.
router = APIRouter(tags=["home"])


# [1차]: HTTP GET '/' 요청을 처리하고 HTMLResponse를 반환하는 홈 화면 엔드포인트를 등록합니다.
# [2차]: 브라우저에서 'http://localhost:8000/' 주소로 들어오면 이 함수가 손님을 맞이합니다.
@router.get("/", response_class=HTMLResponse)
def read_home(
    request: Request,
    service: WordService = Depends(get_word_service),
) -> HTMLResponse:
    # [1차]: 서비스 계층을 통해 DB에 저장된 전체 단어 개수를 조회합니다.
    # [2차]: 주방장에게 "지금 단어장에 단어 몇 개 있어요?"라고 물어봅니다.
    total_words = service.get_total_count()
    # [1차]: home.html 템플릿에 request와 컨텍스트 데이터를 채워 완성된 HTMLResponse(200 OK)를 반환합니다.
    # [2차]: 홈 화면 양식(home.html)에 단어 개수를 인쇄해서 손님 브라우저로 내어줍니다.
    return templates.TemplateResponse(
        request=request,
        name="home.html",
        context={
            "page_title": "VocabBook | 홈",
            "total_words": total_words,
        },
    )
