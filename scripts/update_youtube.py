"""유튜브 세 채널의 새 영상을 가져와 홈페이지 자료를 고칩니다. (GitHub Actions가 날마다 실행)

- content/data/latest.json  : 채널마다 최근 영상 (첫 화면 「새로 올라온 영상」)
- content/data/sermons.json : 선교회 TV에 새로 올라온 1시간 영해설교를 성경 책·장에 맞춰 덧붙임

    python scripts/update_youtube.py            # 유튜브에서 새로 가져오기
    python scripts/update_youtube.py --offline  # 이미 있는 latest.json으로 영해설교만 정리
"""
import json
import re
import sys
import urllib.request
from datetime import date
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from sermon_parse import parse_title, is_sermon_title, BOOK_SLUG  # noqa: E402

LATEST = ROOT / "content/data/latest.json"
SERMONS = ROOT / "content/data/sermons.json"
PASTOR = ROOT / "content/data/pastor_shorts.json"
UA = {"User-Agent": "Mozilla/5.0 (ecclesias.org site updater)"}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8")


def feed(channel_id):
    x = get(f"https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}")
    out = []
    for e in re.findall(r"<entry>(.*?)</entry>", x, re.S):
        vid = re.search(r"<yt:videoId>([^<]+)", e).group(1)
        title = unescape(re.search(r"<title>([^<]*)", e).group(1))
        pub = re.search(r"<published>([^<]+)", e).group(1)[:10]
        desc = re.search(r"<media:description>(.*?)</media:description>", e, re.S)
        out.append({"id": vid, "title": title, "published": pub,
                    "desc": unescape(desc.group(1))[:300] if desc else ""})
    return out


def merge_sermons(videos):
    data = json.load(open(SERMONS, encoding="utf-8"))
    have = {s["id"] for s in data["sermons"]}
    top = max((s["seq"] for s in data["sermons"]), default=0)
    added = 0
    for v in sorted(videos, key=lambda v: v["published"]):
        if v["id"] in have or not is_sermon_title(v["title"]):
            continue
        info = parse_title(v["title"])
        if info["book"] not in BOOK_SLUG:
            continue
        top += 1
        title = v["title"].split("#")[0].strip()
        data["sermons"].append({
            "id": v["id"], "title": title, "desc": v.get("desc", "")[:200],
            "book": info["book"], "slug": BOOK_SLUG[info["book"]],
            "chapter": info["chapter"], "verses": info["verses"],
            "seq": top, "source": "youtube", "published": v["published"],
        })
        have.add(v["id"])
        added += 1
    if added:
        json.dump(data, open(SERMONS, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    return added


def is_pastor_short(v, extra):
    t = v["title"]
    # 선교회 TV 아바타 쇼츠 제목 형식: 「질문? #shorts #<복음서> #교회비의」 (책 쇼츠는 #신앙 #성경)
    return v["id"] in extra or ("#shorts" in t and re.search(r"#(마태|마가|누가|요한)복음", t) is not None)


def merge_pastor(videos):
    """목자님 아바타 쇼츠를 모아 둡니다 (오래된 것도 지우지 않고 쌓음)."""
    data = json.load(open(PASTOR, encoding="utf-8"))
    extra = set(data.get("extra_ids", []))
    have = {v["id"] for v in data["videos"]}
    hide = set(data.get("hide_ids", []))  # 예전 교회비의판 사본(같은 영상)은 모으지 않음
    added = 0
    for v in videos:
        if v["id"] in have or v["id"] in hide or not is_pastor_short(v, extra):
            continue
        data["videos"].append({"id": v["id"], "title": v["title"], "published": v["published"]})
        have.add(v["id"])
        added += 1
    if added:
        data["videos"].sort(key=lambda v: v["published"], reverse=True)
        json.dump(data, open(PASTOR, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return added


def main():
    latest = json.load(open(LATEST, encoding="utf-8"))
    if "--offline" not in sys.argv:
        for key, ch in latest["channels"].items():
            try:
                vids = feed(ch["id"])
            except Exception as e:  # 한 채널이 실패해도 나머지는 계속
                print(f"{key}: 가져오기 실패 {e}")
                continue
            if vids:
                ch["videos"] = vids[:12]
        latest["updated"] = date.today().isoformat()
        json.dump(latest, open(LATEST, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    added = merge_sermons(latest["channels"]["sermon"]["videos"])
    # 목자님 아바타 쇼츠: 선교회 TV(요한복음)와 교회비의 채널(마태복음, 2026-12-08부터 채널마다 다른 영상)
    padded = merge_pastor(latest["channels"]["sermon"]["videos"] + latest["channels"].get("ko", {}).get("videos", []))
    print(f"최근 영상 정리 완료, 새 영해설교 {added}편, 목자님 쇼츠 {padded}편 추가")


if __name__ == "__main__":
    main()
