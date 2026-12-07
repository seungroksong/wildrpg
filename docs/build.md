# 모드 빌드·실행 방법 (1단계)

## 준비물 (처음 한 번)

1. **JDK 25** 설치: https://adoptium.net 에서 "Temurin 25 (LTS)" 받아 설치. 설치 중 "JAVA_HOME 설정" 옵션을 켜 주세요.
2. **Git** 설치 (이미 있으면 생략): https://git-scm.com
3. 저장소 받기
   ```
   git clone https://github.com/seungroksong/wildrpg.git
   cd wildrpg
   ```

## 빌드

Gradle 래퍼가 저장소에 들어 있어서 Gradle 을 따로 설치할 필요가 없습니다.

- Windows (명령 프롬프트 / PowerShell)
  ```
  gradlew.bat build
  ```
- Mac / Linux
  ```
  ./gradlew build
  ```

처음에는 마인크래프트와 Fabric 파일을 내려받느라 몇 분 걸립니다.
끝나면 `build/libs/wildrpg-0.1.0-stage1.jar` 가 생깁니다.

## 바로 테스트 (개발용 게임 실행)

```
gradlew.bat runClient      (Mac/Linux: ./gradlew runClient)
```

모드가 들어간 마인크래프트 26.3 이 바로 열립니다. 새 월드를 만들어 테스트하세요.

## 내 마인크래프트에 넣기

1. https://fabricmc.net/use/installer/ 에서 Fabric 설치기로 **26.3** 버전 설치
2. Fabric API (26.3 용) 를 받아 `.minecraft/mods` 에 넣기
3. `build/libs/wildrpg-0.1.0-stage1.jar` 도 `.minecraft/mods` 에 넣기

## 게임 안에서 해 볼 것

| 하는 일 | 방법 |
|---|---|
| 로비 | 처음 접속하면 로비에서 시작. 서쪽 상점, 동쪽 대장간, 남쪽 의뢰 게시판. 북쪽 보라색 차원문으로 걸어 들어가면 야생으로 (/lobby 를 쓴 자리, 없으면 월드 스폰). 언제든 `/lobby` 로 복귀 |
| 상점 | **목재 노점 가판대** 블록 설치 후 우클릭 (금 주괴·에메랄드·통·판자로 제작) |
| 매일 의뢰 | **의뢰 게시판** 블록 우클릭, 또는 **J** 키 |
| 강화 | 무기를 손에 들고 **대장간 모루** 블록 우클릭 |
| 의뢰 트래커 접기 | **O** 키 |
| 내 코인·레벨 | `/rpg` |
| 테스트용 (크리에이티브 모드) | `/rpg admin addcoins 1000`, `/rpg admin level 10`, `/rpg admin boss wildrpg:moss_colossus`, `/rpg admin newquests`, `/rpg admin shop`, `/rpg admin forge`, `/rpg admin rebuildlobby` (로비 다시 짓기) |

## 빌드가 실패하면

빌드 창에 나온 빨간 오류 줄을 그대로 복사해서 Claude 에게 붙여 주세요.
이 코드는 마인크래프트 26.3 파일을 내려받을 수 없는 환경에서 작성돼서, 처음 빌드 때 이름이 바뀐 함수 몇 개가 오류로 나올 수 있습니다.
특히 아래 파일은 버전마다 이름이 자주 바뀌는 부분을 모아 둔 곳입니다.

- `src/main/java/com/wildrpg/event/RespawnHelper.java` (침대 위치)
- `src/main/java/com/wildrpg/event/WildRpgEvents.java` 의 `isNight` (밤 판정)
- `src/client/java/com/wildrpg/client/Gfx.java` 의 `item` (GUI 아이템 그리기)
