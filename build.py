"""새 예루살렘 선교회 홈페이지 만들기.

    python build.py            → _site/ 폴더에 홈페이지 전체를 만듭니다.

글은 content/posts/*.md, 영상은 content/data/sermons.json,
최신 영상은 content/data/latest.json, 기본 정보는 content/data/site.yaml 에 있습니다.
"""
import json
import re
import shutil
from datetime import date
from html import unescape
from pathlib import Path

import yaml
import markdown
from jinja2 import Environment, FileSystemLoader, select_autoescape

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "_site"
import os
import sys
# 임시 주소(ecclesia-org.github.io/ecclesias/)에서 볼 때만 쓰는 앞머리. 진짜 주소(www.ecclesias.org)에서는 비워 둡니다.
BASE = os.environ.get("SITE_BASE", "").rstrip("/")
sys.path.insert(0, str(ROOT / "scripts"))
from sermon_parse import BOOKS, BOOK_SLUG, verse_start  # noqa: E402

site = yaml.safe_load(open(ROOT / "content/data/site.yaml", encoding="utf-8"))
books = yaml.safe_load(open(ROOT / "content/data/books.yaml", encoding="utf-8"))
sermons = json.load(open(ROOT / "content/data/sermons.json", encoding="utf-8"))["sermons"]
latest = json.load(open(ROOT / "content/data/latest.json", encoding="utf-8"))
_pdata = json.load(open(ROOT / "content/data/pastor_shorts.json", encoding="utf-8"))
pastor = _pdata["videos"]
# 「새로 올라온 영상」에서 뺄 것: 목자님 아바타 쇼츠(선교회 TV·교회비의판 모두)와 1시간 영해설교
_hide = set(_pdata.get("hide_ids", [])) | set(_pdata.get("extra_ids", [])) | {v["id"] for v in pastor}


def _is_avatar(v):
    return "#shorts" in v["title"] and re.search(r"#(마태|마가|누가|요한)복음", v["title"]) is not None
words_data = json.load(open(ROOT / "content/data/words.json", encoding="utf-8")) if (ROOT / "content/data/words.json").exists() else {"words": []}

words_en = json.load(open(ROOT / "content/data/words_en.json", encoding="utf-8"))
for _w in words_en["words"]:
    _w["url"] = f"/en/words/{_w['slug']}/"

q_en = json.load(open(ROOT / "content/data/questions_en.json", encoding="utf-8"))
_SRC = {"HH": "Heaven and Hell", "DP": "Divine Providence", "AC": "Arcana Coelestia", "TCR": "True Christian Religion",
        "NJHD": "The New Jerusalem and Its Heavenly Doctrine", "NJFD Lord": "Doctrine of the Lord"}
for _w in q_en["items"]:
    _w["url"] = f"/en/questions/{_w['slug']}/"
    _g = {}
    for _s in _w["src"]:
        _b, _n = _s.rsplit(" ", 1)
        _g.setdefault(_b, []).append(_n)
    _w["src_text"] = "; ".join(f"{_SRC[b]} {', '.join(n)}" for b, n in _g.items())

q_ko = json.load(open(ROOT / "content/data/questions_ko.json", encoding="utf-8"))["items"]
for _w in q_ko:
    _w["url"] = f"/posts/q-{_w['slug']}/"
easy_ko = json.load(open(ROOT / "content/data/words_easy_ko.json", encoding="utf-8"))["words"]
_BK = {"1 Kings": "열왕기상", "2 Kings": "열왕기하", "2 Samuel": "사무엘하", "1 Samuel": "사무엘상", "Deuteronomy": "신명기", "Exodus": "출애굽기", "Ezekiel": "에스겔",
       "Genesis": "창세기", "Hosea": "호세아", "Isaiah": "이사야", "Jeremiah": "예레미야", "Joel": "요엘", "John": "요한복음", "Jonah": "요나", "Leviticus": "레위기",
       "Luke": "누가복음", "Malachi": "말라기", "Mark": "마가복음", "Matthew": "마태복음", "Psalm": "시편", "Revelation": "요한계시록", "Zechariah": "스가랴"}
for _w in words_en["words"]:
    if _w["slug"] in easy_ko:
        easy_ko[_w["slug"]]["exs"] = [(f"{_BK.get(r.rsplit(' ', 1)[0], r.rsplit(' ', 1)[0])} {r.rsplit(' ', 1)[1]}", t)
                                      for (r, _), t in zip(_w["ex"], easy_ko[_w["slug"]]["ex"])]

