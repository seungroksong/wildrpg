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
- 쉼표로 골라 찍기: `<보스id>`, `mount:<id>`, `mount:<id>+armor`(길들이고 철 말 갑옷 입혀서), `pet:<id>`, `ride:<탈것id>`(타고 뒤·앞), `wear:<꾸미기id>`(다 벗고 그것만, 가까운 카메라 앞·뒤), `wing:<등꾸미기id>`(접힘·펼침 × 뒤3/4·옆)
- `wing-motion:<등꾸미기id>`는 지상에서 점프해 날갯짓한 뒤 착지하는 모습을 4틱 간격으로 찍음. `roll:<땅탈것id>`는 옆 카메라를 고정하고 이동하는 탈것을 4틱 간격으로 찍음. 연속 컷 파일 이름은 각각 `motion_wing_<id>_<틱>.png`, `motion_roll_<id>_<틱>.png`.
- `boss-back:<보스id>`는 같은 보스를 뒤에서 넓게→가까이 2장 찍음. 파일 이름은 `<id>_back_wide/close`.
- 한 항목당 110틱. 찍히는 순서: 보스·탈것·펫은 넓게→가까이 2장, ride·wear 는 2장, wing 은 4장(접힘 뒤3/4, 접힘 옆, 펼침 뒤3/4, 펼침 옆). 파일은 `run/screenshots/<시각>.png` 로 떨어지니, 순서대로 이름을 붙여 `design/models/screenshots/` 로 옮김 (이름 규칙: `<id>_wide/close`, `<id>_armor_wide/close`, `<id>_riding_back/front`, `wear_<id>_front/back`, `wing_<id>_<folded|spread>_<back34|side>`).
- 게임이 창 뒤로 가도 멈추지 않게 해 두었고, 다 찍으면 스스로 꺼짐. 여러 장을 한눈에 보려면 Python PIL 로 이어 붙여 확인.
- 자동 촬영 장면은 월드의 블록과 설정을 바꾸므로 치트가 켜진 싱글플레이 테스트 월드에서 실행.
- 꼭 실제로 찍힌 사진을 열어서 눈으로 확인할 것 (갑옷이 안 보이는 버그도 사진으로 찾았음).
- 예 (PowerShell): `$env:WILDRPG_DEVSHOTS="frost_lich,mount:dire_wolf"; .\gradlew.bat runClient`
- `weapon:<스킨 id>`는 호환되는 무기를 손에 쥐고 1인칭·3인칭을, 활은 당긴 상태도 찍음. `weapon:off`는 기본 철 검을 찍음.
- `mount:<id>+armor_<재질>`로 가죽·구리·철·금·다이아몬드·네더라이트 말 갑옷을 비교(`leather/copper/iron/golden/diamond/netherite`). `hitbox:prismarine_kraken`는 기존 높이보다 위를 겨눠 공격하고 체력 변화를 로그로 확인.
- `gui:<rpg 하위 명령>[><동작>=<값>]`은 `/rpg <명령>`으로 화면을 열고(동작 패킷 하나 보낼 수 있음) 화면째 찍음 (예: `gui:bank>bank_deposit=1000`). `block:<블록 id>`는 블록을 앞에 놓고 비스듬히 1장.
- `at:<x>:<y>:<z>:<보는 x>:<y>:<z>`는 지금 차원 절대 좌표(눈 높이)에서 1장, `use:...`는 같은 자리에서 보이는 블록을 우클릭하고 열린 화면째 1장 (로비면 앞에 `cmd:lobby,cmd:time set noon`).
- `elite:<몹>:<특성>`은 정예 몹을 5칸 앞에 세우고 이름표가 보이게 1장 찍음 (예: `elite:husk:fire`).
- 채팅·스크린샷 저장 메시지가 사진에 안 찍히게 하려면 촬영 동안만 `run/options.txt`에서 `chatVisibility:2`, `chatOpacity:0.0`, `textBackgroundOpacity:0.0`으로 두었다가 되돌림.
- `cmd:<명령>|<명령>...`은 촬영 준비용 명령만 실행하고 안 찍음. `gui:codex>tab=<boss|mob|collection>`은 도감 탭을 골라 찍음.
- 코드: `src/client/java/com/wildrpg/client/voxel/DevShots.java`

