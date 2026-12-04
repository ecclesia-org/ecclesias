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

env = Environment(loader=FileSystemLoader(ROOT / "templates"), autoescape=select_autoescape(["html"]))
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
              published=published, strip=strip, channels=home_channels, pastor=pastor)


def render(tpl, path, **kw):
    out = OUT / path.lstrip("/")
    if path.endswith("/"):
        out = out / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(env.get_template(tpl).render(**common, page_path=path, **kw), encoding="utf-8")


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "static", OUT)

    render("index.html", "/")
    # 공유용 영상 쪽 (/v/영상ID/) — 목자님 쇼츠와 세 채널 최근 영상
    seen = set()
    for v in pastor + [x for ch in home_channels for x in ch["videos"]]:
        if v["id"] in seen:
            continue
        seen.add(v["id"])
        render("video_page.html", f"/v/{v['id']}/", v=v)
    render("sermons_index.html", "/sermons/")
    for b in book_list:
        render("sermons_book.html", b["url"], book=b)
    render("books.html", "/books/", intro_post=next((p for p in posts if "공개 게시용 소개문" in p["title"]), None))
    for v in published:
        related = [p for p in posts if re.search(rf"제\s*{v["vol"]}\s*권|{v["vol"]}권", p["title"]) and p["category"] in ("news", "arcana")]
        render("book.html", f"/books/vol-{v["vol"]}/", vol=v, related=related)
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
    for i, w in enumerate(words):
        render("word.html", w["url"], w=w, prev=words[i - 1] if i else None, next=words[i + 1] if i + 1 < len(words) else None)
    inis = [c for c in "ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ" if any(w["ini"] == c for w in words)]
    render("words.html", "/words/", words=words, inis=inis, source=words_data.get("source", ""))
    render("library_index.html", "/library/")
    for c in site["categories"]:
        render("library_cat.html", c["url"], cat=c)
    for i, p in enumerate(posts):
        same = [q for q in posts if q["category"] == p["category"] and q.get("sub") == p.get("sub")]
        k = same.index(p)
        render("post.html", p["url"], post=p, cat=cats.get(p["category"]),
               newer=same[k - 1] if k > 0 else None, older=same[k + 1] if k + 1 < len(same) else None)
    render("swedenborg.html", "/swedenborg/",
           items=[p for p in posts if p.get("sub") == "스베덴보리 생애와 신학사상"])
    render("about.html", "/about/")
    render("en.html", "/en/")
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

    urls = ["/", "/sermons/", "/books/", "/library/", "/swedenborg/", "/about/", "/en/"]
    urls += [b["url"] for b in book_list] + [c["url"] for c in site["categories"]]
    urls += [f"/books/vol-{v["vol"]}/" for v in published] + [p["url"] for p in posts] + ["/words/"] + [w["url"] for w in words]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += [f"<url><loc>{site['domain']}{u}</loc></url>" for u in urls]
    sm.append("</urlset>")
    (OUT / "sitemap.xml").write_text("\n".join(sm), encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {site['domain']}/sitemap.xml\n", encoding="utf-8")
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
        t = t.replace("<html lang=\"ko\">", f"<html lang=\"ko\" data-base=\"{BASE}\">")
        f.write_text(t, encoding="utf-8")
    sj = OUT / "search.json"
    data = json.loads(sj.read_text(encoding="utf-8"))
    for d in data:
        d["u"] = BASE + d["u"]
    sj.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