env = Environment(loader=FileSystemLoader(ROOT / "templates"), autoescape=select_autoescape(["html"]))
env.policies["json.dumps_kwargs"] = {"ensure_ascii": False, "sort_keys": False}
env.filters["num"] = lambda n: f"{n:,}"
# 영상 제목 끝의 #해시태그는 화면에서 뺍니다
env.filters["notags"] = lambda t: re.sub(r"\s*#\S+", "", t or "").strip() or t


def strip_tags(h):
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", h))).strip()


# ── 글 읽기 ─────────────────────────────────────────
posts = []
for f in sorted((ROOT / "content/posts").glob("*.md")):
    raw = f.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
    meta = yaml.safe_load(m.group(1))
    body = m.group(2)
    if meta.get("format") == "markdown":
        body = markdown.markdown(body, extensions=["extra", "sane_lists"])
    # 유튜브 주소를 넣었으면 영상 번호만 뽑기
    yt = str(meta.get("youtube") or "")
    m2 = re.search(r"(?:v=|youtu\.be/|shorts/|embed/)([\w-]{11})", yt) or re.fullmatch(r"([\w-]{11})", yt.strip())
    meta["youtube"] = m2.group(1) if m2 else ""
    meta["id"] = f.stem
    meta["date"] = str(meta.get("date", ""))
    meta["body"] = body
    meta["url"] = f"/posts/{f.stem}/"
    meta["excerpt"] = strip_tags(body)[:140]
    posts.append(meta)
posts.sort(key=lambda p: (p["date"], int(p["id"]) if p["id"].isdigit() else 0), reverse=True)

cats = {c["slug"]: c for c in site["categories"]}
for c in site["categories"]:
    c["posts"] = [p for p in posts if p["category"] == c["slug"]]
    c["url"] = f"/library/{c['slug']}/"
    c["sub_counts"] = [(s, sum(1 for p in c["posts"] if p.get("sub") == s)) for s in c["subs"]]
    extra = sorted({p.get("sub") for p in c["posts"]} - set(c["subs"]) - {None})
    c["sub_counts"] += [(s, sum(1 for p in c["posts"] if p.get("sub") == s)) for s in extra]

# ── 영해설교 정리 ───────────────────────────────────
book_list = []
for name, slug, _ in BOOKS:
    vs = [s for s in sermons if s["slug"] == slug]
    if not vs:
        continue
    vs.sort(key=lambda s: (s["chapter"] is None, s["chapter"] or 0, verse_start(s["verses"]), s["seq"]))
    groups = []
    chaptered = name not in ("십계명", "주기도문", "새 교회 교리해설")
    if not chaptered:
        groups = [{"chapter": None, "videos": vs}]
    for s in (vs if chaptered else []):
        key = s["chapter"]
        if not groups or groups[-1]["chapter"] != key:
            groups.append({"chapter": key, "videos": []})
        groups[-1]["videos"].append(s)
    # 성경 장으로 묶인 관련 글 (글 머리말의 scripture: "마태복음 5")
    for g in groups:
        g["posts"] = [p for p in posts if p.get("scripture") and str(p["scripture"]).split()[0] == name
                      and g["chapter"] is not None and str(g["chapter"]) in str(p["scripture"]).split()[1:2]]
    book_list.append({"name": name, "slug": slug, "count": len(vs), "groups": groups,
                      "chaptered": chaptered,
                      "url": f"/sermons/{slug}/"})

for s in sermons:
    s["label"] = (f"{s['chapter']}장 {s['verses']}절" if s["verses"] else f"{s['chapter']}장") if s["chapter"] and s["book"] not in ("십계명", "주기도문") else ""

# ── 설교 MP3 (구글 드라이브 content/data/sermon_mp3_drive.json, 없으면 인터넷 아카이브 sermon_mp3.json) ──
from urllib.parse import quote as _q
_mp3p = ROOT / "content/data/sermon_mp3.json"
mp3data = json.load(open(_mp3p, encoding="utf-8")) if _mp3p.exists() else {"items": []}

def _vnorm(v):
    return re.sub(r"\s+", "", str(v or "")).replace("~", "-")

