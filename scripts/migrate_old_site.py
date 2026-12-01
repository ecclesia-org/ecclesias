"""옛 홈페이지(ecclesias.org) 자료를 새 홈페이지 형식으로 옮기는 일회용 스크립트.

사용: python scripts/migrate_old_site.py <old.json> <img_map.json>
- content/posts/<번호>.md  : 글 395편 (머리말 + 본문 HTML)
- content/data/sermons.json : 영해설교 영상 목록
"""
import html
import json
import re
import sys
from pathlib import Path

import markdown
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from sermon_parse import parse_title, BOOK_SLUG  # noqa: E402

old = json.load(open(sys.argv[1], encoding="utf-8"))
img_map = json.load(open(sys.argv[2], encoding="utf-8"))

# 옛 게시판 → 새 분류(category) · 세부 칸(sub)
BOARD_MAP = {
    "board1": ("swedenborg-works", "하나님의 모양과 형상"),
    "rwdboard": ("swedenborg-works", "말씀에 대한 바른 이해"),
    "board3": ("swedenborg-works", "영적인 표징과 표의"),
    "board2": ("swedenborg-works", "새 예루살렘 사대교리"),
    "photo": ("swedenborg-works", "새 교회 교리해설"),
    "board4": ("swedenborg-works", "스베덴보리 생애와 신학사상"),
    "board5": ("news", "알림"),
    "board6": ("news", "출간 소식"),
}


def classify(p):
    cat, sub = BOARD_MAP[p["board"]]
    if p["board"] == "board6":
        t = p["title"]
        if "스베덴보리" in t:
            return "swedenborg-works", "스베덴보리 생애와 신학사상"
        if re.search(r"평가|소개문|ChatGPT|Gemini", t):
            return "arcana", "책 소개·평가"
    return cat, sub


MD_HINT = re.compile(r"^(#{1,4} |\*\*|- |&gt; |\d+\. )", re.M)


def is_markdown(body_html):
    paras = re.findall(r"<p>(.*?)</p>", body_html, re.S)
    if not paras:
        return False
    hits = sum(1 for x in paras if MD_HINT.match(x.strip()))
    return hits >= 3


def md_to_html(body_html):
    paras = re.findall(r"<p>(.*?)</p>", body_html, re.S)
    lines = []
    for x in paras:
        x = x.replace("<br>", "\n")
        x = re.sub(r"<(?!/?mark)[^>]+>", "", x)
        x = html.unescape(x)
        lines.append(x.strip())
        lines.append("")
    text = "\n".join(lines)
    # 목록 앞뒤 줄바꿈 정리
    text = re.sub(r"\n(\d+\. |- )", r"\n\n\1", text)
    return markdown.markdown(text, extensions=["extra", "sane_lists"])


def fix_images(body):
    def rep(m):
        url = m.group(1)
        if url in img_map:
            return f'<img src="/assets/posts/{img_map[url]}" alt="" loading="lazy">'
        if url.startswith("data:") or url.endswith(".gif"):
            return ""
        return m.group(0)
    return re.sub(r'<img src="([^"]+)">', rep, body)


out_dir = ROOT / "content" / "posts"
out_dir.mkdir(parents=True, exist_ok=True)
for f in out_dir.glob("*.md"):
    f.unlink()

for p in old["posts"]:
    cat, sub = classify(p)
    body = p["html"]
    if is_markdown(body):
        body = md_to_html(body)
    body = fix_images(body)
    body = re.sub(r"<p>\s*</p>", "", body)
    meta = {
        "title": p["title"],
        "date": p["date"] or "2018-02-24",
        "category": cat,
        "sub": sub,
        "old_board": p["board"],
    }
    text = "---\n" + yaml.safe_dump(meta, allow_unicode=True, sort_keys=False) + "---\n" + body.strip() + "\n"
    (out_dir / f"{p['idx']}.md").write_text(text, encoding="utf-8")

# 영해설교 영상
sermons = []
seen = set()
for v in old["videos"]:
    if v["id"] in seen:
        continue
    seen.add(v["id"])
    info = parse_title(v["title"], default_book=v["book"])
    sermons.append({
        "id": v["id"],
        "title": v["title"].strip(),
        "desc": v["desc"].strip(),
        "book": v["book"],
        "slug": BOOK_SLUG[v["book"]],
        "chapter": info["chapter"],
        "verses": info["verses"],
        "seq": -v["order"],  # 옛 홈페이지는 최신이 앞 → 오래된 것부터
        "source": "old-site",
    })
json.dump({"sermons": sermons}, open(ROOT / "content/data/sermons.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("posts", len(old["posts"]), "sermons", len(sermons))
