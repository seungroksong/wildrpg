# 복셀 모델 도구

`python build.py [이름...]` (인자 없으면 전부) → 모델마다:

- `src/main/resources/assets/wildrpg/voxel/<이름>.json` 게임이 읽는 뼈·큐브·UV
- `src/main/resources/assets/wildrpg/textures/entity/voxel/<이름>.png`, `<이름>_glow.png` (발광, 15% 넘으면 실패)
- `design/models/<묶음>/<이름>.png` 미리보기 (앞 3/4, 뒤 3/4)

모델 하나 = `models/<이름>.py` 의 `build()`. 좌표는 픽셀(1/16 블록), y 위, 발바닥 0, 앞 = -z, 모델 오른쪽 = -x.
뼈 이름으로 게임에서 움직임이 붙음: `head`, `leg_l/r`, `leg_fl/fr/bl/br`, `leg_[lr]N`, `arm_l/r`, `wing_l/r`(+`_tip`), `tail0..`, `jaw`, `body`, `cap`, `core`, `orbit`, `cape`, `crown`, `lantern`, `tentacleI_J`, `cwing_l/r`(+`_tip`), `armor*`(갑옷 입었을 때만), `wheel_*`(구르기). 목록은 `VoxelModel.java` 맨 위 주석이 기준.
재질은 `paint.py` 도구(ramp·노이즈·셀·면 음영)로 만든 함수 `mat(t) → ((r,g,b), 발광)` 또는 None(투명).

게임에 넣기: 보스는 보스 id 와 같은 이름이면 자동. 탈것·펫은 `CompanionEntities.MODELLED` 에 id 추가.

## 작업 순서 (새 모델·수정)

1. `models/<이름>.py` 고치기 (비슷한 기존 모델을 복사해서 시작하면 빠름: 네발 짐승 `dire_wolf.py`, 사람형 보스 `frost_lich.py`, 촉수 `prismarine_kraken.py`, 바퀴 `golem_chariot.py`, 날개·꾸미기 `cosm.py`).
2. `python build.py <이름>` → `design/models/<묶음>/<이름>.png` 미리보기를 열어 확인 (미리보기는 발광을 실제보다 밝게 보여 줌).
3. `gradlew.bat build` 후 게임 안 스크린샷(`docs/handoff.md` 4-1절)으로 확인.
4. 큰 보스는 `Model(..., scale=1/S)` 로 만들고 `Scaled(m, k)` 로 좌표를 키워 도트 크기를 유지.
