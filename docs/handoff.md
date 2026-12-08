# 작업 인계서 (어떤 AI든 이 문서부터)

2026-12-08 · Claude 작성. ChatGPT·Gemini·Claude 누가 이어받아도 같은 방식으로 계속할 수 있게 정리한 문서입니다.
작업 전에 이 문서 → `docs/ai-collab.md`(협업 규칙) → `docs/plan.md`(기획서) 순서로 읽으세요.

---

## 1. 이 프로젝트가 뭔지

- 마인크래프트 **자바 26.3 / Fabric** 모드 `wildrpg`. 솔로 야생에 RPG(코인·상점·강화·스킬·보스·탈것·펫·꾸미기)를 얹음.
- 디자인 원칙: **복셀 + 손도트 텍스처 + 포인트 발광(15% 이하)**. 사용자는 "싸 보이는(짜친)" 결과를 싫어함. 간지 계열과 귀여움 계열 둘 다 원함.
- 보스는 **어렵고, 패턴을 외워서 깨는**(메이플스토리 레이드 느낌, 단 독창적) 방향.
- 사용자는 **시각 변경마다 게임 안 스크린샷**을 보고 싶어 함 (아래 4절 도구 사용).

## 2. 빌드·실행 (사용자 PC)

- 위치: `C:\Users\blues\Desktop\2학기\02 프로젝트\wildrpg`, JDK Temurin 25.
- 빌드: `gradlew.bat build` / 실행: `gradlew.bat runClient` (자세한 것: `docs/build.md`)
- 버전: Minecraft 26.3, Loom 1.19-SNAPSHOT, Fabric API 0.169.0+26.3, loader 0.20.1, Java 25. **Mojang 공식 이름**(예: `GuiGraphicsExtractor`, `extractRenderState`, `Identifier`) 사용.
- 클라우드에서는 마인크래프트 파일을 못 받아서 빌드가 안 됨 → 빌드·테스트는 사용자 PC에서.
- 26.3에서 이름이 바뀐 함수가 자주 나옴. 컴파일 에러가 나면 Loom 캐시의 매핑된 jar를 `javap`로 열어 실제 이름을 확인하는 게 제일 빠름. 지금까지 확인한 것:
  - 구조물 관리자: `ServerLevel.getStructureTemplateManager()` (`getStructureManager()` 아님)
  - 화면 배경: `Screen` 이 `extractRenderState` 전에 흐림 배경을 이미 그림 → 직접 또 그리면 "Can only blur once per frame" 크래시
  - 그 외: `mc.gui.screen()/setScreen`, `ChunkPos.pack()`, `Item.getName(stack)`, `TeleportTransition`
- 보상·처치 같은 게임 로직은 **서버 쪽에서만** 실행 (클라이언트에서 돌면 튕김. 이미 한 번 고친 버그).

## 3. 테스트 명령어 (크리에이티브 + 치트)

| 명령 | 하는 일 |
|---|---|
| `/lobby` | 로비 마을 가기 / 돌아오기 (북쪽 게이트 밟아도 귀환) |
| `/rpg` | 코인·레벨 |
| `/rpg admin coins|addcoins|level <n>` | 수치 맞추기 |
| `/rpg admin summon <보스id>` | 보스 소환 (Tab으로 목록) |
| `/rpg admin unlockall` / `unequipall` / `equip <id>` | 수집품 전부 해금 / 전부 벗기 / 하나 장착 |
| `/rpg admin shop|forge|appraiser` | 상점·대장간·감정사 바로 열기 |
| 키 | **J** 의뢰, **O** 트래커, **K** 스킬 트리, **U** 옷장·마구간, 탑승 중 **R** 특수기 |

로비는 **새 월드**에서 테스트 (예전 브랜치로 만든 월드는 로비가 달라 게이트가 안 됨).

## 4. 도구

### 4-1. 게임 안 자동 스크린샷
`WILDRPG_DEVSHOTS` 환경변수를 켜고 `gradlew.bat runClient` → 월드 들어가서 알아서 세우고 찍고 게임 종료. 결과는 `design/models/screenshots/`.

- `1` = 보스 전부
- 쉼표로 골라 찍기: `<보스id>`, `mount:<id>`, `pet:<id>`, `ride:<탈것id>`(타고 뒤·앞), `wear:<꾸미기id>`(다 벗고 그것만, 앞·뒤), `wing:<등꾸미기id>`(접힘·펼침 × 뒤3/4·옆)
- 예 (PowerShell): `$env:WILDRPG_DEVSHOTS="frost_lich,mount:dire_wolf"; .\gradlew.bat runClient`
- 코드: `src/client/java/com/wildrpg/client/voxel/DevShots.java`

