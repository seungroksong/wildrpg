# 디자인 작업 지시서 (PM: Claude)

모든 팀은 이 지시서와 `docs/plan.md`(특히 4절 아트 가이드, 9·11·12절)를 먼저 읽습니다.

## 스타일 기준 (이미 완성된 13종과 똑같이)
- 참고 그림: `design/wings.png`, `design/items.png`, `design/cosmetics/*.png`. 이 수준과 톤을 맞춥니다.
- 마크풍 복셀 모델: 큐브 단위, 실루엣이 작은 크기에서도 또렷하게.
- 재질마다 3~4단 명암. `eng.shade()`가 밝은 쪽은 노랑, 어두운 쪽은 보라로 색을 틀어 줍니다.
- 발광(e=True)은 눈·룬·균열·코어 같은 포인트만, 전체의 15% 이하.
- 팔레트: 간지 = 심층암·흑요석·스컬크 청록·네더 금빛·엔드 보라 / 귀여움 = 크림·살구·라벤더·민트·꿀빛 저채도 파스텔. 채도 100% 원색 금지.
- 기존 게임·상품 디자인을 그대로 베끼지 않습니다. 형태 공식만 참고.

## 엔진 (`design/render-source/`, 수정 금지, import만)
- `from eng import V` : `v=V(); v.put(x,y,z,'#hex',emissive=False,alpha=255)`, `v.box(x0,y0,z0,x1,y1,z1,c,e)`, `v.line(p,q,c,e,t)`
  - x 오른쪽, y 깊이(앞이 -y), z 위.
- `v.render_front(scale=2)` : 정면(살짝 위·오른쪽에서 본) 뷰. 판 모양 아이템(무기, 날개, 가면 등).
- `v.render(scale=2)` : 3/4 아이소 뷰. 생물(보스·탈것·펫), 바닥 이펙트(오라·발자국)에 추천.
- `from wings import pip, segpts, emit` (다각형 안쪽 판정, 선분 점, 좌우 대칭 판 찍기), `from models2 import plate` (2D 그리드 → 두께 있는 판).
- 예시 코드: `models2.py`, `wings.py`.
- 반투명(alpha<255)은 격자 무늬가 생기니 꼭 필요할 때만.

## 산출물 (팀별 폴더만 씀, 다른 팀 파일은 건드리지 않음)
- 모델 코드: `design/render-source/team_<팀>.py` (함수 하나당 디자인 하나, 맨 아래 `MODELS={'id':(func,'front'|'iso')}`)
- 개별 그림: `design/<폴더>/<id>.png` (투명 배경, 360×360 칸 가운데 정렬; 날개·보스·탈것처럼 큰 건 640×520)
- 모아 보기: `design/<폴더>/sheet.png` (배경 #1c1e2a)
- 짧은 메모: `design/<폴더>/NOTES.md` (id, 이름, 한 줄 디자인 설명)
- 실행은 `cd design/render-source && python3 team_<팀>.py`.
- 그린 뒤 반드시 sheet.png를 직접 열어 보고, 어색한 것(형태가 안 읽힘, 뭉개짐, 덩어리, 비율 이상)은 고쳐서 다시 그립니다. 최소 2번 다듬기.
- git commit/push는 하지 않습니다(PM이 모아서 올림).