def mp3_parse(name):
    """파일 이름에서 장·절을 읽습니다. 예) 마가복음영해설교13장24-27.mp3, 십계명영해설교 특강.3.mp3"""
    stem = re.sub(r"\.mp3$", "", name, flags=re.I)
    m = re.search(r"(\d+)\s*장\s*([\d]+(?:\s*[-~]\s*\d+)?)?", stem)
    if m:
        return int(m.group(1)), _vnorm(m.group(2) or "")
    m = re.search(r"\.(\d+)$", stem)
    if m:
        return int(m.group(1)), ""
    return None, ""

mp3_by_book = {}
_drvp = ROOT / "content/data/sermon_mp3_drive.json"
if _drvp.exists():
    # 구글 드라이브(선교회 TV 계정 「유튜브동영상mp3」 폴더, 링크 공개)에 보관한 설교 MP3
    _drv = json.load(open(_drvp, encoding="utf-8"))
    for book, b in _drv.get("books", {}).items():
        for f in b.get("files", []):
            ch, vs = mp3_parse(f["name"])
            mp3_by_book.setdefault(book, []).append({
                "name": f["name"], "chapter": ch, "verses": vs, "id": f["id"], "mb": f.get("mb"),
                "url": f"https://drive.usercontent.google.com/download?id={f['id']}&export=download",
                "item": f"https://drive.google.com/drive/folders/{b['folder_id']}"})
else:
    for it in mp3data.get("items", []):
        if it.get("status") != "done":      # 올리기가 끝나 확인된 것만 홈페이지에 보입니다
            continue
        for f in it.get("files", []):
            ch, vs = mp3_parse(f)
            mp3_by_book.setdefault(it["book"], []).append({
                "name": f, "chapter": ch, "verses": vs, "id": re.sub(r"\W+", "-", f),
                "url": f"https://archive.org/download/{it['identifier']}/{_q(f)}",
                "item": f"https://archive.org/details/{it['identifier']}"})
_mp3_index = {(b, f["chapter"], f["verses"]): f for b, fs in mp3_by_book.items() for f in fs}
def _v1(v):
    m = re.match(r"\d+", _vnorm(v))
    return m.group(0) if m else ""
# 새로 올린 영상(source: youtube)은 절 범위가 조금 달라도(예: 영상 제목 4-7절, 파일 이름 4-8) 같은 장·같은 첫 절이면 하나로 잇습니다.
_mp3_first = {}
for b, fs in mp3_by_book.items():
    for f in fs:
        _mp3_first.setdefault((b, f["chapter"], _v1(f["verses"])), []).append(f)
for s in sermons:
    f = _mp3_index.get((s["book"], s["chapter"], _vnorm(s["verses"])))
    if not f and s.get("source") == "youtube" and _v1(s["verses"]):
        c = _mp3_first.get((s["book"], s["chapter"], _v1(s["verses"])), [])
        f = c[0] if len(c) == 1 else None
    if f:
        s["mp3"] = f"/mp3/{BOOK_SLUG[s['book']]}/#f-{f['id']}"

mp3_books = []
for name, slug, _ in BOOKS:
    fs = mp3_by_book.get(name)
    if not fs:
        continue
    fs.sort(key=lambda f: (f["chapter"] is None, f["chapter"] or 0, verse_start(f["verses"]), f["name"]))
    chaptered = name not in ("십계명", "주기도문", "새 교회 교리해설")
    groups = []
    for f in fs:
        if chaptered and f["chapter"]:
            f["label"] = f"{name} {f['chapter']}장" + (f" {f['verses']}절" if f["verses"] else "")
        else:
            f["label"] = f"{name} 영해설교 {f['chapter']}" if f["chapter"] else re.sub(r"\.mp3$", "", f["name"])
        key = f["chapter"] if chaptered else None
        if not groups or groups[-1]["chapter"] != key:
            groups.append({"chapter": key, "files": []})
        groups[-1]["files"].append(f)
    mp3_books.append({"name": name, "slug": slug, "count": len(fs), "groups": groups,
                      "chaptered": chaptered, "url": f"/mp3/{slug}/", "item": fs[0]["item"]})
total_mp3 = sum(b["count"] for b in mp3_books)

# ── 최신 영상 ───────────────────────────────────────
home_channels = []
for key in ("sermon", "ko", "en"):
    ch = dict(site["channels"][key])
    vids = [v for v in latest["channels"].get(key, {}).get("videos", [])
            if v["id"] not in _hide and not _is_avatar(v)]
    if key == "sermon":  # 1시간 영해설교는 「영해설교」 메뉴에 따로 있으므로 쇼츠만
        vids = [v for v in vids if "#shorts" in v["title"].lower()]
    ch["video"] = vids[0] if vids else None
    ch["videos"] = vids
    home_channels.append(ch)