### 4-2. 복셀 모델 만들기 (`tools/models/`, 자세한 건 그 폴더 README)
- 모델 하나 = `tools/models/models/<이름>.py` 의 `build()`. `python tools/models/build.py [이름...]` 실행 → 게임용 JSON·텍스처·발광 텍스처 + 미리보기 PNG(`design/models/<묶음>/<이름>.png`, 앞·뒤 3/4) 생성. **모델을 고치면 꼭 다시 build 하고 미리보기 PNG를 열어 볼 것.**
- 좌표: 픽셀(1/16블록), y 위, 발바닥 0, **앞 = -z**, 모델 오른쪽 = -x. 상자 크기는 정수(위치는 소수 가능). 도트 크기는 16px/블록으로 통일 (크게 만들 땐 픽셀을 늘림. 보스는 `Model(..., scale=1/S)` + `kit.Scaled(m, k)` 로 좌표만 키움).
- 뼈 이름으로 애니메이션이 자동으로 붙음 (`src/client/java/com/wildrpg/client/voxel/VoxelModel.java`): `head`, `leg_l/r`, `leg_fl/fr/bl/br`, `leg_[lr]N`(거미 다리), `arm_l/r`, `wing_l/r`(+`_tip`), `tail0..`, `jaw`, `body`, `cap`, `core`, `orbit`, `cape`, `crown`, `lantern`, `tentacleI_J`(촉수), `cwing_l/r`(+`_tip`, 등 날개 접힘·펼침·날갯짓), `armor*`(탈것이 갑옷 입었을 때만 보임), `wheel_*`(걸음에 맞춰 구름).
- 공용 재질·부품: `kit.py`(plain, plate, rock, seams, cloth, bone, wood, glow, trim, stripes, face, fur, humanoid, quad, saddle, Scaled), `paint.py`(색 단계·노이즈). 재질 함수는 `mat(t) -> ((r,g,b), 발광여부)` 또는 None(투명).
- 발광 텍셀이 15%를 넘으면 빌드가 실패함 (디자인 원칙: 포인트 발광). 넘으면 발광 부분을 줄이거나 일부를 밝은 비발광색으로.
- 꾸미기 24종은 전부 `tools/models/models/cosm.py` 한 파일에 있고, 각 id 파일은 `make("<id>")` 한 줄. 꾸미기 좌표는 플레이어 몸 기준(발 0, 어깨 약 24, 머리 꼭대기 32, 등 = +z 3). 붙는 부위는 `TABS`(head/body/back). 등 날개는 `plane()`(상자 하나를 텍셀 단위로 모양 잘라내기)로 실루엣을 그림.
- 무기 스킨 6종은 `tools/models/weapons/` (무기 하나 = `<id>.py` 의 `build()`, 활은 `build_stages()` 로 당김 4단계). `cd tools/models/weapons && python build_weapons.py [id...]` → 아이템 모델 JSON·텍스처(상자 면마다 텍셀 칠, 발광 부분은 light_emission 15) + 텍스처 입힌 미리보기 `design/models/weapons/<id>.png`. 좌표는 아이템 모델 그대로(-16..32, 칸 밖이면 빌드 실패). 손에 든 크기·각도는 `w.hold(...)` (사용자 선호: 3인칭 약 2블록으로 크게, 1인칭 화면 가림 상관없음). 게임 안 사진: `design/models/screenshots/weapons_v2d/`.
- 게임 연결: 보스는 보스 id와 같은 이름이면 자동. 탈것·펫은 `CompanionEntities.MODELLED`에 id 추가. 보스 실제 크기는 `BossDefs.java` 의 크기 값.

남은 보스 9전투(쌍둥이 양쪽 포함 모델 10개)의 인게임 외형은 [비교 1](../design/models/screenshots/wildrpg-boss-lineup-1.jpg), [비교 2](../design/models/screenshots/wildrpg-boss-lineup-2.jpg), [비교 3](../design/models/screenshots/wildrpg-boss-lineup-3.jpg)에서 확인. 전갈은 앞뒤로 길어 자동 촬영 거리를 별도로 잡음. [전신 촬영](../design/models/screenshots/wildrpg-boss-lineup-wide.jpg).

