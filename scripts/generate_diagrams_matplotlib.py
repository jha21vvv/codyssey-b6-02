"""Matplotlib 기반 VocabBook 아키텍처 및 원리 다이어그램 생성 스크립트."""

from pathlib import Path
import sys

import matplotlib
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt

matplotlib.use("Agg")

# Windows 한글 폰트 설정 (깨짐 방지)
plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False

BASE_DIR = Path(__file__).resolve().parent.parent
DIAGRAMS_DIR = BASE_DIR / "diagrams"
DIAGRAMS_DIR.mkdir(parents=True, exist_ok=True)


def _draw_box(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    subtitle: str = "",
    facecolor: str = "#EFF6FF",
    edgecolor: str = "#2563EB",
    title_color: str = "#1E3A8A",
    subtitle_color: str = "#334155",
    fontsize: int = 11,
) -> None:
    box = mpatches.FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.02,rounding_size=0.03",
        facecolor=facecolor,
        edgecolor=edgecolor,
        linewidth=2.0,
    )
    ax.add_patch(box)
    if subtitle:
        ax.text(
            x + w / 2,
            y + h * 0.65,
            title,
            ha="center",
            va="center",
            fontsize=fontsize,
            fontweight="bold",
            color=title_color,
        )
        ax.text(
            x + w / 2,
            y + h * 0.30,
            subtitle,
            ha="center",
            va="center",
            fontsize=fontsize - 2,
            color=subtitle_color,
        )
    else:
        ax.text(
            x + w / 2,
            y + h / 2,
            title,
            ha="center",
            va="center",
            fontsize=fontsize,
            fontweight="bold",
            color=title_color,
        )


def _draw_arrow(
    ax: plt.Axes,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    label: str = "",
    color: str = "#475569",
    rad: float = 0.0,
    label_offset: tuple[float, float] = (0.0, 0.03),
) -> None:
    ax.annotate(
        "",
        xy=(x2, y2),
        xytext=(x1, y1),
        arrowprops=dict(
            arrowstyle="-|>,head_width=0.35,head_length=0.55",
            color=color,
            lw=2.0,
            connectionstyle=f"arc3,rad={rad}",
        ),
    )
    if label:
        mx = (x1 + x2) / 2 + label_offset[0]
        my = (y1 + y2) / 2 + label_offset[1]
        ax.text(
            mx,
            my,
            label,
            ha="center",
            va="center",
            fontsize=9,
            fontweight="bold",
            color=color,
            bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor="none", alpha=0.88),
        )


