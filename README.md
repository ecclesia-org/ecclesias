# 새 예루살렘 선교회 홈페이지 (www.ecclesias.org)

스베덴보리의 영적 해설에 기초한 성경 영해 — 영해설교, 사복음서 영해해설서 『교회비의』, 말씀 자료실.

이 저장소에 글이나 자료를 올리면 GitHub가 홈페이지를 저절로 다시 만들어 게시합니다(1~2분).
유튜브 세 채널의 새 영상은 날마다 두 번 저절로 반영됩니다.

## 폴더 짜임

| 위치 | 내용 |
|---|---|
| `content/posts/번호.md` | 말씀 자료실의 글 한 편 (옛 홈페이지 글은 옛 번호 그대로) |
| `content/data/site.yaml` | 연락처, 예배 시간, 후원 계좌, 유튜브 채널, 서점 링크, 자료실 분류 |
| `content/data/books.yaml` | 『교회비의』 권별 정보 (출간일, 표지, 판권, 보도자료) |
| `content/data/sermons.json` | 영해설교 영상 목록 (성경 책·장별) |
| `content/data/latest.json` | 세 채널의 최근 영상 (자동) |
| `static/assets/` | 그림, 글꼴 모양(style.css), 동작(app.js) |
| `templates/` | 화면 틀 |
| `build.py` | 홈페이지를 만드는 프로그램 → `_site/` |
| `scripts/update_youtube.py` | 유튜브 새 영상 가져오기 (자동) |

## 글 올리는 법 (쉬운 길: 글쓰기 화면)

**app.pagescms.org** 에 GitHub(ecclesia-org)으로 로그인 → ecclesias 저장소 → 「말씀 자료실 글」 → 「Add an entry(새 글)」
→ 제목·날짜·분류·세부 칸을 고르고 본문을 쓰거나 붙여 넣은 뒤 저장(Save)하면 1~2분 뒤 홈페이지에 나옵니다.
그림은 본문 도구 막대의 그림 단추로 넣습니다. 설정은 `.pages.yml` 에 있습니다.

## 글 올리는 법 (파일로 직접)

`content/posts/` 에 새 파일을 만듭니다. 파일 이름은 겹치지 않는 번호로 합니다
(옛 글은 20855번까지 있으므로 새 글은 **30001번부터** 차례로).

```markdown
---
title: 글 제목
date: '2026-12-01'
category: arcana          # swedenborg-works · arcana · scripts · easy · news
sub: 마태복음             # site.yaml 의 그 분류 subs 가운데 하나
format: markdown          # 본문을 마크다운으로 쓸 때 (HTML이면 빼기)
scripture: 마태복음 5     # 선택: 성경 책과 장 → 그 장의 영해설교 아래에도 나타남
youtube: VIDEO_ID         # 선택: 글 위에 유튜브 영상
audio: /assets/audio/파일.mp3   # 선택: 오디오 해설
---
본문
```

분류(category)

- `swedenborg-works` 천계비의 · 스베덴보리 저작
- `arcana` 교회비의
- `scripts` 영상 대본 (롱폼 대본 · 쇼츠 대본 · English Scripts)
- `easy` 쉽게 풀어 읽는 말씀 (오디오 해설 · 요약 노트 · 묻고 답하기)
- `news` 선교회 소식 (알림 · 출간 소식)

## 『교회비의』 새 권이 나오면

1. 표지 그림을 `static/assets/books/vol-4.jpg` 로 올립니다.
2. `content/data/books.yaml` 의 그 권에 `published: true`, 출간일, 범위, 수록 항, 표지 경로를 적습니다.
3. 보도자료가 있으면 `intro`, `author_intro`, `praise`, `toc`, `pages`, `price`, `isbn` 칸을 채웁니다. 빈 칸은 화면에 나오지 않습니다.

## 영해설교

선교회 TV에 「마태복음5장1-12(…)」 처럼 **책이름+장** 으로 시작하는 제목의 영상을 올리면
(쇼츠 제외) 그 책의 그 장 자리에 저절로 들어갑니다.

## 직접 만들어 보기

```
pip install -r requirements.txt
python build.py
```

## 핸드폰 앱 (홈 화면 설치)

홈페이지는 앱으로 설치할 수 있습니다(PWA). `static/manifest.webmanifest`(이름·색·아이콘), `static/sw.js`(인터넷이 끊겨도 본 화면 열기),
`static/assets/icons/`(아이콘). 안드로이드 크롬에서는 「앱 설치」 안내가 뜨고, 아이폰은 사파리 공유 → 「홈 화면에 추가」.
화면 모양(style.css, app.js)을 바꾸면 `sw.js`의 VERSION과 base.html의 `?v=` 숫자를 함께 올려야 앱에도 새 모양이 바로 반영됩니다.

## 옛 주소

옛 홈페이지 주소(`/bbs/board1/2648`, `/bbs_shop/read.htm?…idx=2648`, `/myboard/…`, `/page/page1`)로
들어오면 404 화면이 새 주소로 넘겨 줍니다.