vols = {v["vol"]: v for v in books["volumes"]}
strip = []
for n in range(1, books["total"] + 1):
    v = vols.get(n, {"vol": n, "published": False})
    strip.append(v)
published = [v for v in books["volumes"] if v.get("published")]

common = dict(site=site, cats=site["categories"], year=date.today().year,
              total_posts=len(posts), total_sermons=len(sermons), book_list=book_list,
              published=published, strip=strip, channels=home_channels, pastor=pastor,
              mp3_books=mp3_books, total_mp3=total_mp3)


def render(tpl, path, **kw):
    out = OUT / path.lstrip("/")
    if path.endswith("/"):
        out = out / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(env.get_template(tpl).render(**common, page_path=path, **kw), encoding="utf-8")


# ── AI·검색엔진용 정보표(JSON-LD) ──────────────────
ORG = {"@type": "Organization", "@id": f"{site['domain']}/#org", "name": site["name"],
       "alternateName": [site.get("name_en", ""), "Arcana Ecclesia"], "url": site["domain"] + "/",
       "logo": f"{site['domain']}/assets/icons/apple-touch-icon.png", "email": site.get("email", ""),
       "sameAs": [c["url"] for c in site["channels"].values()]}
AUTHOR = {"@type": "Person", "@id": f"{site['domain']}/#ra", "name": "라정채", "alternateName": "Ra Jeong-chae",
          "jobTitle": "새 예루살렘 선교회 목자", "worksFor": {"@id": f"{site['domain']}/#org"},
          "url": f"{site['domain']}/about/"}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def ld(*items):
    return {"@context": "https://schema.org", "@graph": list(items)}


def ld_post(p, cat):
    url = site["domain"] + p["url"]
    a = {"@type": "Article", "@id": url + "#article", "headline": p["title"][:110], "url": url,
         "mainEntityOfPage": url, "inLanguage": "en" if "English" in (p.get("sub") or "") else "ko", "description": p["excerpt"],
         "articleSection": " · ".join(x for x in [cat["name"] if cat else "", p.get("sub") or ""] if x),
         "publisher": {"@id": f"{site['domain']}/#org"},
         "isPartOf": {"@type": "WebSite", "name": site["name"], "url": site["domain"] + "/"}}
    a["author"] = {"@id": f"{site['domain']}/#org"} if p["category"] == "swedenborg-works" else {"@id": f"{site['domain']}/#ra"}
    if DATE_RE.match(p["date"]):
        a["datePublished"] = p["date"]
    if p.get("scripture"):
        a["about"] = f"{p['scripture']}장"
    if p.get("youtube"):
        a["image"] = f"https://i.ytimg.com/vi/{p['youtube']}/hqdefault.jpg"
        v = {"@type": "VideoObject", "name": p["title"], "description": p["excerpt"] or p["title"],
             "thumbnailUrl": a["image"], "embedUrl": f"https://www.youtube.com/embed/{p['youtube']}",
             "url": f"https://www.youtube.com/watch?v={p['youtube']}"}
        if DATE_RE.match(p["date"]):
            v["uploadDate"] = p["date"]
        a["video"] = v
    else:
        a["image"] = f"{site['domain']}/assets/og-main.jpg"
    return ld(a, ORG, AUTHOR)


def ld_word(w):
    url = site["domain"] + w["url"]
    return ld({"@type": "DefinedTerm", "@id": url, "name": w["word"], "url": url, "description": w["summary"],
               "inLanguage": "ko",
               "inDefinedTermSet": {"@type": "DefinedTermSet", "name": "표징어 사전 — 『교회비의』 영적인 뜻 풀이",
                                    "url": f"{site['domain']}/words/"}})


def ld_word_en(w):
    url = site["domain"] + w["url"]
    dset = {"@type": "DefinedTermSet", "@id": f"{site['domain']}/en/words/", "name": "Bible Word Dictionary (Arcana Ecclesia)", "url": f"{site['domain']}/en/words/"}
    return ld({"@type": "DefinedTerm", "@id": url, "name": w["word"], "url": url, "description": w["a"], "inLanguage": "en", "inDefinedTermSet": dset},
              {"@type": "Article", "@id": url + "#article", "headline": w["q"][:110], "description": w["a"], "url": url, "mainEntityOfPage": url,
               "inLanguage": "en", "datePublished": words_en["updated"], "image": f"{site['domain']}/assets/og-main.jpg", "about": {"@id": url},
               "author": {"@id": f"{site['domain']}/#ra"}, "publisher": {"@id": f"{site['domain']}/#org"}}, ORG, AUTHOR)