### 4-2b. 기능 블록 텍스처 (`tools/blocks/make_blocks.py`)
은행 금고 같은 기능 블록의 16x16 손도트 텍스처와 블록 JSON(모델·blockstate·items·드롭)을 코드로 그림. 새 블록은 `BLOCKS`에 함수 하나 추가 → `python tools/blocks/make_blocks.py`.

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
| #17 | 날개 3종 재설계(접힘·펼침), 꾸미기 24종 근접 재촬영, 보스 5종 3~4블록으로 키움 |
| #18 | 프리즈머린 괴수 생물 몸체, 탈것 4종 다듬기(골렘 전차 = 바퀴 달린 전차), 탈것 갑옷 판 |
| #20 | 이 인계서 |
| #21 | 탈것 갑옷 버그 수정(땅 탈것을 바닐라 `can_wear_horse_armor` 태그에 추가), 새 보스·크라켄·탈것 게임 안 촬영 |
| #22 | 날개 2차: 용암 날개 발광면이 뒤에서 보이게, 더 위로 솟은 실루엣, 나비 반짝이, 새벽 날개 금빛 끝, 큰 날갯짓 |
| #23 | 제작 환경, 자동 촬영, 남은 작업, 26.3에서 확인한 주의사항을 담은 작업 인계서 |
| #24 | 용암비늘 비룡익·여우/고양이 꼬리 개선, 날개 3종과 전차 바퀴 동작 촬영 |
| #25 | [탈것·펫 세 종](../design/models/screenshots/asset-polish-companions.jpg)과 [착용 꾸미기 두 종](../design/models/screenshots/asset-polish-cosmetics.jpg) 외형 개선 |
| #26 | 가마솥 마녀·등불 망령·밤사냥꾼 외형 개선 |
| #27 | 나머지 보스 9전투의 복셀 모델 10개 개선 |
| #28 | 크라켄 타격 범위(높이 3.92블록), 탈것 갑옷 재질별 표시, 무기 스킨 6종 손 모델 연결 (#26~#28은 함께 병합, 병합 뒤 빌드·[게임 안 점검](../design/models/screenshots/post_gpt_check/) 통과) |

| #30 | 무기 스킨 6종 새 디자인 (크고 화려한 복셀 무기, [게임 안](../design/models/screenshots/weapons_v2d/weapons_v2d_sheet.png)) |
| (claude/bow-polish) | 활 스킨 시위 가늘게, 3인칭 활 손 위치 ([사진](../design/models/screenshots/weapons_v2e/weapons_v2e_sheet.png)) |
| (claude/elite-mobs) | 정예 몹 2%: 체력 3배·공격 1.5배·특성 5종, 코인 5배 + 10% 강화석 ([사진](../design/models/screenshots/elite_mobs/elite_mobs_sheet.png)) |
| (claude/dungeon) | 던전: 로비 던전 게이트 우클릭 → 입장료 50코인 → wildrpg:dungeon 차원 원형 투기장, 웨이브 3회(모험 레벨 따라 강해짐, 마지막은 정예 변명자가 이끔) → 보물 상자(강화석·금화·15% 보호 주문서) + 코인 100~300·XP 60 → 20초 뒤 로비. 죽거나 나가면 보상 없이 로비. 던전 몹은 코인 안 줌. 관리자: /rpg admin dungeon start|clear ([사진](../design/models/screenshots/dungeon/dungeon_sheet.png)) |
| (claude/lobby-bank) | 로비 은행·옷장 가게·던전 게이트 건물 + 블록 wardrobe_mirror(옷장 화면)·dungeon_gate(아직 "곧 열림" 안내). 예전 로비는 은행 금고가 없으면 새 판으로 다시 설치. 정예 몹 외형: 특성별 복셀 왕관(머리 위에 떠서 회전)과 발밑 고리, 크리퍼·거미 포함 모든 정예에 보임. 클라이언트가 이름표의 번역 키 elite.wildrpg.<특성>으로 특성을 알아내 그림(client/elite/EliteLook + LivingEntityRenderer 믹스인), 모델 원본 tools/models/elite/build_elite.py ([로비](../design/models/screenshots/lobby_buildings/lobby_buildings_sheet.png), [정예](../design/models/screenshots/elite_mobs/elite_v3_sheet.png), [정예 가까이](../design/models/screenshots/elite_mobs/elite_v3_closeup.png)) |
| (claude/bank) | 은행 금고 블록 + 은행 화면, 하루 1% 이자(10만까지), 예금은 사망 손실 제외 ([사진](../design/models/screenshots/bank/bank_sheet.png)) |

| (claude/codex) | 도감 화면(B 키): 보스 처치 기록, 몹 처치 수와 10/50/100 보상, 수집 현황, 보스 12종 → 칭호 '보스 사냥꾼' ([사진](../design/models/screenshots/codex/codex_sheet.png)) |

스크린샷은 전부 `design/models/screenshots/` 에 있음. 날개 최신 모습: `wing_*`, `wear_lava_wings_back.png` 등.

## 6. 진행 중 (병합 안 됨)

- 없음.

## 7. 남은 일 (우선순위 순)

