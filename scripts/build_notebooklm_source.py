"""Google NotebookLM 업로드용 순수 프로덕션 소스코드 단일 텍스트화 빌더."""

from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_FILE = BASE_DIR / "NOTEBOOKLM_FULL_SOURCE.txt"

# 오직 순수 프로덕션 구현 소스 코드 8개 파일만 포함 (테스트/스크립트/문서 제외)
SOURCE_FILES: list[str] = [
    "main.py",
    "database.py",
    "models/word.py",
    "schemas/word.py",
    "repositories/word_repository.py",
    "services/word_service.py",
    "routers/home.py",
    "routers/words.py",
]


def build_notebooklm_source() -> Path:
    sections: list[str] = [
        "=" * 80,
        "VocabBook (codyssey-b6-02) - PURE PRODUCTION SOURCE CODE (2-TIER COMMENTED)",
        f"Total Included Files: {len(SOURCE_FILES)}",
        "=" * 80,
        "",
    ]

    for idx, rel_path in enumerate(SOURCE_FILES, 1):
        full_path = BASE_DIR / rel_path
        if not full_path.exists():
            raise FileNotFoundError(f"소스 파일을 찾을 수 없습니다: {rel_path}")
        code = full_path.read_text(encoding="utf-8").rstrip()
        sections.extend(
            [
                "#" * 80,
                f"# FILE [{idx}/{len(SOURCE_FILES)}]: {rel_path}",
                "#" * 80,
                code,
                "",
                "",
            ]
        )

    OUTPUT_FILE.write_text("\n".join(sections), encoding="utf-8")
    return OUTPUT_FILE


def main() -> int:
    out = build_notebooklm_source()
    size_kb = out.stat().st_size / 1024
    print(f"[OK] Built {out.name} ({len(SOURCE_FILES)} files, {size_kb:.1f} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