def ld_question_en(w):
    url = site["domain"] + w["url"]
    return ld({"@type": "Article", "@id": url + "#article", "headline": w["q"][:110], "description": w["a"], "url": url, "mainEntityOfPage": url,
               "inLanguage": "en", "datePublished": w.get("date") or q_en["updated"], "image": f"{site['domain']}/assets/og-main.jpg",
               "author": {"@id": f"{site['domain']}/#org"}, "publisher": {"@id": f"{site['domain']}/#org"}},
              {"@type": "FAQPage", "@id": url, "inLanguage": "en", "mainEntity": [{"@type": "Question", "name": w["q"],
               "acceptedAnswer": {"@type": "Answer", "text": w["a"] + " " + w["body"][0]}}]}, ORG)


def ld_book(v):
    url = f"{site['domain']}/books/vol-{v['vol']}/"
    b = {"@type": "Book", "@id": url, "name": f"교회비의(敎會秘義) Arcana Ecclesia 제{v['vol']}권 — {v.get('range', '')}".strip(" —"),
         "url": url, "inLanguage": "ko", "author": {"@id": f"{site['domain']}/#ra"},
         "publisher": {"@type": "Organization", "name": "아르카나 엑클레시아"},
         "isPartOf": {"@type": "BookSeries", "name": "교회비의(敎會秘義) Arcana Ecclesia — 사복음서 영적 해설서"},
         "genre": "성경 영적 해설"}
    if v.get("cover"):
        b["image"] = site["domain"] + v["cover"]
    m = re.match(r"[\d-]{13,17}", str(v.get("isbn", "")))
    if m:
        b["isbn"] = m.group(0)
    return ld(b, AUTHOR, ORG)


