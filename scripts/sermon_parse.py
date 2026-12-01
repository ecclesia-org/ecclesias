"""영해설교 영상 제목에서 성경 책·장·절을 읽어 내는 도구."""
import re

BOOKS = [
    # (이름, 주소용 영문, 제목에 나올 수 있는 표기)
    ("창세기", "genesis", ["창세기"]),
    ("출애굽기", "exodus", ["출애굽기"]),
    ("십계명", "ten-commandments", ["십계명"]),
    ("주기도문", "lords-prayer", ["주기도문"]),
    ("마태복음", "matthew", ["마태복음"]),
    ("마가복음", "mark", ["마가복음"]),
    ("누가복음", "luke", ["누가복음"]),
    ("요한복음", "john", ["요한복음"]),
    ("계시록", "revelation", ["요한계시록", "계시록", "묵시록"]),
    ("새 교회 교리해설", "doctrine", []),
]
BOOK_SLUG = {name: slug for name, slug, _ in BOOKS}
MAX_CHAPTER = {"창세기": 50, "출애굽기": 40, "마태복음": 28, "마가복음": 16, "누가복음": 24, "요한복음": 21, "계시록": 22}
SLUG_BOOK = {slug: name for name, slug, _ in BOOKS}

_ALIASES = sorted(((a, name) for name, _, al in BOOKS for a in al), key=lambda x: -len(x[0]))


def parse_title(title, default_book=None):
    t = title.replace(" ", " ")
    book = default_book
    for alias, name in _ALIASES:
        if t.startswith(alias) or (default_book is None and alias in t[:12]):
            book = name
            break
    chapter = None
    verses = ""
    m = re.search(r"(\d+)\s*장\s*([\d\s,~\-–]*\d)?", t)
    if m:
        chapter = int(m.group(1))
        verses = re.sub(r"\s+", "", m.group(2) or "").replace("~", "-").replace("–", "-")
        # 제목 오타(예: "127장" → 27장) 바로잡기
        mx = MAX_CHAPTER.get(book)
        if mx and chapter > mx and str(chapter).startswith("1") and 0 < int(str(chapter)[1:]) <= mx:
            chapter = int(str(chapter)[1:])
    elif book in ("십계명", "주기도문"):
        n = re.search(r"\.(\d+)\s*$", t)
        chapter = int(n.group(1)) if n else None
    return {"book": book, "chapter": chapter, "verses": verses}


def is_sermon_title(title):
    """새로 올라온 영상이 '영해설교'(1시간 설교)인지 가려냄: 쇼츠는 제외."""
    if "#shorts" in title.lower():
        return False
    for alias, _ in _ALIASES:
        if re.match(rf"^\s*{alias}\s*(영해설교)?\s*\d+\s*장", title):
            return True
    return False


def verse_start(v):
    m = re.match(r"(\d+)", v or "")
    return int(m.group(1)) if m else 0
