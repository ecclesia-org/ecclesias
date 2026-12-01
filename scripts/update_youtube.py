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
    print(f"최근 영상 정리 완료, 새 영해설교 {added}편 추가")


if __name__ == "__main__":
    main()
