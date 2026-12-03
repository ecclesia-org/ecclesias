# 교회비의 맛보기 · 표징어 사전 만들기 도구

목자님 지시가 있을 때 10~20편씩 「교회비의 맛보기」를 더 올리기 위한 도구입니다.

1. `hwpx2txt.py` — 최종 교정본(hwpx)에서 글만 뽑기 (v1.txt, v2.txt, v3.txt)
2. `seg.py` — 항 번호별로 나누기 → hang.json (권·장·절 범위 포함)
3. `build_arc.py` — 단락마다 간략해설 항을 골라 글 만들기 → arc_posts.json
4. `gloss.py` — 핵심 교리 용어 한자·영문 병기 (한 편 5곳, 한 문단 2곳까지, 처음 나올 때만)
5. `bwgreek.py` — 원고의 옛 성경 글꼴(BibleWorks) 헬라어를 유니코드 헬라어로 바꾸기
6. `parse_words.py`, `make_words.py` — 「표징어 해설(낱말별 묶음)」에서 표징어 사전(content/data/words.json) 만들기

원칙
- 원고는 바탕화면 「교회비의 최종 교정 완료 문서(클로드)」 폴더에서만 가져옵니다.
- 출간된 권만 올립니다. 글 내용은 고치지 않습니다.
- 이미 올린 항은 content/posts/arcana-v{권}-{항}.md 로 확인합니다.
