"""IndexNow: 새로 생기거나 바뀐 쪽을 Bing·네이버 등 검색엔진에 바로 알립니다.
게시 직전에 지금 홈페이지의 사이트맵과 새로 만든 사이트맵을 비교해 달라진 주소만 _indexnow.json 에 적습니다.
(게시가 끝난 뒤 deploy.yml 의 indexnow 단계가 이 파일을 보냅니다.)"""
import json, re, sys, urllib.request

KEY = "806a6bf08e57a87e3f154f96c96ce900"
HOST = "www.ecclesias.org"


def entries(xml):
    return dict(re.findall(r"<loc>(.*?)</loc>(?:<lastmod>(.*?)</lastmod>)?", xml))


def main():
    new = entries(open("_site/sitemap.xml", encoding="utf-8").read())
    try:
        old = entries(urllib.request.urlopen(f"https://{HOST}/sitemap.xml", timeout=20).read().decode("utf-8"))
    except Exception as e:
        print("지금 사이트맵을 읽지 못해 이번에는 알리지 않습니다:", e)
        return
    full = len(sys.argv) > 1 and sys.argv[1] == "all"
    urls = sorted(u for u, d in new.items() if full or u not in old or old[u] != d)[:10000]
    json.dump({"host": HOST, "key": KEY, "keyLocation": f"https://{HOST}/{KEY}.txt", "urlList": urls},
              open("_indexnow.json", "w", encoding="utf-8"), ensure_ascii=False)
    print(f"IndexNow 알릴 주소 {len(urls)}개")


if __name__ == "__main__":
    main()
