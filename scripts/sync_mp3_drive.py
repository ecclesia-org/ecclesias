"""구글 드라이브 「유튜브동영상mp3」에 새로 올라온 설교 MP3를 content/data/sermon_mp3_drive.json 에 더합니다.

쓰는 법:
    python3 scripts/sync_mp3_drive.py drive_files.json          # 바꿀 것만 보여 줌
    python3 scripts/sync_mp3_drive.py drive_files.json write    # 파일에 씀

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
    items = json.load(open(src, encoding="utf-8"))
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
        changes.append(f"더함: [{b}] {name} ({mb}MB){place}")

    for c in changes:
        print(c)
    print(f"바뀐 것 {len(changes)}건, 모두 {sum(len(b['files']) for b in books.values())}편")
    if write and changes:
        json.dump(data, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("저장함:", P)


if __name__ == "__main__":
    main()
