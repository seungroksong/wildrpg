# 1단계 픽셀 아트 소스 (Claude)

아이템 16종, HUD·상점·대장간·옷장·스킬 트리·의뢰 게시판·보스 도감·던전 입구·보스 체력바·툴팁 텍스처를 만드는 파이썬 코드입니다. 그림을 손보면 아래 한 줄로 `src/main/resources/assets/wildrpg/textures/`가 다시 만들어집니다.

```
python3 design/pixel-source/build.py                         # 텍스처 다시 생성
python3 design/pixel-source/preview.py design/pixel-art-previews   # 인게임 느낌 미리보기
```

필요한 것: Python 3, numpy, Pillow. 미리보기 글꼴은 unifont(마크 한글 기본 글꼴과 같은 계열)를 씁니다.

| 파일 | 내용 |
|---|---|
| `px.py` | 픽셀 엔진. 모양 마스크 + 좌상단 빛 기준 단계 음영(hue shift), 선택적 외곽선, 발광 번짐 |
| `items.py` | 아이템 32x32 16종 + 모드 아이콘 |
| `gui_lib.py` | 재질: 나무 판자, 심층암 벽돌, 양피지, 벨벳, 황동 장식, 사슬, 랜턴, 불꽃 |
| `gui_hud.py` | HUD 카드, 회전 금화 8프레임, 의뢰 트래커, 등급별 툴팁 9-slice |
| `gui_shop.py` / `gui_forge.py` / `gui_wardrobe.py` | 상점·대장간·옷장 화면과 버튼·탭·슬롯 |
| `gui_codex.py` | 스킬 트리 책, 매일 의뢰 게시판, 보스 도감, 던전 입구 |
| `gui_boss.py` | 메인 보스 4테마 + 공용 + 쌍둥이 체력바, 보스 엠블럼 16종 |
| `build.py` | 전부 만들고 `textures/gui/GUI_LAYOUT.json`(모든 칸·버튼 좌표) 작성 |

모드 코드는 `GUI_LAYOUT.json` 좌표를 그대로 쓰면 됩니다. 글자(제목, 이름, 가격, 수치)는 그림에 넣지 않고 코드가 그립니다.