기능 작업은 모두 끝남 (날개·무기 스킨·정예 몹·은행·도감·로비 건물·던전, #24~#36). **실제 플레이 테스트와 밸런스만 남음:**
- 보스 난이도 (못 피하는 패턴, 너무 쉬운 보스), 펫 이동 (위치만 옮기는 방식이라 어색할 수 있음).
- 정예 몹 2% 자연 스폰이 실제로 체감되는지, 거미 왕관 크기.
- 은행 이자·도감 보상·던전 보상(코인 100~300, 입장료 50)과 웨이브 난이도.
- 자동 테스트로 확인함 (2026-12-09): 던전 입장료, 던전에서 죽으면 부활 후 로비, 중간에 나가면 다시 입장 가능, 도감 받기(20코인·다음 단계). 맨손 테스트 캐릭터는 1웨이브 시작 3초 만에 좀비에게 죽음 → 장비 갖춘 실제 플레이로 난이도 확인 필요.

각 작업 끝에: 빌드 통과 → 게임 안 스크린샷 → 사진 직접 확인 → 사용자에게 보여 주기 → 브랜치 + PR → 사용자가 병합(또는 "병합해"라고 하면 병합). plan.md 맨 아래 작업 기록에 한 줄, 이 문서 5~7절도 같이 갱신.

## 8. 다른 AI에게 그대로 붙여 넣을 시작 문장

> 깃허브 저장소 github.com/seungroksong/wildrpg 의 `docs/handoff.md`, `docs/ai-collab.md`, `docs/plan.md`를 순서대로 읽고, handoff.md 7절의 남은 일을 1번부터 이어서 해 줘. 마인크래프트 26.3 Fabric 모드이고 빌드는 내 PC에서 `gradlew.bat build`로 해. 바뀐 모습은 4-1절 자동 스크린샷으로 찍어서 보여 줘. 작업은 브랜치를 따로 만들어 PR로 올리고, 커밋 메시지 앞에 `[ChatGPT]`를 붙여. 9절의 함정은 꼭 지켜 줘.

ChatGPT가 저장소에 직접 못 쓰는 경우: 바꿀 파일 내용을 통째로 받아서 사용자가 붙여 넣거나, 사용자 PC의 Codex 같은 도구로 작업.

## 9. 함정 (실제로 겪은 것)

- **파일 인코딩**: Java·Python 파일은 UTF-8(BOM 없음)으로 저장. PowerShell `Set-Content`/`Out-File` 로 쓰면 BOM 이 붙거나 한글이 깨져 컴파일이 실패함 → Python `open(..., encoding='utf-8')` 이나 편집기로 저장.
- **sed 로 정규식 고치기 조심**: `\d` 같은 치환이 파일 전체를 망가뜨린 적 있음. 자바 정규식에는 `[0-9]` 를 씀.
- **26.3 이름 확인**: 모르는 함수는 `javap` 로 확인. JDK `C:\Program Files\Eclipse Adoptium\jdk-25.0.5.10002-hotspot\bin\javap.exe`, jar 는 `.gradle/loom-cache/minecraftMaven/net/minecraft/minecraft-common-*/26.3/*.jar`(서버·공용), `minecraft-clientOnly-*`(클라이언트). 예: `javap -cp <jar> net.minecraft.world.entity.Mob`.
- **바닐라 태그**: 말 갑옷은 `can_wear_horse_armor` 태그에 있는 몹만 입음 (그래서 `data/minecraft/tags/entity_type/can_wear_horse_armor.json` 에 우리 탈것 추가, `"replace": false`). 말 갑옷 칸은 길들인 말만 씀.
- **보스 마녀 크래시**: 바닐라 Witch 의 aiStep 이 healRaidersGoal 필드를 씀 → `BossWitch.registerGoals` 에서 super 를 부른 뒤 목표만 비움. 다른 바닐라 뼈대 보스도 비슷한 필드가 있을 수 있음.
- **로직은 서버에서만**: 보상·처치·장착은 서버 쪽. 클라이언트는 그리기만.
- **꾸미기 동기화**: 입은 머리·얼굴·등·허리 id 는 `ModAttachments.WORN`(모든 클라이언트에 동기화) → `CosmeticLayer` 가 그림. 등 꾸미기는 겉날개를 입으면 숨김.
- **스크린샷 몸 방향**: tp 직후 몸통이 늦게 돌아 날개가 비틀려 보임 → DevShots 가 몸 방향을 고정함. 새 촬영 모드를 만들 때도 같은 방식 사용.
- **촬영용 게임 규칙**: 26.3에서 몹 소환은 `gamerule minecraft:spawn_mobs false`를 사용.
