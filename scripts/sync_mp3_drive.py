"""구글 드라이브 「유튜브동영상mp3」에 새로 올라온 설교 MP3를 content/data/sermon_mp3_drive.json 에 더합니다.

쓰는 법:
    python3 scripts/sync_mp3_drive.py fetch write               # 드라이브 책 폴더 목록을 직접 읽어 더함(GitHub Actions가 하루 두 번)
    python3 scripts/sync_mp3_drive.py drive_files.json          # 바꿀 것만 보여 줌
    python3 scripts/sync_mp3_drive.py drive_files.json write    # 파일에 씀

fetch: 책 폴더는 「링크가 있는 모든 사용자 보기」라 로그인 없이
https://drive.google.com/embeddedfolderview?id=<폴더 id> 에서 파일 이름과 id를 읽을 수 있습니다(크기는 안 나옴).

drive_files.json 은 드라이브 search_files 결과의 files 목록(여러 쪽을 합친 것)입니다.
각 항목에 id, title, parentId, fileSize 가 있으면 됩니다. 폴더·MP3 아닌 파일·휴지통 파일은 건너뜁니다.

- 책은 파일 이름 앞머리(예: 「누가복음영해설교…」)로 정합니다. 이름으로 알 수 없으면 들어 있는 폴더로 정합니다.
  (목자님이 다른 책 폴더에 잘못 넣으신 파일도 홈페이지에는 맞는 책에 나옵니다. 이미 들어 있는 항목도 같은 규칙으로 바로잡습니다.)
- 같은 책에 같은 이름이 이미 있으면 겹친 파일로 보고 더하지 않고 알려 줍니다.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
P = ROOT / "content/data/sermon_mp3_drive.json"


def book_of(name, books):
    n = re.sub(r"\s+", "", name)
    for b in sorted(books, key=len, reverse=True):
        if n.startswith(re.sub(r"\s+", "", b)):
            return b
    return None


FETCH_OK = True


def fetch_folders(books):
    """책 폴더마다 공개 목록 화면을 읽어 [{id, title, parentId}] 를 돌려줍니다."""
    global FETCH_OK
    import html, urllib.request
    out = []
    for k, b in books.items():
        url = f"https://drive.google.com/embeddedfolderview?id={b['folder_id']}"
        try:
            t = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read().decode("utf-8", "replace")
        except Exception as e:
            print(f"폴더를 읽지 못함: {k} ({e})")
            FETCH_OK = False
            continue
        n = 0
        for m in re.finditer(r'/file/d/([\w-]+)/view[^>]*>.*?<div class="flip-entry-title">(.*?)</div>', t, re.S):
            out.append({"id": m.group(1), "title": html.unescape(m.group(2)).strip(), "parentId": b["folder_id"]})
            n += 1
        if n == 0:
            FETCH_OK = False
        print(f"{k}: 드라이브 {n}편 · 기록 {len(b['files'])}편")
    return out


def main():
    src, write = sys.argv[1], (len(sys.argv) > 2 and sys.argv[2] == "write")
    data = json.load(open(P, encoding="utf-8"))
    books = data["books"]
    folder2book = {b["folder_id"]: k for k, b in books.items()}
    excluded = {e["name"] for e in data.get("excluded", [])}
    have = {f["id"] for b in books.values() for f in b["files"]}
    changes = []

    # 1) 이미 들어 있는 항목 가운데 다른 책 칸에 있는 것을 바로잡기
    for k in list(books):
        keep = []
        for f in books[k]["files"]:
            b = book_of(f["name"], books)
            if b and b != k:
                books[b]["files"].append(f)
                changes.append(f"옮김: {f['name']}  ({k} → {b})")
            else:
                keep.append(f)
        books[k]["files"] = keep

    # 2) 새 파일 더하기
    items = fetch_folders(books) if src == "fetch" else json.load(open(src, encoding="utf-8"))
    if isinstance(items, dict):
        items = items.get("files", [])
    seen = set()
    for it in items:
        fid, name = it.get("id"), it.get("title") or it.get("name") or ""
        if not fid or fid in seen or fid in have or it.get("trashed"):
            continue
        seen.add(fid)
        if not name.lower().endswith(".mp3") or name in excluded:
            continue
        b = book_of(name, books) or folder2book.get(it.get("parentId"))
        if not b:
            changes.append(f"건너뜀(책을 알 수 없음): {name}")
            continue
        if any(f["name"] == name for f in books[b]["files"]):
            changes.append(f"건너뜀(같은 이름이 이미 있음): {name}")
            continue
        mb = round(int(it.get("fileSize") or 0) / 1e6, 1) or None
        books[b]["files"].append({"name": name, "id": fid, "mb": mb})
        place = "" if folder2book.get(it.get("parentId")) == b else f"  ※ 드라이브에서는 「{folder2book.get(it.get('parentId'), '?')}」 폴더에 있음"
        changes.append(f"더함: [{b}] {name}" + (f" ({mb}MB)" if mb else "") + place)

    # 3) fetch 로 모든 책 폴더를 온전히 읽었을 때만: 드라이브에서 이름이 바뀐 파일은 이름을 고치고, 지워진 파일은 뺍니다.
    if src == "fetch" and FETCH_OK and len(seen | have) > 0:
        live = {it["id"]: (it.get("title") or "") for it in items}
        if len(live) >= 0.9 * len(have):          # 목록이 크게 모자라면(일시 오류) 빼지 않습니다
            for k, b in books.items():
                keep = []
                for f in b["files"]:
                    if f["id"] not in live:
                        changes.append(f"뺌(드라이브에 없음): [{k}] {f['name']}")
                        continue
                    if live[f["id"]] and live[f["id"]] != f["name"]:
                        changes.append(f"이름 바뀜: {f['name']} → {live[f['id']]}")
                        f["name"] = live[f["id"]]
                    keep.append(f)
                b["files"] = keep

    for c in changes:
        print(c)
    print(f"바뀐 것 {len(changes)}건, 모두 {sum(len(b['files']) for b in books.values())}편")
    if write and changes:
        json.dump(data, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("저장함:", P)


if __name__ == "__main__":
    main()
