# WildRPG — 마크 야생 RPG 모드

마인크래프트 자바 **26.3**용 **Fabric** 모드 프로젝트입니다. 바닐라 야생 위에 코인 경제, 상점, 모험 레벨, 보스 12종, 탈것·펫, 꾸미기 48종을 얹습니다.

> 지금은 **기획 단계**입니다. 모드 코드는 저장소 주인이 "만들어"라고 할 때 시작합니다.

## 폴더

| 경로 | 내용 |
|---|---|
| [`docs/plan.md`](docs/plan.md) | 통합 기획서 (기준 문서) |
| [`docs/ai-collab.md`](docs/ai-collab.md) | Claude · ChatGPT · Gemini 협업 규칙 |
| [`design/`](design/) | 꾸미기 디자인 시안 그림 |
| `design/cosmetics/` | 대표 꾸미기 13종 개별 그림 |
| `design/render-source/` | 복셀 시안을 그리는 파이썬 스크립트 (`python3 run3.py`, Pillow 필요) |
| `design/mockup/` | 꾸미기 상점·도감 화면 시안 원본 (보기: [디자인 시안](https://claude.ai/artifact/Gh4gbug8DfNMcGmUHJ48Pu)) |
| `mod/` | (예정) Fabric 모드 코드 |

## 꾸미기 시안

![날개 3종](design/wings.png)
![대표 꾸미기 10종](design/items.png)

## 확정 사항 요약

- 자바 26.3, Fabric 모드, 모드 id `wildrpg`
- 디자인: Blockbench 다층 복셀 + 32×32 손도트 텍스처 + 포인트 발광(15% 이내). 실사풍 렌더는 폐기
- 탈것·펫·꾸미기는 간지 / 귀여움 두 계열
- 날개 꾸미기는 팔 포함 어깨 폭 기준, 공중·점프 때 2.5배 이상(약 2.5블록)으로 완전 전개, 지상에서는 반접힘(약 1.5블록)
- 3D 모델 텍셀 밀도는 16px 또는 32px/블록 중 하나로 통일
- 제작 순서: 1단계 코인·HUD·상점·매일 의뢰 → 2단계 성장·강화 → 3단계 보스 → 4단계 탈것·펫·꾸미기