def ld_home():
    return ld({"@type": "WebSite", "@id": f"{site['domain']}/#site", "name": site["name"],
               "alternateName": site.get("name_en", ""), "url": site["domain"] + "/", "inLanguage": "ko",
               "description": "스베덴보리의 영적 해설에 기초한 성경 영해 — 영해설교, 사복음서 영해해설서 『교회비의』, 말씀 자료실, 표징어 사전",
               "publisher": {"@id": f"{site['domain']}/#org"},
               "potentialAction": {"@type": "SearchAction", "target": f"{site['domain']}/search/?q={{search_term_string}}",
                                   "query-input": "required name=search_term_string"}}, ORG, AUTHOR)


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "static", OUT)

    render("index.html", "/", jsonld=ld_home(), q_ko=q_ko)
    render("questions_ko.html", "/questions/", q_ko=q_ko, alts=[("ko", "/questions/"), ("en", "/en/questions/")])
    # 공유용 영상 쪽 (/v/영상ID/) — 목자님 쇼츠와 세 채널 최근 영상
    seen = set()
    for v in pastor + [x for ch in home_channels for x in ch["videos"]]:
        if v["id"] in seen:
            continue
        seen.add(v["id"])
        render("video_page.html", f"/v/{v['id']}/", v=v)
    render("sermons_index.html", "/sermons/")
    render("mp3_index.html", "/mp3/")
    for b in mp3_books:
        render("mp3_book.html", b["url"], book=b)
    for b in book_list:
        render("sermons_book.html", b["url"], book=b)
    render("books.html", "/books/", intro_post=next((p for p in posts if "공개 게시용 소개문" in p["title"]), None))
    for v in published:
        related = [p for p in posts if re.search(rf"제\s*{v["vol"]}\s*권|{v["vol"]}권", p["title"]) and p["category"] in ("news", "arcana")]
        render("book.html", f"/books/vol-{v["vol"]}/", vol=v, related=related, jsonld=ld_book(v))
    # ── 표징어 사전 ──
    CHO = "ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ"
    MERGE = {"ㄲ": "ㄱ", "ㄸ": "ㄷ", "ㅃ": "ㅂ", "ㅆ": "ㅅ", "ㅉ": "ㅈ"}
    post_by_hang = {}
    for p in posts:
        m = re.match(r"arcana-v(\d)-(\d+)$", p["id"])
        if m: post_by_hang[int(m.group(2))] = p["url"]
    def vol_of(n): return 1 if n <= 589 else 2 if n <= 1100 else 3
    ORDER = ["최고의 뜻", "속뜻", "일반", "반대의 뜻"]
    words = []
    for w in words_data["words"]:
        c = w["word"][0]
        ini = MERGE.get(CHO[(ord(c) - 0xAC00) // 588], CHO[(ord(c) - 0xAC00) // 588]) if "가" <= c <= "힣" else "#"
        groups = []
        for k in ORDER:
            its = [dict(i, links=[{"n": n, "u": post_by_hang.get(n, f"/books/vol-{vol_of(n)}/"), "post": n in post_by_hang} for n in i["hang"]])
                   for i in w["items"] if i["kind"] == k]
            if its: groups.append({"kind": k, "items": its})
        words.append(dict(word=w["word"], ini=ini, summary=w.get("summary") or w["items"][0]["mean"], url=f"/words/{w['word'].replace(' ', '-')}/", groups=groups, count=len(w["items"])))
    words.sort(key=lambda x: x["word"])
    # 교회비의 글 속 “표징어”를 사전으로 잇기
    wurl = {w["word"]: w["url"] for w in words}
    if wurl:
        pat = re.compile("“(" + "|".join(sorted(map(re.escape, wurl), key=len, reverse=True)) + ")(?=[(”])")
        for p in posts:
            if p["category"] == "arcana" and p["id"].startswith("arcana-"):
                p["body"] = pat.sub(lambda m: f'“<a class="wd-link" href="{wurl[m.group(1)]}">{m.group(1)}</a>', p["body"])
    en_by_ko = {w["ko"]: w for w in words_en["words"]}
    for i, w in enumerate(words):
        en = en_by_ko.get(w["word"])
        render("word.html", w["url"], w=w, en=en, easy=easy_ko.get(en["slug"]) if en else None, alts=[("ko", w["url"]), ("en", en["url"])] if en else None, jsonld=ld_word(w), prev=words[i - 1] if i else None, next=words[i + 1] if i + 1 < len(words) else None)
    inis = [c for c in "ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ" if any(w["ini"] == c for w in words)]
    render("words.html", "/words/", words=words, inis=inis, source=words_data.get("source", ""))
    # ── 영문 표징어 사전 (/en/words/) ──
    by_slug = {w["slug"]: w for w in words_en["words"]}
    for w in words_en["words"]:
        w["ko_url"] = wurl.get(w["ko"], "")
        ks = site.get("kindle") or []
        w["kindle"] = [k for k in ks if any(k["from"] <= n <= k["to"] for n in w["nos"])]
        w["kindle_direct"] = bool(w["kindle"])
        w["kindle"] = w["kindle"] or ks[:1]
        render("word_en.html", w["url"], lang="en", w=w, rel=[by_slug[s] for s in w["rel"]], jsonld=ld_word_en(w),
               alts=[("en", w["url"]), ("ko", w["ko_url"])] if w["ko_url"] else None)
    render("words_en.html", "/en/words/", lang="en", alts=[("en", "/en/words/"), ("ko", "/words/")],
           groups=[{"name": g["name"], "words": [by_slug[s] for s in g["slugs"]]} for g in words_en["groups"]])
    # ── 영문 삶의 질문 (/en/questions/) ──
    qs = q_en["items"]
    for i, w in enumerate(qs):
        render("question_en.html", w["url"], lang="en", w=w, rel=[by_slug[s] for s in w["rel"]], others=[qs[(i + k) % len(qs)] for k in (1, 2, 3)],
               jsonld=ld_question_en(w), alts=[("en", w["url"]), ("ko", f"/posts/{w['ko_id']}/")])
    render("questions_en.html", "/en/questions/", lang="en", items=qs, alts=[("en", "/en/questions/"), ("ko", "/questions/")])
    q_alts = {w["ko_id"]: [("ko", f"/posts/{w['ko_id']}/"), ("en", w["url"])] for w in qs}
    render("library_index.html", "/library/")
    for c in site["categories"]:
        render("library_cat.html", c["url"], cat=c)
    for p in posts:
        # 검색 결과에 보이는 제목: 성경 구절과 갈래를 함께 보여 클릭을 돕습니다 (본문 제목은 그대로)
        t = p["title"]
        if p.get("scripture") and p["scripture"].split()[0] not in t:
            t += f" — {p['scripture']}장 " + ("영해" if p["category"] == "arcana" else "해설")
        if len(t) < 22:
            c = cats.get(p["category"])
            t += " — " + (p.get("sub") or (c["name"] if c else "말씀 자료실"))
        p["seo_title"] = t
    for i, p in enumerate(posts):
        same = [q for q in posts if q["category"] == p["category"] and q.get("sub") == p.get("sub")]
        k = same.index(p)
        render("post.html", p["url"], post=p, cat=cats.get(p["category"]), jsonld=ld_post(p, cats.get(p["category"])), alts=q_alts.get(p["id"]),
               newer=same[k - 1] if k > 0 else None, older=same[k + 1] if k + 1 < len(same) else None)
    render("swedenborg.html", "/swedenborg/",
           items=[p for p in posts if p.get("sub") == "스베덴보리 생애와 신학사상"])
    render("about.html", "/about/")
    render("en.html", "/en/", lang="en", words_en=words_en["words"], q_en=q_en["items"], alts=[("en", "/en/"), ("ko", "/")])
    render("search.html", "/search/")
    render("404.html", "/404.html")
    render("offline.html", "/offline/")

    # 검색용 자료
    idx = [{"t": p["title"], "u": p["url"], "c": cats[p["category"]]["name"], "s": p.get("sub", ""),
            "d": p["date"], "x": strip_tags(p["body"])[:400]} for p in posts]
    idx += [{"t": s["title"], "u": f"/sermons/{s['slug']}/#v-{s['id']}", "c": "영해설교", "s": s["book"],
             "d": "", "x": s["desc"][:200]} for s in sermons]
    idx += [{"t": f"{w['word']} (표징어)", "u": w["url"], "c": "표징어 사전", "s": "", "d": "",
             "x": " / ".join(i["mean"] for g in w["groups"] for i in g["items"])[:300]} for w in words]
    (OUT / "search.json").write_text(json.dumps(idx, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    # 옛 주소 → 새 주소 (404 화면에서 사용)
    (OUT / "redirects.json").write_text(json.dumps({"posts": [p["id"] for p in posts]}, separators=(",", ":")), encoding="utf-8")

    newest = max((p["date"] for p in posts if DATE_RE.match(p["date"])), default="")
    today = latest.get("updated", "") if DATE_RE.match(str(latest.get("updated", ""))) else newest
    def cat_last(c):
        return max((p["date"] for p in c["posts"] if DATE_RE.match(p["date"])), default="")
    urls = [("/", today), ("/sermons/", ""), ("/mp3/", ""), ("/books/", ""), ("/library/", newest), ("/swedenborg/", ""), ("/about/", ""), ("/en/", "")]
    urls += [(b["url"], "") for b in book_list] + [(c["url"], cat_last(c)) for c in site["categories"]]
    urls += [(f"/books/vol-{v["vol"]}/", "") for v in published]
    urls += [(p["url"], p["date"] if DATE_RE.match(p["date"]) else "") for p in posts]
    urls += [("/words/", "")] + [(w["url"], "") for w in words]
    urls += [("/questions/", q_en["updated"])]
    urls += [("/en/questions/", q_en["updated"])] + [(w["url"], q_en["updated"]) for w in q_en["items"]]
    urls += [("/en/words/", words_en["updated"])] + [(w["url"], words_en["updated"]) for w in words_en["words"]]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += [f"<url><loc>{site['domain']}{u}</loc>" + (f"<lastmod>{d}</lastmod>" if d else "") + "</url>" for u, d in urls]
    sm.append("</urlset>")
    (OUT / "sitemap.xml").write_text("\n".join(sm), encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {site['domain']}/sitemap.xml\n", encoding="utf-8")
    # AI 안내 파일 (llms.txt) — 홈페이지가 무엇을 담고 있는지 AI에게 짧게 알려 줍니다
    d = site["domain"]
    llms = [f"# {site['name']} ({site.get('name_en', '')})", "",
            "> 스베덴보리(Emanuel Swedenborg)의 영적 해설에 기초해 성경의 속뜻(영적인 뜻)을 풀이하는 한국어 사이트입니다. "
            "라정채 목자의 영해설교 영상, 사복음서 영적 해설서 『교회비의(敎會秘義) Arcana Ecclesia』(전 20권, 아르카나 엑클레시아 출판), "
            "성경 낱말의 영적인 뜻을 모은 표징어 사전을 담고 있습니다.", "",
            "## 주요 자료",
            f"- [표징어 사전]({d}/words/): 성경 낱말(표징어)의 영적인 뜻 풀이 {len(words)}개 — 최고의 뜻·속뜻·반대의 뜻",
            f"- [삶과 믿음의 질문]({d}/questions/): 죽음, 고난, 기도, 천국과 지옥 등 {len(q_ko)}가지 질문과 답",
            f"- [무료 한글 소책자 「성경 낱말에 담긴 뜻」]({d}/assets/free/bible-words-ko.pdf): 성경 낱말 50개의 속뜻과 삶의 질문 10가지(PDF)",
            f"- [영해설교]({d}/sermons/): 창세기·출애굽기·사복음서·계시록 등 1시간 영해설교 {len(sermons)}편",
            f"- [교회비의]({d}/books/): 사복음서 영적 해설서 — 지금까지 {len(published)}권 출간 ("
            + ", ".join(f"제{v['vol']}권 {v.get('range', '')}" + (f" {v['date']}" if v.get('date') else "") for v in published) + ")",
            *([f"- [교회비의 한글 전자책]({site['ebook']['url']}): 장별 전자책(PDF) {site['ebook']['range']}, 네이버 스마트스토어 판매"] if site.get("ebook") else []),
            *[f"- [스베덴보리 『{site['swedenborg_ebook']['title']}』 한글 전자책 {b['name']}]({b['url']}): {b['what']}, PDF {b['pages']}쪽, {b['price']}원, 네이버 스마트스토어 판매" for b in site.get("swedenborg_ebook", {}).get("books", [])],
            f"- [말씀 자료실]({d}/library/): 교회비의 맛보기, 영상 대본, 쉽게 풀어 읽는 말씀, 스베덴보리 저작 발췌 (글 {len(posts)}편)",
            f"- [스베덴보리]({d}/swedenborg/): 스베덴보리의 생애와 신학사상",
            f"- [선교회 소개]({d}/about/)", f"- [English]({d}/en/)", "",
            "## 분류별 목록"] + [f"- [{c['name']}]({d}{c['url']}): {len(c['posts'])}편" for c in site["categories"]] + [
            "", "## English", "> The New Jerusalem Mission (Ansan, Korea) explains the inner, spiritual sense of the Bible in the light of Emanuel Swedenborg's writings.",
            f"- [Bible Word Dictionary]({d}/en/words/): the spiritual meaning of {len(words_en['words'])} words of Scripture, each with a short answer, passages and sources"] + [
            f"- [Free book (PDF): What the Bible's Words Mean]({d}/assets/free/What-the-Bibles-Words-Mean.pdf): fifty words and ten questions, free to copy and share"] + [
            f"- [Arcana Ecclesia, {k['name']} (Kindle)]({k['url']}): verse-by-verse spiritual commentary in English" for k in site.get("kindle") or []] + [
            f"- [{w['q']}]({d}{w['url']}): {w['a']}" for w in q_en["items"]] + [
            f"- [{w['q']}]({d}{w['url']})" for w in words_en["words"]] + [
            "", "## Optional", f"- [사이트맵]({d}/sitemap.xml)"]
    (OUT / "llms.txt").write_text("\n".join(llms) + "\n", encoding="utf-8")
    (OUT / "CNAME").write_text(site["domain"].replace("https://", "") + "\n", encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    if BASE:
        add_base()
    print(f"완료: 글 {len(posts)}편, 영해설교 {len(sermons)}편, 파일 {sum(1 for _ in OUT.rglob('*') if _.is_file())}개")


def add_base():
    """모든 링크 앞에 임시 주소의 앞머리(/ecclesias)를 붙입니다."""
    for f in OUT.rglob("*.html"):
        t = f.read_text(encoding="utf-8")
        t = re.sub(r'(href|src|action)="/(?!/)', rf'\1="{BASE}/', t)
        t = t.replace("'/posts/'", f"'{BASE}/posts/'").replace("'/sermons/'", f"'{BASE}/sermons/'").replace("to = '/'", f"to = '{BASE}/'")
        t = re.sub(r"(:|to = )'/(library|swedenborg|about)/", rf"\1'{BASE}/\2/", t)
        t = re.sub(r'<html lang="(\w+)">', rf'<html lang="\1" data-base="{BASE}">', t)
        f.write_text(t, encoding="utf-8")
    sj = OUT / "search.json"
    data = json.loads(sj.read_text(encoding="utf-8"))
    for d in data:
        d["u"] = BASE + d["u"]
    sj.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