### 4-2. 복셀 모델 만들기 (`tools/models/`, 자세한 건 그 폴더 README)
- 모델 하나 = `tools/models/models/<이름>.py` 의 `build()`. `python tools/models/build.py [이름...]` 실행 → 게임용 JSON·텍스처·발광 텍스처 + 미리보기 PNG 생성.
- 좌표는 픽셀(1/16블록), **도트 크기는 16px/블록으로 통일** (크기 배율로 키우지 말고 픽셀을 늘려서 그림).
- 뼈 이름으로 애니메이션이 자동으로 붙음: `head`, `leg_*`, `arm_*`, `wing_l/r`(+`_tip`), `tail0..`, `jaw`, `body`, `cap`, `core`, `tentacleI_J`(촉수), `cwing_l/r`(+`_tip`, 등 날개 접힘·펼침), `armor*`(탈것이 갑옷 입었을 때만 보임), `wheel_*`(걸음에 맞춰 구름).
- 공용 재질·부품: `kit.py`, `paint.py`. 발광이 15%를 넘으면 빌드가 실패함.
- 게임 연결: 보스는 보스 id와 같은 이름이면 자동. 탈것·펫은 `CompanionEntities.MODELLED`에 id 추가.

### 4-3. 로비 마을 (`tools/lobby/build_lobby.py`)
실행하면 구조물 `data/wildrpg/structure/lobby_town.nbt`와 미리보기가 다시 만들어짐. 건물 위치를 바꾸면 `LobbyManager.java`의 게이트 좌표도 확인.

## 5. 지금까지 된 것 (전부 main에 병합)

| PR | 내용 |
|---|---|
| #3~#5 | 1단계: 코인, HUD, 상점, 매일 의뢰, 대장간 강화, 손도트 아트 |
| #6, #7 | 로비 차원 + 공중섬 마을, GUI 크래시·26.3 이름 수정 |
| #8 | 2단계: 스킬 트리(4계열), 스킬 초기화, 감정사 |
| #9, #11 | 3단계: 보스 12종 패턴·기믹·페이즈·격노, 패턴 순서 고정 + 패턴 이름 표시 (사양: plan.md 9-3절) |
| #10 | 4단계: 탈것 11, 펫 9, 꾸미기 48, 옷장(U) |
| #12~#16 | 복셀 모델: 시범 3종, 보스 11, 탈것 10, 펫 8, 착용 꾸미기 24 + 자동 스크린샷 도구 |
| #17 | 날개 3종 재설계(접힘·펼침 애니메이션, 은은한 잔상), 꾸미기 24종 근접 재촬영, 보스 5종(서리 술사·마녀·파라오·밤사냥꾼·쌍둥이) 3~4블록으로 키움 |
| #18 | 프리즈머린 괴수 생물 몸체(외투막·발광 단안·빨판 촉수 6개), 탈것 4종 다듬기(늑대·화염마·서리 사슴·골렘 전차=바퀴 달린 전차), 탈것 갑옷이 모델에 보임 |

## 6. 진행 중 (병합 안 됨)

- 없음. (2026-12-08 사용자 지시 "병합하고 스크린샷 찍지 말고 일단 만들어"로 #17·#18 은 게임 안 촬영 없이 병합함)

## 7. 남은 일 (우선순위 순)

1. **남은 게임 안 확인**: 보스 5종·새 크라켄·탈것 4종(맨몸·갑옷)·골렘 전차 탑승은 촬영함(`design/models/screenshots/`). 아직 못 본 것: 전차 바퀴 구르기, 날개 접힘↔펼침 전환(움직이는 모습). 크라켄은 모델이 커졌는데 히트박스는 그대로. 탈것 갑옷 판은 갑옷 종류(철·금·다이아)와 상관없이 같은 모양.
2. 꼬리 꾸미기(고양이·여우)가 뒤에서 보면 너무 작게 보임 → 아래로 늘어지거나 옆으로 휘게.
3. 무기 스킨: 지금은 타격 파티클만 있음 → 들고 있는 무기 모델 교체.
4. 실제 플레이 테스트와 밸런스: 보스 난이도(못 피하는 패턴, 너무 쉬운 보스), 펫 이동(위치만 옮기는 방식이라 어색할 수 있음), 날개 접힘↔펼침 전환.
5. plan.md의 남은 추가 아이디어(던전, 엘리트 몹, 은행, 도감 등)와 로비 예정 부지(은행·옷장·던전 게이트 건물).

각 작업 끝에: 빌드 통과 → 게임 안 스크린샷 → 사용자에게 보여 주기 → 브랜치 + PR → 사용자가 병합(또는 "병합해"라고 하면 병합).

## 8. 다른 AI에게 그대로 붙여 넣을 시작 문장

> 깃허브 저장소 github.com/seungroksong/wildrpg 의 `docs/handoff.md`, `docs/ai-collab.md`, `docs/plan.md`를 순서대로 읽고, handoff.md 7절의 남은 일을 1번부터 이어서 해 줘. 마인크래프트 26.3 Fabric 모드이고 빌드는 내 PC에서 `gradlew.bat build`로 해. 바뀐 모습은 4-1절 자동 스크린샷으로 찍어서 보여 줘. 작업은 브랜치를 따로 만들어 PR로 올리고, 커밋 메시지 앞에 `[ChatGPT]`를 붙여.

ChatGPT가 저장소에 직접 못 쓰는 경우: 바꿀 파일 내용을 통째로 받아서 사용자가 붙여 넣거나, 사용자 PC의 Codex 같은 도구로 작업.