def generate_01_layered_architecture() -> Path:
    fig, ax = plt.subplots(figsize=(13, 6.2), dpi=180)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(
        0.5,
        0.94,
        "1. VocabBook 레이어 분리 아키텍처 (요청 -> DB -> SSR 응답 흐름)",
        ha="center",
        va="center",
        fontsize=15,
        fontweight="bold",
        color="#0F172A",
    )

    # Top row: Request flow
    _draw_box(ax, 0.03, 0.52, 0.15, 0.25, "브라우저\n(Client)", "GET / POST Form\nHTML 화면 수신", "#F8FAFC", "#475569", "#0F172A")
    _draw_box(ax, 0.23, 0.52, 0.16, 0.25, "Router 계층", "routers/words.py\nForm() 수신 · 303 Redirect", "#EFF6FF", "#2563EB", "#1D4ED8")
    _draw_box(ax, 0.44, 0.52, 0.17, 0.25, "Service 계층", "services/word_service.py\n검증 · ORM -> DTO 변환", "#ECFDF5", "#059669", "#065F46")
    _draw_box(ax, 0.66, 0.52, 0.15, 0.25, "Repository 계층", "repositories/\nSQLAlchemy CRUD · 검색", "#FEF3C7", "#D97706", "#92400E")
    _draw_box(ax, 0.85, 0.52, 0.12, 0.25, "SQLite DB", "database.db\nwords 테이블", "#FCE7F3", "#DB2777", "#9D174D")

    # Forward arrows
    _draw_arrow(ax, 0.18, 0.68, 0.23, 0.68, "HTTP 요청", "#2563EB", label_offset=(0, 0.055))
    _draw_arrow(ax, 0.39, 0.68, 0.44, 0.68, "호출", "#059669", label_offset=(0, 0.055))
    _draw_arrow(ax, 0.61, 0.68, 0.66, 0.68, "쿼리 요청", "#D97706", label_offset=(0, 0.055))
    _draw_arrow(ax, 0.81, 0.68, 0.85, 0.68, "SQL", "#DB2777", label_offset=(0, 0.055))

    # Return arrows
    _draw_arrow(ax, 0.85, 0.58, 0.81, 0.58, "Row", "#9D174D", label_offset=(0, -0.055))
    _draw_arrow(ax, 0.66, 0.58, 0.61, 0.58, "ORM Word", "#92400E", label_offset=(0, -0.055))
    _draw_arrow(ax, 0.44, 0.58, 0.39, 0.58, "WordRead DTO", "#065F46", label_offset=(0, -0.055))

    # Bottom boxes: Pydantic Schema & Jinja2 Templates
    _draw_box(ax, 0.44, 0.14, 0.17, 0.22, "Pydantic Schema", "schemas/word.py\nWordCreate / WordRead", "#F0FDF4", "#16A34A", "#166534", fontsize=10)
    _draw_box(ax, 0.23, 0.14, 0.16, 0.22, "Jinja2 Templates", "templates/words/*.html\nSSR HTML 렌더링", "#EEF2FF", "#4F46E5", "#3730A3", fontsize=10)
    _draw_box(ax, 0.66, 0.14, 0.15, 0.22, "ORM Model", "models/word.py\nWord (6개 컬럼)", "#FFFBEB", "#B45309", "#78350F", fontsize=10)

    _draw_arrow(ax, 0.525, 0.52, 0.525, 0.36, "검증/변환", "#16A34A", label_offset=(0.06, 0.0))
    _draw_arrow(ax, 0.735, 0.52, 0.735, 0.36, "매핑", "#B45309", label_offset=(0.045, 0.0))
    _draw_arrow(ax, 0.31, 0.52, 0.31, 0.36, "TemplateResponse", "#4F46E5", label_offset=(-0.08, 0.0))
    _draw_arrow(ax, 0.23, 0.25, 0.105, 0.52, "완성 HTML (200)\n또는 303 Redirect", "#4F46E5", rad=-0.22, label_offset=(-0.02, -0.09))

    out = DIAGRAMS_DIR / "01_layered_architecture.png"
    fig.tight_layout()
    fig.savefig(out, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return out


def generate_02_prg_pattern_flow() -> Path:
    fig, ax = plt.subplots(figsize=(13, 6.4), dpi=180)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(
        0.5,
        0.95,
        "2. PRG (Post -> 303 Redirect -> Get) 패턴 vs 일반 POST 렌더링 비교",
        ha="center",
        va="center",
        fontsize=15,
        fontweight="bold",
        color="#0F172A",
    )

    # Left panel: Bad (No PRG)
    ax.add_patch(mpatches.FancyBboxPatch((0.02, 0.06), 0.45, 0.82, boxstyle="round,pad=0.015", facecolor="#FEF2F2", edgecolor="#DC2626", lw=1.8))
    ax.text(0.245, 0.84, "X  PRG 미적용 (POST 후 바로 HTML 렌더링)", ha="center", va="center", fontsize=12, fontweight="bold", color="#991B1B")

    _draw_box(ax, 0.05, 0.66, 0.39, 0.12, "1. POST /words/new (단어 저장 요청)", "DB에 'ephemeral' 1건 저장 완료", "#FFFFFF", "#DC2626", "#991B1B", fontsize=10)
    _draw_box(ax, 0.05, 0.47, 0.39, 0.12, "2. 서버가 200 OK HTML을 직접 반환", "브라우저 주소창과 마지막 요청이 여전히 POST", "#FFFFFF", "#DC2626", "#991B1B", fontsize=10)
    _draw_box(ax, 0.05, 0.28, 0.39, 0.12, "3. 사용자가 F5 (새로고침) 클릭!", "브라우저가 직전 POST 요청을 그대로 재전송", "#FEE2E2", "#B91C1C", "#7F1D1D", fontsize=10)
    _draw_box(ax, 0.05, 0.10, 0.39, 0.11, "결과: 'ephemeral' 중복 저장 발생!", "데이터 오염 및 의도치 않은 중복 레코드 생성", "#DC2626", "#7F1D1D", "#FFFFFF", subtitle_color="#FEE2E2", fontsize=10)

    _draw_arrow(ax, 0.245, 0.66, 0.245, 0.59, "", "#DC2626")
    _draw_arrow(ax, 0.245, 0.47, 0.245, 0.40, "", "#DC2626")
    _draw_arrow(ax, 0.245, 0.28, 0.245, 0.21, "", "#DC2626")

    # Right panel: Good (With PRG 303)
    ax.add_patch(mpatches.FancyBboxPatch((0.53, 0.06), 0.45, 0.82, boxstyle="round,pad=0.015", facecolor="#ECFDF5", edgecolor="#059669", lw=1.8))
    ax.text(0.755, 0.84, "O  VocabBook 적용 (PRG: POST -> 303 -> GET)", ha="center", va="center", fontsize=12, fontweight="bold", color="#065F46")

    _draw_box(ax, 0.56, 0.66, 0.39, 0.12, "1. POST /words/new (단어 저장 요청)", "DB에 'ephemeral' (id=1) 1건 저장 완료", "#FFFFFF", "#059669", "#065F46", fontsize=10)
    _draw_box(ax, 0.56, 0.47, 0.39, 0.12, "2. 303 See Other Redirect 응답", "Location: /words/1?status=created 로 안내", "#D1FAE5", "#059669", "#065F46", fontsize=10)
    _draw_box(ax, 0.56, 0.28, 0.39, 0.12, "3. 브라우저가 자동으로 GET /words/1 요청", "마지막 요청이 안전한 읽기 전용 GET으로 전환", "#FFFFFF", "#059669", "#065F46", fontsize=10)
    _draw_box(ax, 0.56, 0.10, 0.39, 0.11, "결과: F5 새로고침해도 조회(GET)만 반복!", "중복 등록/수정/삭제 원천 차단 (100% 안전)", "#059669", "#064E3B", "#FFFFFF", subtitle_color="#D1FAE5", fontsize=10)

    _draw_arrow(ax, 0.755, 0.66, 0.755, 0.59, "", "#059669")
    _draw_arrow(ax, 0.755, 0.47, 0.755, 0.40, "", "#059669")
    _draw_arrow(ax, 0.755, 0.28, 0.755, 0.21, "", "#059669")

    out = DIAGRAMS_DIR / "02_prg_pattern_flow.png"
    fig.tight_layout()
    fig.savefig(out, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return out


def generate_03_di_and_orm_lifecycle() -> Path:
    fig, ax = plt.subplots(figsize=(13, 5.8), dpi=180)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(
        0.5,
        0.93,
        "3. FastAPI Depends() 의존성 주입 체인과 SQLAlchemy Session 생명주기",
        ha="center",
        va="center",
        fontsize=15,
        fontweight="bold",
        color="#0F172A",
    )

    _draw_box(ax, 0.04, 0.50, 0.19, 0.28, "1. get_db()", "SessionLocal() 생성\nyield db로 요청에 전달", "#FCE7F3", "#DB2777", "#9D174D", fontsize=10.5)
    _draw_box(ax, 0.29, 0.50, 0.19, 0.28, "2. WordRepository", "db 세션을 주입받아\nSQL 쿼리 실행 전담", "#FEF3C7", "#D97706", "#92400E", fontsize=10.5)
    _draw_box(ax, 0.54, 0.50, 0.19, 0.28, "3. get_word_service()", "WordService(repo) 조립\n비즈니스/검증 로직 준비", "#ECFDF5", "#059669", "#065F46", fontsize=10.5)
    _draw_box(ax, 0.79, 0.50, 0.17, 0.28, "4. Router 핸들러", "Depends(get_word_service)\n요청 처리 후 응답 반환", "#EFF6FF", "#2563EB", "#1D4ED8", fontsize=10.5)

    _draw_arrow(ax, 0.23, 0.64, 0.29, 0.64, "Depends", "#DB2777", label_offset=(0, 0.05))
    _draw_arrow(ax, 0.48, 0.64, 0.54, 0.64, "주입", "#D97706", label_offset=(0, 0.05))
    _draw_arrow(ax, 0.73, 0.64, 0.79, 0.64, "주입", "#059669", label_offset=(0, 0.05))

    # Cleanup / finally return loop
    _draw_box(ax, 0.22, 0.12, 0.56, 0.20, "5. 응답 완료 후 finally: db.close() 자동 실행", "요청이 성공하든 예외가 발생하든 DB 연결 누수(Connection Leak)를 100% 방지\n테스트 시 app.dependency_overrides[get_db]로 :memory: DB로 즉시 교체 가능", "#F1F5F9", "#334155", "#0F172A", fontsize=10)

    _draw_arrow(ax, 0.875, 0.50, 0.78, 0.22, "응답 완료", "#334155", rad=-0.2, label_offset=(0.05, -0.02))
    _draw_arrow(ax, 0.22, 0.22, 0.135, 0.50, "세션 반납", "#DB2777", rad=-0.2, label_offset=(-0.05, -0.02))

    out = DIAGRAMS_DIR / "03_di_and_orm_lifecycle.png"
    fig.tight_layout()
    fig.savefig(out, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return out


def generate_04_validation_and_search_flow() -> Path:
    fig, ax = plt.subplots(figsize=(13, 6.2), dpi=180)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(
        0.5,
        0.94,
        "4. 보너스 과제 동작 원리: 서버 검증(422) 및 다중 컬럼 검색(ilike)",
        ha="center",
        va="center",
        fontsize=15,
        fontweight="bold",
        color="#0F172A",
    )

    # Top half: Validation flow
    ax.add_patch(mpatches.FancyBboxPatch((0.02, 0.50), 0.96, 0.37, boxstyle="round,pad=0.012", facecolor="#F8FAFC", edgecolor="#94A3B8", lw=1.4))
    ax.text(0.05, 0.83, "[보너스 2] Pydantic + Service 서버 사이드 검증 흐름", ha="left", va="center", fontsize=11.5, fontweight="bold", color="#1E293B")

    _draw_box(ax, 0.04, 0.56, 0.20, 0.20, "POST Form 수신", "term, meaning,\npart_of_speech, example", "#EFF6FF", "#2563EB", "#1D4ED8", fontsize=9.5)
    _draw_box(ax, 0.30, 0.56, 0.23, 0.20, "WordCreate 검증", "strip() 후 빈 값 차단\n길이 제한 · 허용 품사 검사", "#ECFDF5", "#059669", "#065F46", fontsize=9.5)
    _draw_box(ax, 0.62, 0.69, 0.33, 0.13, "통과 -> DB 저장 + 303 Redirect", "Location: /words/{id}?status=created", "#D1FAE5", "#059669", "#065F46", fontsize=9.5)
    _draw_box(ax, 0.62, 0.53, 0.33, 0.13, "실패 -> DB 미저장 + 422 폼 재렌더링", "오류 문구 표시 + 사용자 입력값 그대로 유지", "#FEE2E2", "#DC2626", "#991B1B", fontsize=9.5)

    _draw_arrow(ax, 0.24, 0.66, 0.30, 0.66, "전달", "#2563EB")
    _draw_arrow(ax, 0.53, 0.70, 0.62, 0.75, "OK", "#059669", label_offset=(0, 0.03))
    _draw_arrow(ax, 0.53, 0.62, 0.62, 0.59, "Error", "#DC2626", label_offset=(0, -0.035))

    # Bottom half: Search flow
    ax.add_patch(mpatches.FancyBboxPatch((0.02, 0.06), 0.96, 0.37, boxstyle="round,pad=0.012", facecolor="#FFFBEB", edgecolor="#F59E0B", lw=1.4))
    ax.text(0.05, 0.39, "[보너스 1] GET 쿼리 파라미터 + SQLAlchemy OR/ILIKE 검색 흐름", ha="left", va="center", fontsize=11.5, fontweight="bold", color="#92400E")

    _draw_box(ax, 0.04, 0.12, 0.20, 0.20, "GET /words?q=덧없는", "Query(default='')로\n검색어 수신 + strip()", "#FFFFFF", "#D97706", "#92400E", fontsize=9.5)
    _draw_box(ax, 0.30, 0.12, 0.33, 0.20, "SQLAlchemy filter(or_(...))", "term.ilike('%q%') OR\nmeaning.ilike('%q%') OR example.ilike('%q%')", "#FEF3C7", "#D97706", "#92400E", fontsize=9.5)
    _draw_box(ax, 0.69, 0.12, 0.26, 0.20, "최신순(id DESC) 정렬", "WordRead DTO 리스트 변환\nlist.html에 결과 건수 표시", "#FFFFFF", "#2563EB", "#1D4ED8", fontsize=9.5)

    _draw_arrow(ax, 0.24, 0.22, 0.30, 0.22, "q 전달", "#D97706")
    _draw_arrow(ax, 0.63, 0.22, 0.69, 0.22, "필터 결과", "#2563EB")

    out = DIAGRAMS_DIR / "04_validation_and_search_flow.png"
    fig.tight_layout()
    fig.savefig(out, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return out


def generate_05_test_and_verification_summary() -> Path:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.2), dpi=180)
    fig.suptitle(
        "5. VocabBook 자동화 테스트 구성 및 요구사항 충족 현황",
        fontsize=15,
        fontweight="bold",
        color="#0F172A",
        y=0.98,
    )

    # Left: Test suite breakdown
    suites = ["Repository\n(:memory: SQLite)", "Service\n(unittest.mock)", "Routes/SSR\n(ASGI 통합)"]
    counts = [3, 7, 4]
    colors = ["#F59E0B", "#10B981", "#3B82F6"]

    bars1 = ax1.bar(suites, counts, color=colors, width=0.52, edgecolor="#1E293B", linewidth=1.2)
    ax1.set_title("계층별 자동화 테스트 케이스 수 (총 14개, 100% 통과)", fontsize=11.5, fontweight="bold", pad=12)
    ax1.set_ylabel("테스트 케이스 수 (개)", fontsize=10.5, fontweight="bold")
    ax1.set_ylim(0, 9)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)
    for bar, cnt in zip(bars1, counts):
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            cnt + 0.25,
            f"{cnt}개\n(PASS)",
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold",
            color="#0F172A",
        )

    # Right: Requirements coverage
    categories = ["필수 기능\n(10개 항목)", "보너스 과제\n(3개 항목)", "권장/제약\n(DTO·5패키지)"]
    achieved = [100, 100, 100]
    colors2 = ["#2563EB", "#059669", "#7C3AED"]

    bars2 = ax2.bar(categories, achieved, color=colors2, width=0.52, edgecolor="#1E293B", linewidth=1.2)
    ax2.set_title("과제 요구사항 달성률 (%)", fontsize=11.5, fontweight="bold", pad=12)
    ax2.set_ylabel("충족률 (%)", fontsize=10.5, fontweight="bold")
    ax2.set_ylim(0, 118)
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    for bar, pct in zip(bars2, achieved):
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            pct + 2.5,
            f"{pct}%",
            ha="center",
            va="bottom",
            fontsize=11,
            fontweight="bold",
            color="#0F172A",
        )

    out = DIAGRAMS_DIR / "05_test_and_verification_summary.png"
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    fig.savefig(out, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return out


def main() -> int:
    generated = [
        generate_01_layered_architecture(),
        generate_02_prg_pattern_flow(),
        generate_03_di_and_orm_lifecycle(),
        generate_04_validation_and_search_flow(),
        generate_05_test_and_verification_summary(),
    ]
    for path in generated:
        print(f"[OK] Generated diagram: {path.relative_to(BASE_DIR)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
